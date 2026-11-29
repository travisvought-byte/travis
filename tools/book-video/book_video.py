#!/usr/bin/env python3
"""Turn a book's text into narrated videos for YouTube, voiced by ElevenLabs.

Three kinds of video, all from the same text file:

  shorts   vertical clips of about a minute, one passage each, captions burned in
  chapter  one chapter as a widescreen video over the cover
  full     the whole book as one widescreen video with chapter timestamps

Every video gets a ready-to-paste title, description (with the Amazon link) and
tags. Uploading is a separate step and is private by default, so nothing is
public until someone flips it on YouTube.

Text input is a plain-text or Markdown file. Chapters start at a line beginning
with '#' or at a line such as "Chapter Three: ...", "Prologue", "Epilogue".

Secrets come only from the environment, never from this repo:
  ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID (or --voice), optional ELEVENLABS_MODEL
  YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN (upload only)

Use --silent to test the whole pipeline without an ElevenLabs key: it makes
silent audio of the right length instead of a voice.

Needs Python 3.9+, ffmpeg with libass, and Pillow for the title cards.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
WPM = 150                      # narration pace used for --silent and estimates
TTS_CHUNK = 4500               # characters per ElevenLabs request (limit is higher)
SPRUCE = (23, 51, 43)          # site colours, so videos match travisvought.com
BRASS = (196, 154, 74)
PAPER = (244, 239, 228)

HEADING = re.compile(
    r"^(?:#{1,3}\s+(?P<md>.+)|(?P<word>(?:Prologue|Epilogue|Afterword|Introduction|Preface|Part\s+\w+|Chapter\s+[\w-]+)\b.*))$",
    re.I,
)


# ---------------------------------------------------------------- text

def read_chapters(path: Path) -> list[dict]:
    """Split a book into chapters: [{'title', 'text'}]. Front matter before the
    first heading is dropped, and so are a contents list and any 'About' page."""
    chapters: list[dict] = []
    cur = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        m = HEADING.match(line) if len(line) < 120 else None
        if m:
            title = (m.group("md") or m.group("word")).strip().strip("*")
            cur = {"title": title, "lines": []}
            chapters.append(cur)
        elif cur is not None:
            cur["lines"].append(raw)
    out = []
    for c in chapters:
        if re.match(r"^(contents|table of contents|about\b)", c["title"], re.I):
            continue
        text = clean("\n".join(c["lines"]))
        if len(text.split()) >= 40:            # skip title pages and stubs
            out.append({"title": c["title"], "text": text})
    if not out:
        raise SystemExit(f"No chapters found in {path}. Start each chapter with a '# Title' line.")
    return out


def clean(text: str) -> str:
    """Markdown to narration text: drop rules, emphasis marks and stray markup,
    keep paragraphs."""
    text = re.sub(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", "", text, flags=re.M)
    text = re.sub(r"[*_]{1,3}([^*_\n]+)[*_]{1,3}", r"\1", text)
    text = re.sub(r"^\s*[-*]\s+", "", text, flags=re.M)
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    return "\n\n".join(p for p in paras if p)


def paragraphs(text: str) -> list[str]:
    return [p for p in text.split("\n\n") if p.strip()]


def pick_passages(chapters: list[dict], count: int, lo: int = 110, hi: int = 165) -> list[dict]:
    """Choose passages of lo..hi words that start and end on paragraph breaks,
    spread across the book. Each becomes one Short."""
    candidates = []
    for ci, ch in enumerate(chapters):
        ps = paragraphs(ch["text"])
        i = 0
        while i < len(ps):
            words, j = 0, i
            while j < len(ps) and words < lo:
                words += len(ps[j].split())
                j += 1
            if lo <= words <= hi:
                candidates.append({"chapter": ch["title"], "index": ci,
                                   "text": "\n\n".join(ps[i:j]), "words": words})
                i = j
            else:
                i += 1
    if not candidates:
        return []
    if count >= len(candidates):
        return candidates
    step = len(candidates) / count
    return [candidates[int(k * step)] for k in range(count)]


def chunks(text: str, limit: int = TTS_CHUNK) -> list[str]:
    """Split text for TTS on paragraph, then sentence, boundaries."""
    out, buf = [], ""
    pieces = []
    for p in paragraphs(text):
        if len(p) <= limit:
            pieces.append(p)
        else:
            pieces.extend(re.split(r"(?<=[.!?\"”])\s+", p))
    for p in pieces:
        if buf and len(buf) + len(p) + 2 > limit:
            out.append(buf)
            buf = p
        else:
            buf = f"{buf}\n\n{p}" if buf else p
    if buf:
        out.append(buf)
    return out


# ---------------------------------------------------------------- audio

def run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"Command failed: {' '.join(cmd[:4])} ...")


def duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def tts_elevenlabs(text: str, out: Path, voice: str, key: str, model: str) -> None:
    parts = chunks(text)
    tmp = Path(tempfile.mkdtemp())
    files = []
    for n, part in enumerate(parts):
        body = {"text": part, "model_id": model,
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
        if n > 0:
            body["previous_text"] = parts[n - 1][-1000:]
        if n + 1 < len(parts):
            body["next_text"] = parts[n + 1][:1000]
        url = (f"https://api.elevenlabs.io/v1/text-to-speech/{urllib.parse.quote(voice)}"
               "?output_format=mp3_44100_128")
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": key, "Content-Type": "application/json",
                                              "Accept": "audio/mpeg"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                f = tmp / f"{n:04d}.mp3"
                f.write_bytes(r.read())
                files.append(f)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:500]
            raise SystemExit(f"ElevenLabs refused part {n + 1}/{len(parts)}: HTTP {e.code} {detail}")
        print(f"  voiced part {n + 1}/{len(parts)}", flush=True)
    concat(files, out)
    shutil.rmtree(tmp, ignore_errors=True)


def tts_silent(text: str, out: Path) -> None:
    secs = max(3.0, len(text.split()) / WPM * 60)
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
         "anullsrc=r=44100:cl=mono", "-t", f"{secs:.2f}", "-c:a", "libmp3lame", "-q:a", "6", str(out)])


def concat(files: list[Path], out: Path) -> None:
    if len(files) == 1:
        shutil.copy(files[0], out)
        return
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-c:a", "libmp3lame", "-q:a", "2", str(out)])
    lst.unlink()


def narrate(text: str, out: Path, args) -> None:
    if args.silent:
        tts_silent(text, out)
        return
    key = os.environ.get("ELEVENLABS_API_KEY")
    voice = args.voice or os.environ.get("ELEVENLABS_VOICE_ID")
    if not key or not voice:
        raise SystemExit("Set ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID (or pass --voice), or use --silent to test.")
    model = os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")
    tts_elevenlabs(text, out, voice, key, model)


# ---------------------------------------------------------------- pictures

def font(size: int, bold: bool = False):
    from PIL import ImageFont
    names = (["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"] if bold
             else ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"])
    for d in ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/liberation",
              "C:/Windows/Fonts", "/Library/Fonts"]:
        for n in names:
            p = Path(d) / n
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def get_cover(book: dict, work: Path):
    src = book.get("cover")
    if not src:
        return None
    from PIL import Image
    try:
        if src.startswith("http"):
            dest = work / "cover.jpg"
            if not dest.exists():
                req = urllib.request.Request(src, headers={"User-Agent": "book-video/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    dest.write_bytes(r.read())
            return Image.open(dest).convert("RGB")
        return Image.open(HERE.parent.parent / src).convert("RGB")
    except Exception as e:                           # a missing cover is not fatal
        print(f"  cover unavailable ({e}); drawing a title card instead")
        return None


def card(book: dict, label: str, size: tuple[int, int], out: Path, work: Path) -> None:
    """Background frame: the cover (or a drawn title) on the site's spruce green,
    with the book and section named underneath."""
    from PIL import Image, ImageDraw
    w, h = size
    img = Image.new("RGB", size, SPRUCE)
    d = ImageDraw.Draw(img)
    vertical = h > w
    cover = get_cover(book, work)
    box_h = int(h * (0.42 if vertical else 0.72))
    top = int(h * (0.08 if vertical else 0.08))
    if cover:
        cw = int(cover.width * box_h / cover.height)
        cover = cover.resize((cw, box_h))
        x = (w - cw) // 2 if vertical else int(w * 0.07)
        img.paste(cover, (x, top))
        text_x = int(w * 0.08) if vertical else x + cw + int(w * 0.05)
        text_y = top + box_h + int(h * 0.03) if vertical else top + int(box_h * 0.25)
    else:
        text_x, text_y = int(w * 0.08), int(h * (0.16 if vertical else 0.3))
    max_w = w - text_x - int(w * 0.06)

    def lines(text, f, limit=3):
        out, cur = [], ""
        for word in text.split():
            trial = f"{cur} {word}".strip()
            if cur and d.textlength(trial, font=f) > max_w:
                out.append(cur)
                cur = word
            else:
                cur = trial
        return (out + [cur])[:limit] if cur else out[:limit]

    y = text_y
    big = font(int(h * (0.045 if vertical else 0.07)), True)
    small = font(int(h * (0.022 if vertical else 0.035)))
    for line in lines(book["title"], big):
        d.text((text_x, y), line, font=big, fill=PAPER)
        y += int(h * (0.055 if vertical else 0.085))
    for line in lines(book.get("series", ""), small, 2):
        d.text((text_x, y), line, font=small, fill=BRASS)
        y += int(h * (0.03 if vertical else 0.048))
    y += int(h * 0.02)
    for line in lines(label, small, 2):
        d.text((text_x, y), line, font=small, fill=PAPER)
        y += int(h * (0.03 if vertical else 0.048))
    d.text((text_x, h - int(h * 0.07)), "Travis Vought", font=font(int(h * (0.02 if vertical else 0.03)), True), fill=BRASS)
    img.save(out)


def srt(text: str, total: float, out: Path, words_per_cue: int = 7) -> None:
    """Captions timed by word count. Good enough for burned-in Short captions;
    YouTube re-times uploaded captions to the audio on its own."""
    words = text.split()
    cues = [" ".join(words[i:i + words_per_cue]) for i in range(0, len(words), words_per_cue)]
    per = total / max(1, len(words))
    t, lines = 0.0, []
    for n, cue in enumerate(cues, 1):
        dur = len(cue.split()) * per
        lines.append(f"{n}\n{stamp(t)} --> {stamp(t + dur)}\n{cue}\n")
        t += dur
    out.write_text("\n".join(lines), encoding="utf-8")


def stamp(s: float) -> str:
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def video(image: Path, audio: Path, out: Path, captions: Path | None = None) -> None:
    vf = "format=yuv420p"
    if captions:
        style = ("FontName=DejaVu Serif,FontSize=13,PrimaryColour=&H00E4EFF4,OutlineColour=&H002B3317,"
                 "BorderStyle=3,Outline=6,Shadow=0,Alignment=2,MarginV=70")
        path = str(captions).replace("\\", "/").replace(":", "\\:")
        vf = f"subtitles='{path}':force_style='{style}',format=yuv420p"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "2", "-i", str(image),
         "-i", str(audio), "-vf", vf, "-c:v", "libx264", "-tune", "stillimage", "-preset", "veryfast",
         "-r", "24", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)])


# ---------------------------------------------------------------- metadata

def links(book: dict) -> str:
    out = [f"Read the book on Kindle: https://www.amazon.com/dp/{book['asin']}"]
    if book.get("paperback"):
        out.append(f"Paperback: https://www.amazon.com/dp/{book['paperback']}")
    out.append("More from Travis Vought: https://travisvought.com/#books")
    return "\n".join(out)


def describe(book: dict, opening: str, extra: str = "") -> str:
    parts = [opening.strip()]
    if extra:
        parts.append(extra.strip())
    parts.append(links(book))
    if book.get("proceeds"):
        parts.append(book["proceeds"])
    parts.append("Narrated with an AI voice made with ElevenLabs, from the author's own text.")
    return "\n\n".join(parts)


def write_meta(out: Path, title: str, description: str, tags: list[str], short: bool) -> dict:
    meta = {"title": title[:100], "description": description[:4900], "tags": tags[:15],
            "categoryId": "27", "short": short}
    out.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta


def first_words(text: str, n: int = 28) -> str:
    w = text.split()
    return " ".join(w[:n]) + ("…" if len(w) > n else "")


# ---------------------------------------------------------------- commands

def make_shorts(book, slug, chapters, args, outdir: Path) -> list[Path]:
    made = []
    for n, p in enumerate(pick_passages(chapters, args.count), 1):
        base = outdir / f"short-{n:02d}"
        img, aud, cap = base.with_suffix(".png"), base.with_suffix(".mp3"), base.with_suffix(".srt")
        card(book, p["chapter"], (1080, 1920), img, outdir)
        narrate(p["text"], aud, args)
        srt(p["text"], duration(aud), cap)
        video(img, aud, base.with_suffix(".mp4"), cap)
        title = f"{book['title']}: “{first_words(p['text'], 8)}” #Shorts"
        write_meta(base.with_suffix(".json"), title,
                   describe(book, f"From {p['chapter']}, {book['title']} by Travis Vought."),
                   book.get("tags", []) + ["Shorts"], True)
        made.append(base.with_suffix(".mp4"))
        print(f"short {n}: {p['words']} words from {p['chapter']}")
    return made


def make_chapter(book, slug, chapters, args, outdir: Path) -> list[Path]:
    idx = args.chapter - 1
    if not 0 <= idx < len(chapters):
        raise SystemExit(f"Chapter {args.chapter} not found; this book has {len(chapters)}: "
                         + "; ".join(c["title"] for c in chapters))
    ch = chapters[idx]
    base = outdir / f"chapter-{args.chapter:02d}"
    img, aud = base.with_suffix(".png"), base.with_suffix(".mp3")
    card(book, ch["title"], (1920, 1080), img, outdir)
    narrate(f"{ch['title']}.\n\n{ch['text']}", aud, args)
    video(img, aud, base.with_suffix(".mp4"))
    write_meta(base.with_suffix(".json"), f"{book['title']}, {ch['title']} | Full chapter",
               describe(book, f"{ch['title']} of {book['title']} by Travis Vought, read in full.",
                        first_words(ch["text"], 45)),
               book.get("tags", []), False)
    print(f"chapter {args.chapter}: {ch['title']}, {len(ch['text'].split())} words")
    return [base.with_suffix(".mp4")]


def make_full(book, slug, chapters, args, outdir: Path) -> list[Path]:
    audios, marks, t = [], [], 0.0
    for n, ch in enumerate(chapters, 1):
        a = outdir / f"full-part-{n:02d}.mp3"
        narrate(f"{ch['title']}.\n\n{ch['text']}", a, args)
        marks.append(f"{clock(t)} {ch['title']}")
        t += duration(a)
        audios.append(a)
        print(f"  {ch['title']}: done")
    base = outdir / "full-book"
    concat(audios, base.with_suffix(".mp3"))
    for a in audios:
        a.unlink()
    card(book, "The complete book", (1920, 1080), base.with_suffix(".png"), outdir)
    video(base.with_suffix(".png"), base.with_suffix(".mp3"), base.with_suffix(".mp4"))
    write_meta(base.with_suffix(".json"), f"{book['title']} by Travis Vought | Full audiobook",
               describe(book, f"The whole of {book['title']} by Travis Vought, free to listen.",
                        "Chapters\n" + "\n".join(marks)),
               book.get("tags", []), False)
    print(f"full book: {len(chapters)} chapters, {clock(t)}")
    return [base.with_suffix(".mp4")]


def clock(s: float) -> str:
    s = int(s)
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


# ---------------------------------------------------------------- upload

def upload(mp4: Path, privacy: str) -> str:
    """Upload one video with its .json metadata. Returns the video URL."""
    meta = json.loads(mp4.with_suffix(".json").read_text(encoding="utf-8"))
    need = ["YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"]
    missing = [n for n in need if not os.environ.get(n)]
    if missing:
        raise SystemExit("Upload needs " + ", ".join(missing) + " in the environment.")
    tok = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://oauth2.googleapis.com/token", method="POST",
        data=urllib.parse.urlencode({
            "client_id": os.environ["YOUTUBE_CLIENT_ID"],
            "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
            "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"],
            "grant_type": "refresh_token"}).encode()), timeout=60).read())["access_token"]
    body = {"snippet": {"title": meta["title"], "description": meta["description"],
                        "tags": meta["tags"], "categoryId": meta["categoryId"]},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    start = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(mp4.stat().st_size)})
    loc = urllib.request.urlopen(start, timeout=60).headers["Location"]
    put = urllib.request.Request(loc, data=mp4.read_bytes(), method="PUT",
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})
    vid = json.loads(urllib.request.urlopen(put, timeout=3600).read())["id"]
    return f"https://youtu.be/{vid}"


# ---------------------------------------------------------------- main

def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("kind", choices=["plan", "shorts", "chapter", "full"])
    ap.add_argument("--book", required=True, help="key in books.json")
    ap.add_argument("--text", required=True, type=Path, help="the book as .md or .txt")
    ap.add_argument("--chapter", type=int, default=1, help="chapter number for 'chapter'")
    ap.add_argument("--count", type=int, default=5, help="how many Shorts")
    ap.add_argument("--voice", help="ElevenLabs voice ID (else ELEVENLABS_VOICE_ID)")
    ap.add_argument("--silent", action="store_true", help="test without ElevenLabs: silent audio")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--upload", action="store_true", help="upload the finished videos to YouTube")
    ap.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    args = ap.parse_args(argv)

    books = json.loads((HERE / "books.json").read_text(encoding="utf-8"))
    if args.book not in books:
        raise SystemExit(f"Unknown book '{args.book}'. Known: {', '.join(k for k in books if not k.startswith('_'))}")
    book = books[args.book]
    chapters = read_chapters(args.text)

    if args.kind == "plan":
        total = sum(len(c["text"].split()) for c in chapters)
        print(f"{book['title']}: {len(chapters)} chapters, {total:,} words, "
              f"about {clock(total / WPM * 60)} narrated, {sum(len(c['text']) for c in chapters):,} characters")
        for n, c in enumerate(chapters, 1):
            print(f"  {n:2d}. {c['title']} ({len(c['text'].split()):,} words)")
        print(f"  {len(pick_passages(chapters, 999))} passages fit a one-minute Short")
        return

    outdir = args.out / args.book
    outdir.mkdir(parents=True, exist_ok=True)
    made = {"shorts": make_shorts, "chapter": make_chapter, "full": make_full}[args.kind](
        book, args.book, chapters, args, outdir)
    for m in made:
        print(f"made {m}")
    if args.upload:
        if args.silent:
            raise SystemExit("Not uploading silent test videos.")
        for m in made:
            print(f"uploaded {m.name} ({args.privacy}): {upload(m, args.privacy)}")


if __name__ == "__main__":
    main()
