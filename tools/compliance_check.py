#!/usr/bin/env python3
"""Checks Free Compliance School data files (tools/compliance/industries/*.json).

    python3 tools/compliance_check.py                      # every file
    python3 tools/compliance_check.py tools/compliance/industries/aml.json
    python3 tools/compliance_check.py --states             # every 50-state file (states/*.json)
    python3 tools/compliance_check.py --states tools/compliance/states/salons.json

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


STATES_DIR = os.path.join(HERE, "compliance", "states")
STATES = [("AL", "Alabama"), ("AK", "Alaska"), ("AZ", "Arizona"), ("AR", "Arkansas"), ("CA", "California"),
          ("CO", "Colorado"), ("CT", "Connecticut"), ("DE", "Delaware"), ("DC", "District of Columbia"),
          ("FL", "Florida"), ("GA", "Georgia"), ("HI", "Hawaii"), ("ID", "Idaho"), ("IL", "Illinois"),
          ("IN", "Indiana"), ("IA", "Iowa"), ("KS", "Kansas"), ("KY", "Kentucky"), ("LA", "Louisiana"),
          ("ME", "Maine"), ("MD", "Maryland"), ("MA", "Massachusetts"), ("MI", "Michigan"), ("MN", "Minnesota"),
          ("MS", "Mississippi"), ("MO", "Missouri"), ("MT", "Montana"), ("NE", "Nebraska"), ("NV", "Nevada"),
          ("NH", "New Hampshire"), ("NJ", "New Jersey"), ("NM", "New Mexico"), ("NY", "New York"),
          ("NC", "North Carolina"), ("ND", "North Dakota"), ("OH", "Ohio"), ("OK", "Oklahoma"), ("OR", "Oregon"),
          ("PA", "Pennsylvania"), ("RI", "Rhode Island"), ("SC", "South Carolina"), ("SD", "South Dakota"),
          ("TN", "Tennessee"), ("TX", "Texas"), ("UT", "Utah"), ("VT", "Vermont"), ("VA", "Virginia"),
          ("WA", "Washington"), ("WV", "West Virginia"), ("WI", "Wisconsin"), ("WY", "Wyoming")]
STATUSES = {"checked", "partial", "no-state-license", "not-checked"}
HTTPS = re.compile(r"^https://[^\s]+$")


def check_states(path):
    errs = []
    today = datetime.date.today().isoformat()
    try:
        d = json.load(open(path))
    except Exception as e:
        return [f"not valid JSON: {e}"]
    cid = os.path.splitext(os.path.basename(path))[0]
    if d.get("course") != cid:
        errs.append(f"course should be {cid!r}")
    if not os.path.exists(os.path.join(DIR, cid + ".json")):
        errs.append(f"no course file industries/{cid}.json")
    if not DATE.match(str(d.get("as_of", ""))) or d.get("as_of", "") > today:
        errs.append("as_of must be a past or present YYYY-MM-DD")
    if not str(d.get("what", "")).strip():
        errs.append("what is empty")
    for n in d.get("national", []):
        if not n.get("title") or not HTTPS.match(str(n.get("url", ""))):
            errs.append(f"national entry needs title and https url: {n}")
        if n.get("kind") not in ("official", "secondary"):
            errs.append(f"national kind must be official or secondary: {n.get('title')}")
        if not DATE.match(str(n.get("retrieved_on", ""))) or n.get("retrieved_on", "") > today:
            errs.append(f"national retrieved_on bad: {n.get('title')}")
    rows = d.get("states", [])
    codes = [(r.get("code"), r.get("name")) for r in rows]
    if codes != STATES:
        missing = [c for c, _ in STATES if c not in {x for x, _ in codes}]
        errs.append(f"states must be the 50 states plus DC in alphabetical order by name with exact names; missing {missing}")
    for r in rows:
        w = r.get("code", "?")
        st = r.get("status")
        if st not in STATUSES:
            errs.append(f"{w}: status {st!r}")
        ags = r.get("agencies") or []
        for a in ags:
            if not a.get("name"):
                errs.append(f"{w}: agency without a name")
            if a.get("url") and not HTTPS.match(a["url"]):
                errs.append(f"{w}: agency url must be https: {a['url']}")
        for k in ("lookup_url",):
            if r.get(k) and not HTTPS.match(r[k]):
                errs.append(f"{w}: {k} must be https")
        ru = r.get("rules")
        if ru is not None:
            if not ru.get("cite") and not ru.get("url"):
                errs.append(f"{w}: rules needs cite or url (or null)")
            if ru.get("url") and not HTTPS.match(ru["url"]):
                errs.append(f"{w}: rules url must be https")
        src = r.get("source_urls") or []
        for u in src:
            if not HTTPS.match(str(u)):
                errs.append(f"{w}: source url must be https: {u}")
        if st == "not-checked":
            if ags or r.get("lookup_url") or ru:
                errs.append(f"{w}: not-checked rows carry no agency, lookup or rules")
            continue
        if not src:
            errs.append(f"{w}: {st} row needs at least one source_url it was read from")
        if not DATE.match(str(r.get("retrieved_on", ""))) or r.get("retrieved_on", "") > today:
            errs.append(f"{w}: retrieved_on must be a past or present YYYY-MM-DD")
        if st in ("checked", "partial") and not any(a.get("url") for a in ags):
            errs.append(f"{w}: {st} row needs an agency with a url")
        if st == "checked" and not (r.get("lookup_url") or ru):
            errs.append(f"{w}: checked row needs a lookup_url or rules (else use partial)")
        if st == "no-state-license" and not r.get("note"):
            errs.append(f"{w}: no-state-license row needs a note saying who handles it")
    return errs


def main_states(argv):
    files = argv or sorted(glob.glob(os.path.join(STATES_DIR, "*.json")))
    bad = 0
    for f in files:
        errs = check_states(f)
        if errs:
            bad += 1
            print(f"{f}: {len(errs)} problem(s)")
            for e in errs[:60]:
                print("  -", e)
        else:
            print(f"{f}: ok")
    return 1 if bad else 0


def main(argv):
    if argv and argv[0] == "--states":
        return main_states(argv[1:])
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
