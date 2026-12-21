#!/usr/bin/env python3
"""Checks Free Compliance School data files (tools/compliance/industries/*.json).

    python3 tools/compliance_check.py                      # every file
    python3 tools/compliance_check.py tools/compliance/industries/aml.json

Exits non-zero and prints each problem when a file breaks the rules in tools/compliance/SCHEMA.md.
"""
import json, os, re, sys, glob, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "compliance", "industries")
ICONS = set("bank shield leaf store truck heart people food glass target child lock gavel check doc scale wheelchair home car scissors hammer calculator phone tent medical gem".split())
KINDS = set("statute regulator government organization compilation news research".split())
LEVELS = {"federal", "state", "local", "industry"}
ANSWERS = {"yes", "no", "depends"}
REQUIRED = {"required", "expected", "good-practice"}
PLACEHOLDERS = set("business address owner owner_title compliance_lead phone email effective review_date license state_name regulator".split())
SIZES = {"solo", "small", "mid", "large"}
TOP = ["id", "name", "short", "icon", "audience", "as_of", "summary", "regulators", "lessons", "programs",
       "templates", "sources"]
URL = re.compile(r"^https?://[^\s]+$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def template_ids(path):
    try:
        return {t["id"] for t in json.load(open(path))["templates"]}
    except Exception:
        return set()


def check(path, basics_templates):
    errs = []
    try:
        d = json.load(open(path))
    except Exception as e:
        return [f"not valid JSON: {e}"]
    for k in TOP:
        if k not in d:
            errs.append(f"missing key {k}")
    if errs:
        return errs
    fid = os.path.splitext(os.path.basename(path))[0]
    if d["id"] != fid:
        errs.append(f"id {d['id']!r} does not match file name {fid!r}")
    if d["icon"] not in ICONS:
        errs.append(f"icon {d['icon']!r} not allowed")
    if len(d["short"]) > 30:
        errs.append("short is longer than 30 characters")
    today = datetime.date.today().isoformat()
    srcs = {}
    for s in d["sources"]:
        sid = s.get("id")
        if not sid:
            errs.append("a source has no id"); continue
        if sid in srcs:
            errs.append(f"duplicate source id {sid}")
        srcs[sid] = s
        if s.get("kind") not in KINDS:
            errs.append(f"source {sid}: kind {s.get('kind')!r} not allowed")
        if not URL.match(s.get("url") or ""):
            errs.append(f"source {sid}: bad url")
        r = s.get("retrieved_on") or ""
        if not DATE.match(r) or r > today:
            errs.append(f"source {sid}: retrieved_on {r!r} must be a past date YYYY-MM-DD")
        if not s.get("title"):
            errs.append(f"source {sid}: no title")
    used = set()

    def ids(obj, where, need=True):
        got = obj.get("source_ids") or []
        if need and not got:
            errs.append(f"{where}: no source_ids")
        for i in got:
            used.add(i)
            if i not in srcs:
                errs.append(f"{where}: unknown source id {i}")

    for r in d["regulators"]:
        ids(r, f"regulator {r.get('name')}")
        if r.get("level") not in LEVELS:
            errs.append(f"regulator {r.get('name')}: level {r.get('level')!r}")
    if d.get("state_directory"):
        ids(d["state_directory"], "state_directory")
    for i, s in enumerate(d.get("first_steps", [])):
        ids(s, f"first step {i+1}")
    if not 3 <= len(d["lessons"]) <= 12:
        errs.append(f"{len(d['lessons'])} lessons (want 3-12)")
    lids = set()
    for l in d["lessons"]:
        w = f"lesson {l.get('id')}"
        if l.get("id") in lids:
            errs.append(f"{w}: duplicate id")
        lids.add(l.get("id"))
        for k in ("title", "plain"):
            if not l.get(k):
                errs.append(f"{w}: no {k}")
        ids(l, w)
        for q in l.get("qa", []):
            if q.get("a") not in ANSWERS:
                errs.append(f"{w}: answer {q.get('a')!r} for {q.get('q')!r}")
            ids(q, f"{w} Q {q.get('q','')[:40]!r}")
    tids = {t.get("id") for t in d["templates"]}
    if len(tids) != len(d["templates"]):
        errs.append("duplicate template ids")
    if fid != "basics":
        clash = tids & basics_templates
        if clash:
            errs.append(f"template ids also used in basics.json: {sorted(clash)}")
    for p in d["programs"]:
        w = f"program {p.get('template')}"
        if p.get("template") not in tids | basics_templates:
            errs.append(f"{w}: no such template")
        if p.get("required") not in REQUIRED:
            errs.append(f"{w}: required {p.get('required')!r}")
        ids(p, w)
    for x in d.get("deadlines", []):
        ids(x, f"deadline {x.get('what','')[:40]!r}")
    for x in d.get("mistakes", []):
        ids(x, f"mistake {x.get('title')!r}")
    for x in d.get("pain_points", []):
        ids(x, f"pain point {x.get('title')!r}")
        for r in x.get("reform_ideas", []):
            ids(r, f"reform idea {r.get('idea','')[:40]!r}")
    if d.get("push_back"):
        ids(d["push_back"], "push_back", need=False)
    if not 3 <= len(d["templates"]) <= 12:
        errs.append(f"{len(d['templates'])} templates (want 3-12)")
    ph = re.compile(r"\{(\w+)\}")

    def text_ok(s, w):
        for m in ph.findall(s):
            if m not in PLACEHOLDERS:
                errs.append(f"{w}: unknown placeholder {{{m}}}")

    for t in d["templates"]:
        w = f"template {t.get('id')}"
        for k in ("name", "summary", "sections", "risk", "tested"):
            if not t.get(k):
                errs.append(f"{w}: no {k}")
        if t.get("icon") and t["icon"] not in ICONS:
            errs.append(f"{w}: icon {t['icon']!r}")
        ids(t, w, need=False)
        for k in (t.get("by_size") or {}):
            if k not in SIZES:
                errs.append(f"{w}: by_size key {k!r}")
        text_ok(json.dumps(t, ensure_ascii=False), w)
        for s in t.get("sections", []):
            if not s.get("h"):
                errs.append(f"{w}: a section has no heading")
            for b in s.get("blocks", []):
                keys = set(b) & {"p", "ul", "ol", "table"}
                if len(keys) != 1:
                    errs.append(f"{w}: block with keys {sorted(b)}")
                if "table" in b and (not isinstance(b["table"], list) or len(b["table"]) < 1):
                    errs.append(f"{w}: empty table")
    unused = set(srcs) - used
    if unused:
        errs.append(f"sources never cited: {sorted(unused)}")
    return errs


def all_template_ids(skip):
    seen = {}
    for f in glob.glob(os.path.join(DIR, "*.json")):
        if os.path.abspath(f) == os.path.abspath(skip):
            continue
        for i in template_ids(f):
            seen[i] = os.path.basename(f)
    return seen


def main(argv):
    files = argv or sorted(glob.glob(os.path.join(DIR, "*.json")))
    basics = template_ids(os.path.join(DIR, "basics.json"))
    bad = 0
    for f in files:
        errs = check(f, basics if not f.endswith("basics.json") else set())
        other = all_template_ids(f)
        for i in sorted(template_ids(f)):
            if i in other and not f.endswith("basics.json") and other[i] != "basics.json":
                errs.append(f"template id {i} also used in {other[i]}")
        if errs:
            bad += 1
            print(f"{f}: {len(errs)} problem(s)")
            for e in errs[:60]:
                print("  -", e)
        else:
            print(f"{f}: ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
