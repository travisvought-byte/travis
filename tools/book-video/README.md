# Book videos: ElevenLabs to YouTube

Turns Travis's books into narrated videos so the ideas reach people who will never buy a book. One text file per book makes three kinds of video:

| Kind | What it is | Shape |
|---|---|---|
| `shorts` | about a minute each, one passage (110 to 165 words, whole paragraphs), captions burned in | 1080 x 1920, for YouTube Shorts, Reels and TikTok |
| `chapter` | one chapter read in full over the cover | 1920 x 1080 |
| `full` | the whole book in one video, with chapter timestamps in the description | 1920 x 1080 |

Every video comes with a `.json` file holding a title, a description and tags. The description links the Kindle edition, the paperback where there is one, and travisvought.com, and says the voice is an AI voice made with ElevenLabs. Uploads set YouTube's "altered or synthetic content" flag for the same reason.

## Run it from GitHub

Actions tab > **Book videos (ElevenLabs to YouTube)** > Run workflow. Pick the book and the kind. The videos come back as a download on the run. Tick **upload** to also send them to the YouTube channel. They always go up as **private**; making one public is done by hand in YouTube Studio.

Repository secrets it reads (Settings > Secrets and variables > Actions). Nothing secret is ever stored in this repo.

- `ELEVENLABS_API_KEY`: from elevenlabs.io > Profile > API keys.
- `ELEVENLABS_VOICE_ID`: the voice to read with, from the voice's page in ElevenLabs.
- `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`: only to upload. A Google Cloud OAuth client with the YouTube Data API turned on and the `youtube.upload` scope.
- `BOOK_TEXTS_REPO`, `BOOK_TEXTS_TOKEN`: a **private** repository holding the full texts (`<book>.md`), and a token that can read it.

## Where the text comes from

Full book texts do not go in this public repo. Most of the books are in Kindle Unlimited, and KDP Select requires the ebook not be available free elsewhere, apart from a sample of up to about 10%. The narrated audio is a different format, but the text itself is not. So:

- Full texts live in the private repo named by `BOOK_TEXTS_REPO`.
- `texts/<book>.md` in this repo may hold short excerpts only, enough for Shorts.

Text format: Markdown or plain text. Each chapter starts with a `#` heading (or a line such as `Chapter Three: ...`, `Prologue`, `Epilogue`). A contents list and an "About" page are skipped. The book keys are in `books.json`.

## Run it on a computer

Needs Python 3.9+, ffmpeg and `pip install pillow`.

```
python3 tools/book-video/book_video.py plan    --book atlantis-to-eden --text atlantis.md
python3 tools/book-video/book_video.py shorts  --book atlantis-to-eden --text atlantis.md --count 5
python3 tools/book-video/book_video.py chapter --book atlantis-to-eden --text atlantis.md --chapter 3
python3 tools/book-video/book_video.py full    --book atlantis-to-eden --text atlantis.md
```

`plan` lists the chapters, word counts, roughly how long the narration runs and how many characters ElevenLabs will bill. Add `--silent` to test everything without an ElevenLabs key (silent audio of the right length). Add `--upload` to send finished videos to YouTube as private. Output goes to `tools/book-video/out/<book>/`, which git ignores.

## Adding a book

Add an entry to `books.json`: title, series line, Kindle ASIN, paperback ASIN if any, a cover image URL or repo path (without one the tool draws a title card in the site's colours), and tags. Set `proceeds` to print a line about where the money goes in every description, for example for a book whose royalties go to someone else.
