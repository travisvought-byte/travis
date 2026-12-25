#!/usr/bin/env python3
"""Builds the Free Compliance School at travisvought.com/compliance/.

Data: tools/compliance/industries/*.json (rules in tools/compliance/SCHEMA.md).
Check the data, then build, from the repo root:
    python3 tools/compliance_check.py
    python3 tools/build_compliance.py          # writes compliance/
    python3 tools/build_compliance.py --check  # fails if compliance/ is out of date
"""
import html, json, os, re, sys, glob, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "tools", "compliance", "industries")
STATES_DATA = os.path.join(ROOT, "tools", "compliance", "states")
OUT = os.path.join(ROOT, "compliance")
BASE = "https://travisvought.com/compliance/"
GIVE = "https://www.zeffy.com/en-US/donation-form/giving-tuesday-no-veteran-left-isolated"
EMAIL = "travis@vethomeguard.org"
REEFER = "https://the-reefer.com/cannabis-compliance.html"
REEFER_BUILDER = "https://the-reefer.com/cannabis-compliance-templates.html"
REEFER_DOCS = "https://the-reefer.com/cannabis-compliance-documents.html"  # one free policy per state rule: cannabis programs, and hemp businesses in 11 states (December 24, 2026)
REEFER_AOV = "https://the-reefer.com/ohio-anything-of-value-policy.html"  # OAC 1301:18-9-07, effective January 1, 2027 (read December 20, 2026)

# Course order on the home page: the foundation first, then by how many businesses each reaches.
ORDER = ["basics", "employers", "data-security", "accessibility", "nonprofits", "food", "contractors",
         "landlords", "events", "salons", "auto-dealers", "tax-preparers", "aml", "pawn-metals",
         "collections-lending", "health-privacy", "home-care", "residential-care", "alcohol", "tobacco-vape",
         "hemp", "trucking", "childcare", "charitable-gaming", "firearms"]

# Free sister guides that fit a course, shown as "Related free guides".
RELATED = {
    "accessibility": [("Mobility Talk", "https://mobilitytalk.org/", "Disability and mobility resources and advocacy")],
    "nonprofits": [("Grants for Real", "https://travisvought.com/grants/", "Finding and keeping grants, including grant compliance"),
                   ("Veteran resource guide", "https://guide.vethomeguard.org/", "For veterans posts and veteran-serving groups")],
    "charitable-gaming": [("Ohio Bingo hall tools", "https://www.ohiobingo.org/tools.html", "Free session sheets and records for Ohio halls"),
                          ("Find Bingo", "https://www.findbingo.org/", "Bingo halls in every state")],
    "childcare": [("Yoga Mom Talk", "https://www.yogamomtalk.com/", "Resources for mothers and parents in every state")],
    "employers": [("Earth Rules", "https://earthrules.org/", "Life skills, including work and money basics")],
    "aml": [("Cannabis banking under FinCEN's 2026 guidance", "https://travisvought.com/banking/", "For cannabis businesses and their banks"), ("Ohio cannabis anything-of-value policy", REEFER_AOV, "Required of Ohio licensees from January 1, 2027")],
    "tobacco-vape": [("The Reefer: cannabis and hemp compliance", REEFER, "Cannabis license rules by state, and hemp store rules in 11 states")],
    "data-security": [("Earth Rules: AI guide", "https://earthrules.org/ai/", "What AI is good for, with pros and cons")],
    "hemp": [("The Reefer: hemp business guides", REEFER + "#hemp", "State hemp licenses, rules and free policies for 11 states, plus every state cannabis program"),
             ("OhioWeed", "https://ohioweed.org/", "Ohio cannabis and hemp directory")],
    "home-care": [("Mobility Talk", "https://mobilitytalk.org/", "Disability and mobility resources and advocacy"),
                  ("Veteran resource guide", "https://guide.vethomeguard.org/", "Care and benefits for veterans and families")],
    "residential-care": [("Veteran resource guide", "https://guide.vethomeguard.org/", "Care and benefits for veterans and families"),
                         ("Mobility Talk", "https://mobilitytalk.org/", "Disability and mobility resources and advocacy")],
    "events": [("Find Bingo", "https://www.findbingo.org/", "Bingo halls and charity games in every state")],
    "landlords": [("Mobility Talk: know your rights", "https://mobilitytalk.org/know-your-rights.html", "Disability rights in housing and public places")],
    "pawn-metals": [("Cannabis banking under FinCEN's 2026 guidance", "https://travisvought.com/banking/", "How banks treat cash businesses now")],
}

SIZES = [("solo", "Just me", "A one-person business"),
         ("small", "2 to 10 people", "A small team"),
         ("mid", "11 to 100 people", "A growing business with a compliance lead"),
         ("large", "More than 100 people", "An enterprise or several sites")]

E = html.escape


def esc(s):
    return E(str(s if s is not None else ""), quote=True)


def ico(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="/compliance/assets/icons.svg#{name}"/></svg>'


def load():
    out = {}
    for f in glob.glob(os.path.join(DATA, "*.json")):
        d = json.load(open(f))
        out[d["id"]] = d
    missing = [i for i in ORDER if i not in out]
    extra = [i for i in out if i not in ORDER]
    if missing or extra:
        sys.exit(f"ORDER out of step with data: missing {missing}, extra {extra}")
    return [out[i] for i in ORDER]


def human_date(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return d.strftime("%B %-d, %Y")
    except Exception:
        return iso


# ---------------------------------------------------------------- page shell
GC = ('<script>window.goatcounter={path:function(){return "/travisvought.com"+location.pathname},'
      'referrer:function(){try{var u=new URL(document.referrer);return u.origin+u.pathname}catch(e){return ""}}};</script>'
      '<script data-goatcounter="https://vhg-guide.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>')


def css_version():
    import hashlib
    with open(os.path.join(OUT, "assets", "school.css"), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:10]


def page(path, title, desc, body, extra_head="", scripts=""):
    url = BASE + path
    CSSV = css_version()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Free Compliance School">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="https://travisvought.com/og.png">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#143229">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/compliance/assets/school.css?v={CSSV}">
{extra_head}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="wrap">
<header class="top"><a href="/compliance/">{ico("check", "logo")}Free Compliance School</a><nav aria-label="School"><a href="/compliance/#courses">Courses</a><a href="/compliance/builder/">Policy builder</a><a href="/compliance/reform/">Fix a rule</a></nav></header>
<main id="main" tabindex="-1">
{body}
</main>
<footer>
<div class="give">{ico("heart")}<p>Every course, answer and template here is free, with no sign-up. If it saved you time, money or a headache, you can give whatever it was worth to you to <a href="{GIVE}">Veteran Home Guardians</a>, the Ohio veteran nonprofit that shares this school.</p></div>
<p>These are plain-language summaries of the cited sources, each with the date it was read. They are not legal advice. A rule can change after the date shown; check the linked source before you rely on it.</p>
<p>Something out of date or wrong? <a href="mailto:{EMAIL}?subject=Compliance%20School%20correction">Tell me</a> and I'll fix it. The templates are yours to copy, change and use.</p>
<p>Created by Travis Vought, Marengo, Ohio, the Heart of America. <a href="/">All of Travis's free guides</a> · <a href="{REEFER}">Cannabis compliance on The Reefer</a> · <a href="https://vethomeguard.org/">Veteran Home Guardians</a> · <a href="/privacy/">Privacy</a></p>
</footer>
</div>
{scripts}{GC}
</body>
</html>
"""


# ---------------------------------------------------------------- sources
class Refs:
    """Numbers sources in the order a page first cites them."""

    def __init__(self, d):
        self.d = d
        self.src = {s["id"]: s for s in d["sources"]}
        self.num = {}

    def cite(self, ids):
        out = []
        for i in ids or []:
            if i not in self.src:
                continue
            if i not in self.num:
                self.num[i] = len(self.num) + 1
            n = self.num[i]
            out.append(f'<a class="ref" href="#s-{esc(i)}" aria-label="Source {n}: {esc(self.src[i]["title"])}">{n}</a>')
        return f'<span class="refs">{"".join(out)}</span>' if out else ""

    def listing(self):
        rows = []
        for i, n in sorted(self.num.items(), key=lambda x: x[1]):
            s = self.src[i]
            kind = s.get("kind", "")
            label = {"statute": "Law or rule", "regulator": "Regulator", "government": "Government",
                     "organization": "Organization (secondary)", "compilation": "Compilation (secondary)",
                     "news": "News (secondary)", "research": "Research (secondary)"}.get(kind, kind)
            pub = f'{esc(s.get("publisher"))}. ' if s.get("publisher") else ""
            rows.append(f'<li id="s-{esc(i)}" value="{n}"><a href="{esc(s["url"])}">{esc(s["title"])}</a>. {pub}'
                        f'<span class="kind">{esc(label)}</span>, read {esc(human_date(s.get("retrieved_on", "")))}.</li>')
        return "\n".join(rows)


ANS = {"yes": ("yes", "Yes"), "no": ("no", "No"), "depends": ("depends", "It depends")}
REQ = {"required": ("req", "Required"), "expected": ("exp", "Expected"), "good-practice": ("good", "Good practice")}


def load_states():
    out = {}
    for f in sorted(glob.glob(os.path.join(STATES_DATA, "*.json"))):
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        out[d["course"]] = d
    return out


STATUS = {"checked": "Checked", "partial": "Agency checked", "no-state-license": "No state license",
          "not-checked": "Not checked yet"}


def states_count(sd):
    return sum(1 for r in sd["states"] if r["status"] != "not-checked")


def states_page(c, sd):
    cid = c["id"]
    b = [f'<p class="crumb"><a href="/compliance/">Free Compliance School</a> / <a href="/compliance/{cid}/">{esc(c["name"])}</a> / Every state</p>']
    b.append(f'<div class="hero">{ico(c["icon"], "big")}<div><h1>{esc(c["short"])}: who\'s in charge in every state</h1>'
             f'<p class="lede">{esc(sd["what"])}</p></div></div>')
    n = states_count(sd)
    b.append(f'<p>{n} of 51 rows are filled in (the 50 states and DC), each from the official pages listed in its row, read {esc(human_date(sd["as_of"]))}. '
             f'Find your state below, then open the agency to confirm the current rules and fees. The <a href="/compliance/{cid}/">course</a> uses Ohio as the worked example.</p>')
    b.append('<div class="st-filter"><label for="st-q">Find a state</label><input id="st-q" type="search" autocomplete="off" '
             'placeholder="Type a state name or code" aria-controls="st-table"><span id="st-n" class="st-key" role="status" aria-live="polite"></span></div>')
    b.append('<p class="st-key"><b>Checked</b>: agency and its lookup or law were read. <b>Agency checked</b>: the agency was confirmed; the other links were not yet. '
             '<b>No state license</b>: the state does not license this itself; the note says who does.</p>')
    b.append(f'<div class="st-wrap"><table class="st" id="st-table"><caption>{esc(c["short"])}: regulator, license lookup and law by state</caption>'
             '<thead><tr><th scope="col">State</th><th scope="col">Who\'s in charge</th><th scope="col">License lookup</th><th scope="col">Law or rules</th><th scope="col">Status</th></tr></thead><tbody>')
    for r in sd["states"]:
        ags = "<br>".join((f'<a href="{esc(a["url"])}">{esc(a["name"])}</a>' if a.get("url") else esc(a["name"]))
                          + (f' <span class="stn">{esc(a["covers"])}</span>' if a.get("covers") else "") for a in r.get("agencies") or [])
        if r.get("note"):
            ags += f'<span class="stn">{esc(r["note"])}</span>'
        look = f'<a href="{esc(r["lookup_url"])}">Look up a license<span class="sr"> in {esc(r["name"])}</span></a>' if r.get("lookup_url") else ""
        ru = r.get("rules") or {}
        law = (f'<a href="{esc(ru["url"])}">{esc(ru.get("cite") or "Law")}</a>' if ru.get("url") else esc(ru.get("cite", "")))
        src = r.get("source_urls") or []
        srcs = (" ".join(f'<a class="srcl" href="{esc(u)}">source {i}<span class="sr"> for {esc(r["name"])}</span></a>' for i, u in enumerate(src, 1))
                + (f'<span class="stn">read {esc(human_date(r["retrieved_on"]))}</span>' if r.get("retrieved_on") and src else ""))
        cls = ' class="oh"' if r["code"] == "OH" else ""
        b.append(f'<tr{cls} data-s="{esc((r["name"] + " " + r["code"]).lower())}"><th scope="row">{esc(r["name"])}</th><td>{ags or "<span class=stn>Not checked yet</span>"}</td>'
                 f'<td>{look}</td><td>{law}</td><td><span class="stat">{esc(STATUS[r["status"]])}</span> {srcs}</td></tr>')
    b.append("</tbody></table></div>")
    if sd.get("national"):
        b.append(f'<h2 id="lists">{ico("gavel")}All-state lists used</h2><ul class="srcs">')
        for x in sd["national"]:
            kind = "Official" if x.get("kind") == "official" else "Secondary"
            pub = f'{esc(x.get("publisher"))}. ' if x.get("publisher") else ""
            b.append(f'<li><a href="{esc(x["url"])}">{esc(x["title"])}</a>. {pub}<span class="kind">{kind}</span>, read {esc(human_date(x["retrieved_on"]))}.</li>')
        b.append("</ul>")
    if sd.get("gaps"):
        b.append('<details class="gaps"><summary>What we\'re still checking</summary><ul>' + "".join(f"<li>{esc(g)}</li>" for g in sd["gaps"]) + "</ul></details>")
    b.append(f'<p class="cta"><a class="btn" href="/compliance/builder/?courses={cid}">{ico("doc")}Build your policies</a>'
             f'<a class="btn ghost" href="/compliance/{cid}/">Back to the course</a></p>')
    js = ('<script>(function(){var q=document.getElementById("st-q"),n=document.getElementById("st-n"),'
          'rows=[].slice.call(document.querySelectorAll("#st-table tbody tr"));function f(){var v=q.value.trim().toLowerCase(),k=0;'
          'rows.forEach(function(r){var on=!v||r.getAttribute("data-s").indexOf(v)>-1;r.hidden=!on;if(on)k++});'
          'n.textContent=v?k+" of "+rows.length+" shown":""}q.addEventListener("input",f)})();</script>\n')
    title = f'{c["short"]}: regulators in all 50 states and DC'
    desc = f'Who regulates {c["short"].lower()} in each state, with license lookups and the law, from official sources. Free Compliance School.'
    return page(f"{cid}/states/", title, desc, "\n".join(b), scripts=js)


def course_page(d, all_courses, states=None):
    R = Refs(d)
    cid = d["id"]
    b = []
    b.append(f'<p class="crumb"><a href="/compliance/">Free Compliance School</a> / Course</p>')
    b.append(f'<div class="hero">{ico(d["icon"], "big")}<div><h1>{esc(d["name"])}</h1><p class="lede">{esc(d["audience"])}</p></div></div>')
    b.append(f'<p>{esc(d["summary"])}</p>')
    nq = sum(len(l.get("qa", [])) for l in d["lessons"])
    b.append(f'<ul class="stats" aria-label="This course at a glance">'
             f'<li>{ico("doc")}<b>{len(d["lessons"])}</b> lessons</li>'
             f'<li>{ico("check")}<b>{nq}</b> yes or no answers</li>'
             f'<li>{ico("scale")}<b>{len(d["templates"])}</b> policy templates</li>'
             f'<li>{ico("gavel")}<b>{len(d["sources"])}</b> sources, checked {esc(human_date(d["as_of"]))}</li></ul>')
    b.append(f'<p class="cta"><a class="btn" href="/compliance/builder/?courses={cid}">{ico("doc")}Build your policies for this</a>'
             f'<a class="btn ghost" href="#lessons">Start the course</a></p>')
    jumps = [("who", "Who's in charge"), ("start", "First steps"), ("lessons", "Lessons"), ("policies", "Written policies"),
             ("calendar", "Calendar"), ("mistakes", "Common mistakes"), ("push-back", "Push back"), ("sources", "Sources")]
    if not d.get("deadlines"):
        jumps = [j for j in jumps if j[0] != "calendar"]
    b.append('<nav aria-label="On this page"><ul class="jump">' + "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in jumps) + "</ul></nav>")

    # regulators
    b.append(f'<h2 id="who">{ico("gavel")}Who\'s in charge</h2><ul class="cards">')
    for r in d["regulators"]:
        lvl = {"federal": "Federal", "state": "State", "local": "Local", "industry": "Industry"}.get(r.get("level"), "")
        name = f'<a href="{esc(r["url"])}">{esc(r["name"])}</a>' if r.get("url") else esc(r["name"])
        b.append(f'<li><span class="where">{lvl}</span><b>{name}</b><span class="what">{esc(r.get("role"))}</span>{R.cite(r.get("source_ids"))}</li>')
    b.append("</ul>")
    if states:
        b.append(f'<p class="cta"><a class="btn ghost" href="/compliance/{cid}/states/">{ico("gavel")}Every state\'s regulator, license lookup and law</a></p>')
    sd = d.get("state_directory")
    if sd and sd.get("url"):
        b.append(f'<p>Outside Ohio? Start with <a href="{esc(sd["url"])}">{esc(sd["title"])}</a>.{R.cite(sd.get("source_ids"))}</p>')

    # first steps
    if d.get("first_steps"):
        b.append(f'<h2 id="start">{ico("check")}First steps</h2><ol class="steps">')
        for s in d["first_steps"]:
            cit = f' <span class="cite">{esc(s["citation"])}</span>' if s.get("citation") else ""
            b.append(f'<li><b>{esc(s["step"])}.</b> {esc(s.get("detail"))}{cit}{R.cite(s.get("source_ids"))}</li>')
        b.append("</ol>")

    # lessons
    b.append(f'<h2 id="lessons">{ico("doc")}Lessons</h2>')
    b.append('<ol class="toc">' + "".join(f'<li><a href="#{esc(l["id"])}">{esc(l["title"])}</a></li>' for l in d["lessons"]) + "</ol>")
    for i, l in enumerate(d["lessons"], 1):
        b.append(f'<section class="lesson" id="{esc(l["id"])}" aria-labelledby="{esc(l["id"])}-h">')
        b.append(f'<h3 id="{esc(l["id"])}-h"><span class="num">{i}</span>{esc(l["title"])}</h3>')
        b.append(f'<p>{esc(l["plain"])}{R.cite(l.get("source_ids"))}</p>')
        if l.get("how"):
            b.append('<h4>How to meet it</h4><ul class="how">' + "".join(f"<li>{esc(h)}</li>" for h in l["how"]) + "</ul>")
        if l.get("qa"):
            b.append('<h4>Quick answers</h4><dl class="qa">')
            for q in l["qa"]:
                cls, word = ANS.get(q["a"], ("depends", q["a"]))
                cit = f' <span class="cite">{esc(q["citation"])}</span>' if q.get("citation") else ""
                b.append(f'<div><dt>{esc(q["q"])}</dt><dd><span class="ans {cls}">{ico(cls)}{word}</span> {esc(q.get("detail"))}{cit}{R.cite(q.get("source_ids"))}</dd></div>')
            b.append("</dl>")
        b.append("</section>")

    # programs
    tpl = {t["id"]: t for t in d["templates"]}
    basics_tpl = {t["id"]: t for t in all_courses["basics"]["templates"]} if cid != "basics" else {}
    b.append(f'<h2 id="policies">{ico("scale")}Written policies you need</h2>')
    b.append('<p>What the rules call for in writing, why each rule exists, and how inspectors and auditors check it. Each one links to a free template you can tailor in the policy builder.</p><ul class="progs">')
    for p in d["programs"]:
        t = tpl.get(p["template"]) or basics_tpl.get(p["template"]) or {"name": p["template"]}
        cls, word = REQ.get(p["required"], ("good", p["required"]))
        must = "".join(f"<li>{esc(m)}</li>" for m in p.get("must_include", []))
        cit = f'<span class="cite">{esc(p["citation"])}</span>' if p.get("citation") else ""
        b.append(f'<li><div class="prog-h"><b>{esc(t["name"])}</b><span class="tag {cls}">{word}</span></div>'
                 f'<p class="who">{esc(p.get("who"))} {cit}{R.cite(p.get("source_ids"))}</p>'
                 + (f'<p class="why"><b>Why it exists:</b> {esc(t["risk"])}</p><p class="why"><b>How it gets checked:</b> {esc(t["tested"])}</p>' if t.get("risk") else "")
                 + (f'<details><summary>What it must cover</summary><ul>{must}</ul></details>' if must else "")
                 + f'<a class="mini" href="/compliance/builder/?courses={cid}&amp;pick={esc(p["template"])}">Build this policy</a></li>')
    b.append("</ul>")
    others = [t for t in d["templates"] if t["id"] not in {p["template"] for p in d["programs"]}]
    if others:
        b.append("<p>Also in the builder for this course: " + ", ".join(esc(t["name"]) for t in others) + ".</p>")

    # calendar
    if d.get("deadlines"):
        b.append(f'<h2 id="calendar">{ico("doc")}Calendar: filings and dates</h2><ul class="cal">')
        for x in d["deadlines"]:
            cit = f' <span class="cite">{esc(x["citation"])}</span>' if x.get("citation") else ""
            b.append(f'<li><b>{esc(x["what"])}</b><span class="when">{esc(x.get("when"))}</span>{cit}{R.cite(x.get("source_ids"))}</li>')
        b.append("</ul>")

    # mistakes
    if d.get("mistakes"):
        b.append(f'<h2 id="mistakes">{ico("no")}Common mistakes</h2><ul class="cards">')
        for x in d["mistakes"]:
            b.append(f'<li><b>{esc(x["title"])}</b><span class="what">{esc(x.get("detail"))}</span>{R.cite(x.get("source_ids"))}</li>')
        b.append("</ul>")

    # push back
    b.append(f'<h2 id="push-back">{ico("people")}When a rule doesn\'t work in real life</h2>')
    b.append("<p>Rules get changed when the people who live under them explain, with specifics, what a rule costs and what would work better. "
             "Here is where this rule makes real life hard, what others have proposed or already do, and who to tell.</p>")
    for x in d.get("pain_points", []):
        b.append(f'<div class="pain"><h3>{esc(x["title"])}</h3><p class="who"><b>Who feels it:</b> {esc(x.get("who"))}</p>'
                 f'<p>{esc(x.get("problem"))}{R.cite(x.get("source_ids"))}</p>')
        if x.get("reform_ideas"):
            b.append('<h4>Changes people could ask for</h4><ul class="ideas">')
            for r in x["reform_ideas"]:
                b.append(f'<li><b>{esc(r["idea"])}.</b> {esc(r.get("example"))}{R.cite(r.get("source_ids"))}</li>')
            b.append("</ul>")
        b.append("</div>")
    pb = d.get("push_back") or {}
    rows = []
    if pb.get("rule_writer"):
        rows.append(f'<li><b>Who writes the rules:</b> {esc(pb["rule_writer"])}</li>')
    if pb.get("comment_url"):
        rows.append(f'<li><b>Comment on a rule:</b> <a href="{esc(pb["comment_url"])}">open rulemaking or docket</a>. You can also search any agency\'s open dockets on <a href="https://www.regulations.gov/">Regulations.gov</a>.</li>')
    if pb.get("feedback_url"):
        rows.append(f'<li><b>Tell the agency directly:</b> <a href="{esc(pb["feedback_url"])}">feedback or ombudsman page</a></li>')
    if pb.get("lawmakers"):
        rows.append(f'<li><b>Lawmakers:</b> {esc(pb["lawmakers"])}</li>')
    rows.append('<li><b>Find yours:</b> <a href="https://www.house.gov/representatives/find-your-representative">U.S. House</a> · '
                '<a href="https://www.senate.gov/senators/senators-contact.htm">U.S. Senate</a> · '
                '<a href="https://www.legislature.ohio.gov/legislators/find-my-legislators">Ohio legislators</a></li>')
    b.append(f'<ul class="pushlist">{"".join(rows)}</ul>{R.cite(pb.get("source_ids"))}')
    b.append('<p><a class="mini" href="/compliance/reform/">How to write a comment or letter that gets read</a></p>')

    # related and review
    rel = RELATED.get(cid)
    if rel:
        b.append(f'<h2 id="related">{ico("heart")}Related free guides</h2><ul class="cards">')
        for name, url, what in rel:
            b.append(f'<li><b><a href="{url}">{esc(name)}</a></b><span class="what">{esc(what)}</span></li>')
        b.append("</ul>")
    b.append(review_box())

    # sources and gaps
    b.append(f'<h2 id="sources">{ico("gavel")}Sources</h2>')
    b.append(f'<p>Every claim above links to its source by number. Laws and rules come first-hand from the code or the regulator where we could reach them; anything else is labeled secondary. Course checked {esc(human_date(d["as_of"]))}.</p>')
    b.append(f'<ol class="srcs">{R.listing()}</ol>')
    if d.get("gaps"):
        b.append('<details class="gaps"><summary>What we\'re still checking</summary><ul>' +
                 "".join(f"<li>{esc(g)}</li>" for g in d["gaps"]) + "</ul></details>")
    title = f'{d["name"]}: free compliance course'
    desc = f'Free plain-language compliance course: {d["summary"][:150]}'
    return page(f"{cid}/", title, desc, "\n".join(b))


def review_box():
    return (f'<div class="review">{ico("check", "big")}<div><h2 class="plain">Want a second set of eyes?</h2>'
            f'<p>Everything here is free to use on your own. If you\'d like an experienced reviewer to read the policies you built '
            f'against your rules and point out what\'s missing, Travis Vought (11 years in anti-money laundering and KYC compliance at '
            f'J.P. Morgan Asset Management, CAMS certified) reviews them by quote. '
            f'<a href="mailto:{EMAIL}?subject=Compliance%20review%20request">Email for a quote</a>. A review is not legal advice.</p></div></div>')


# ---------------------------------------------------------------- home
def home(courses):
    nl = sum(len(c["lessons"]) for c in courses)
    nq = sum(len(l.get("qa", [])) for c in courses for l in c["lessons"])
    nt = sum(len(c["templates"]) for c in courses)
    ns = sum(len(c["sources"]) for c in courses)
    b = []
    b.append(f'<div class="hero">{ico("check", "big")}<div><h1>Free Compliance School</h1>'
             '<p class="lede">Plain-language courses on the rules that govern regulated businesses, and a builder that writes your policies and procedures, from a one-person shop to an enterprise. Free for everyone.</p></div></div>')
    b.append(f'<ul class="stats" aria-label="The school at a glance"><li>{ico("doc")}<b>{len(courses)}</b> courses</li>'
             f'<li>{ico("check")}<b>{nq}</b> yes or no answers</li><li>{ico("scale")}<b>{nt}</b> policy templates</li>'
             f'<li>{ico("gavel")}<b>{ns}</b> cited sources</li></ul>')
    b.append('<ol class="three">'
             f'<li>{ico("doc", "big")}<b>Learn the rules</b><span>Each course says who regulates you, what the rules mean in everyday words, and gives yes or no answers with the law behind each.</span></li>'
             f'<li>{ico("scale", "big")}<b>Build your policies</b><span>Pick what your business does and how big it is. The builder writes a tailored manual you can edit, print or download for Word.</span></li>'
             f'<li>{ico("people", "big")}<b>Push back on bad rules</b><span>When a rule doesn\'t work in real life, see what others have proposed and who to tell, with sources.</span></li></ol>')
    b.append(f'<p class="cta"><a class="btn" href="/compliance/basics/">{ico("check")}Start with the basics</a><a class="btn ghost" href="/compliance/builder/">Go to the policy builder</a></p>')
    b.append(f'<h2 id="courses">{ico("doc")}Courses</h2><ul class="grid">')
    for c in courses:
        nq_c = sum(len(l.get("qa", [])) for l in c["lessons"])
        b.append(f'<li><a href="/compliance/{c["id"]}/">{ico(c["icon"], "big")}<b>{esc(c["short"])}</b>'
                 f'<span>{esc(c["audience"])}</span><small>{len(c["lessons"])} lessons · {nq_c} answers · {len(c["templates"])} templates</small></a></li>')
    b.append(f'<li><a href="{REEFER}">{ico("leaf", "big")}<b>Cannabis businesses</b>'
             '<span>Growers, processors, dispensaries, labs and hemp businesses: a guide for every state, on The Reefer.</span><small>Lives on the-reefer.com</small></a></li>')
    b.append(f'<li><a href="{REEFER_AOV}">{ico("scale", "big")}<b>Ohio cannabis: anything-of-value policy</b>'
             '<span>Required of every Ohio cannabis licensee from January 1, 2027 under OAC 1301:18-9-07: the rule in plain words, a checklist and a full policy to fill in free.</span><small>Lives on the-reefer.com</small></a></li>')
    b.append(f'<li><a href="{REEFER_DOCS}">{ico("leaf", "big")}<b>Cannabis: free policy documents by state</b>'
             '<span>Security, inventory, track and trace, waste, recalls, transport, training, ID checks, labels and advertising, each built around one state\'s rule with the citation.</span><small>Lives on the-reefer.com</small></a></li>')
    b.append("</ul>")
    b.append(f'<h2 id="sizes">{ico("people")}Right-sized for you</h2>')
    b.append('<p>The rules usually don\'t care how big you are, but how you meet them should. Every template says what changes at each size:</p><ul class="cards sizes">')
    for k, name, what in SIZES:
        b.append(f'<li><b>{name}</b><span class="what">{what}</span></li>')
    b.append("</ul>")
    b.append('<p>Larger businesses get a version and approval table on every policy, a named owner for each, and the shared program documents regulators look for first: a compliance charter, a risk assessment, independent testing and board reporting.</p>')
    b.append(f'<h2 id="how">{ico("gavel")}How this school is built</h2>')
    b.append('<ul class="how"><li>Every policy starts from why the rule exists and how a regulator or auditor checks it, so it works in practice and not only on paper.</li><li>Every claim links to a named source, with the date it was read. Laws and rules come from the code itself or the regulator wherever possible.</li>'
             '<li>Ohio is the worked example for state rules. Each course points to a list of every state\'s regulator where an official one exists.</li>'
             '<li>Nothing you type in the builder leaves your browser. There\'s no sign-up and no tracking of what you write.</li>'
             '<li>It is not legal advice. For a specific legal question, talk to a lawyer licensed in your state.</li></ul>')
    b.append(review_box())
    return page("", "Free Compliance School: plain rules and free policies for regulated businesses",
                f"Free plain-language compliance courses for {len(courses)} regulated industries, {nq} yes or no answers and {nt} tailorable policy templates, from a one-person shop to an enterprise.",
                "\n".join(b))


# ---------------------------------------------------------------- reform
def reform(courses):
    basics = next(c for c in courses if c["id"] == "basics")
    R = Refs(basics)
    b = []
    b.append(f'<div class="hero">{ico("people", "big")}<div><h1>Fix a rule that doesn\'t work</h1>'
             '<p class="lede">How rules get made and changed, how to write a comment or letter that gets read, and every change people have proposed across these courses.</p></div></div>')
    pl = next((l for l in basics["lessons"] if "push" in l["id"] or "push" in l["title"].lower()), None)
    if pl:
        b.append(f'<h2 id="how">{ico("gavel")}{esc(pl["title"])}</h2><p>{esc(pl["plain"])}{R.cite(pl.get("source_ids"))}</p>')
        if pl.get("how"):
            b.append('<ol class="steps">' + "".join(f"<li>{esc(h)}</li>" for h in pl["how"]) + "</ol>")
        if pl.get("qa"):
            b.append('<dl class="qa">')
            for q in pl["qa"]:
                cls, word = ANS.get(q["a"], ("depends", q["a"]))
                b.append(f'<div><dt>{esc(q["q"])}</dt><dd><span class="ans {cls}">{ico(cls)}{word}</span> {esc(q.get("detail"))}{R.cite(q.get("source_ids"))}</dd></div>')
            b.append("</dl>")
    b.append(f'<h2 id="letter">{ico("doc")}A comment or letter that gets read</h2><ol class="steps">'
             '<li><b>Say who you are in one line.</b> What your business does, where, and how many people work there.</li>'
             '<li><b>Name the exact rule.</b> The section number and, for a proposed rule, the docket number.</li>'
             '<li><b>Show the real cost.</b> Hours, dollars, forms, trips. Numbers from your own records carry the most weight.</li>'
             '<li><b>Offer a fix.</b> Point to a state or agency that already does it differently, from the lists below.</li>'
             '<li><b>Keep it short and send it where it counts.</b> The comment docket while it is open; your own lawmakers any time.</li></ol>')
    b.append('<ul class="pushlist"><li><b>Federal rules open for comment:</b> <a href="https://www.regulations.gov/">Regulations.gov</a> · <a href="https://www.federalregister.gov/">Federal Register</a></li>'
             '<li><b>Small business voice in federal rules:</b> <a href="https://advocacy.sba.gov/">SBA Office of Advocacy</a> · <a href="https://www.sba.gov/about-sba/oversight-advocacy/office-national-ombudsman">SBA National Ombudsman</a></li>'
             '<li><b>Ohio rules:</b> <a href="https://governor.ohio.gov/priorities/common-sense-initiative">Common Sense Initiative</a> · <a href="https://www.jcarr.state.oh.us/">JCARR</a></li>'
             '<li><b>Find your lawmakers:</b> <a href="https://www.house.gov/representatives/find-your-representative">U.S. House</a> · <a href="https://www.senate.gov/senators/senators-contact.htm">U.S. Senate</a> · <a href="https://www.legislature.ohio.gov/legislators/find-my-legislators">Ohio</a></li></ul>')
    b.append(f'<h2 id="ideas">{ico("scale")}Changes people have proposed, by course</h2>')
    b.append('<p>Each idea is tied to a place it is already done, a filed bill, an agency\'s own proposal or a government report. They are listed side by side so you can decide what fits; no idea here is endorsed.</p>')
    for c in courses:
        if not c.get("pain_points"):
            continue
        b.append(f'<h3>{ico(c["icon"])}<a href="/compliance/{c["id"]}/#push-back">{esc(c["short"])}</a></h3><ul class="ideas">')
        for x in c["pain_points"]:
            ideas = "; ".join(esc(r["idea"]) for r in x.get("reform_ideas", []))
            b.append(f'<li><b>{esc(x["title"])}.</b> {ideas}.</li>')
        b.append("</ul>")
    b.append(f'<p>Cannabis rules, state by state, with letters to lawmakers: <a href="https://the-reefer.com/cannabis-compliance-compare.html">compare state cannabis programs on The Reefer</a>.</p>')
    b.append(f'<h2 id="sources">{ico("gavel")}Sources</h2><p>Sources for each idea are on its course page. Sources for the steps above:</p><ol class="srcs">{R.listing()}</ol>')
    return page("reform/", "Fix a rule that doesn't work: comments, letters and proposed changes",
                "How to comment on a rule or write lawmakers, and every reform people have proposed across the Free Compliance School's courses, with sources.",
                "\n".join(b))


# ---------------------------------------------------------------- builder
US_STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware", "District of Columbia",
             "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine",
             "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
             "New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
             "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia",
             "Washington", "West Virginia", "Wisconsin", "Wyoming", "Puerto Rico", "Guam", "U.S. Virgin Islands"]


def short_text(s, n):
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(",;:(")
    return cut + "…"


def builder(courses):
    b = []
    b.append(f'<div class="hero">{ico("scale", "big")}<div><h1>Free policy and procedure builder</h1>'
             '<p class="lede">Pick what your business does and how big it is. You get a tailored policies and procedures manual, with the rule behind each policy, that you can edit right on the page, print, or download for Word.</p></div></div>')
    b.append('<p class="note">Everything happens in your browser. Nothing you type is sent anywhere or saved. These are starting points to tailor, not legal advice.</p>')
    b.append('<form id="cb-form" novalidate>')
    b.append('<fieldset><legend><span class="num">1</span>What does your business do? <span class="muted">Pick all that apply</span></legend><div class="pick">')
    for c in courses:
        if c["id"] == "basics":
            continue
        b.append(f'<label><input type="checkbox" name="course" value="{c["id"]}"> {ico(c["icon"])}<span><b>{esc(c["short"])}</b><small>{esc(short_text(c["audience"], 110))}</small></span></label>')
    b.append(f'</div><p class="muted">Cannabis business? Use the <a href="{REEFER_BUILDER}">cannabis and hemp policy builder on The Reefer</a>, which knows every state’s rules. Ready-made documents for your state are in the <a href="{REEFER_DOCS}">free cannabis policy library</a>. Ohio licensee? The <a href="{REEFER_AOV}">anything-of-value policy</a> Ohio requires from January 1, 2027 is free there too. The core program documents below fit every business, so you can build them here too.</p></fieldset>')
    b.append('<fieldset><legend><span class="num">2</span>How big is it?</legend><div class="sizes-pick">')
    for i, (k, name, what) in enumerate(SIZES):
        chk = " checked" if k == "small" else ""
        b.append(f'<label><input type="radio" name="size" value="{k}"{chk}> <span><b>{name}</b><small>{what}</small></span></label>')
    b.append("</div></fieldset>")
    b.append('<fieldset><legend><span class="num">3</span>About your business <span class="muted">Optional; blanks print as lines to fill in</span></legend><div class="fields">')
    fields = [("business", "Business name", "text", "organization"), ("address", "Address", "text", "street-address"),
              ("owner", "Owner or top manager", "text", "name"), ("owner_title", "Their title", "text", "organization-title"),
              ("compliance_lead", "Compliance lead (if different)", "text", "off"), ("phone", "Phone", "tel", "tel"),
              ("email", "Email", "email", "email"), ("license", "License or registration numbers", "text", "off"),
              ("regulator", "Main regulator", "text", "off"), ("effective", "Effective date", "date", "off"),
              ("review_date", "Next review date", "date", "off")]
    for k, label, typ, ac in fields:
        b.append(f'<label for="f-{k}">{label}<input id="f-{k}" data-fill="{k}" type="{typ}" autocomplete="{ac}"></label>')
    opts = "".join(f'<option{" selected" if s == "Ohio" else ""}>{esc(s)}</option>' for s in US_STATES)
    b.append(f'<label for="f-state_name">State or territory<select id="f-state_name" data-fill="state_name"><option value="">Choose one</option>{opts}</select></label>')
    b.append("</div></fieldset>")
    b.append('<fieldset><legend><span class="num">4</span>Which policies? <span class="muted">We tick what the rules require or expect; change anything</span></legend>'
             '<div id="cb-policies" aria-live="polite"><p class="muted">Pick what your business does above.</p></div></fieldset>')
    b.append(f'<p class="cta"><button type="button" id="cb-make" class="btn">{ico("doc")}Build my manual</button></p>')
    b.append('<p id="cb-status" role="status" aria-live="polite"></p></form>')
    b.append(f'<div id="cb-tools" class="cta tools" hidden><button type="button" class="btn ghost" id="cb-word">Download for Word</button>'
             '<button type="button" class="btn ghost" id="cb-html">Download web page</button><button type="button" class="btn ghost" id="cb-print">Print or save as PDF</button>'
             '<p class="muted">Click any text in the manual below to edit it before you download or print.</p></div>')
    b.append('<article id="cb-out" class="manual" tabindex="-1" hidden aria-label="Your policies and procedures manual"></article>')
    b.append(review_box())
    sc = '<script src="/compliance/assets/builder.js" defer></script>\n'
    return page("builder/", "Free policy and procedure builder for regulated businesses",
                "Build a tailored policies and procedures manual for your business, free, from a one-person shop to an enterprise. Edit, print or download for Word.",
                "\n".join(b), scripts=sc)


def builder_data(c):
    src = {s["id"]: {"t": s["title"], "u": s["url"]} for s in c["sources"]}
    used = set()
    for p in c["programs"]:
        used.update(p.get("source_ids", []))
    for t in c["templates"]:
        used.update(t.get("source_ids", []))
    return {
        "id": c["id"], "name": c["name"], "short": c["short"], "icon": c["icon"],
        "regulators": [r["name"] for r in c["regulators"]],
        "programs": c["programs"],
        "templates": c["templates"],
        "sources": {k: v for k, v in src.items() if k in used},
    }


# ---------------------------------------------------------------- write
def render():
    courses = load()
    by_id = {c["id"]: c for c in courses}
    st = load_states()
    for k in st:
        if k not in by_id:
            sys.exit(f"states/{k}.json has no course")
    files = {"index.html": home(courses), "builder/index.html": builder(courses), "reform/index.html": reform(courses)}
    for c in courses:
        files[f"{c['id']}/index.html"] = course_page(c, by_id, st.get(c["id"]))
        if c["id"] in st:
            files[f"{c['id']}/states/index.html"] = states_page(c, st[c["id"]])
        files[f"data/{c['id']}.json"] = json.dumps(builder_data(c), ensure_ascii=False, separators=(",", ":"))
    index = [{"id": c["id"], "short": c["short"], "name": c["name"], "icon": c["icon"]} for c in courses]
    files["data/index.json"] = json.dumps(index, ensure_ascii=False, separators=(",", ":"))
    return files


def main():
    check = "--check" in sys.argv
    files = render()
    stale = []
    for rel, text in files.items():
        p = os.path.join(OUT, rel)
        old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        if old != text:
            stale.append(rel)
            if not check:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "w", encoding="utf-8").write(text)
    if check:
        if stale:
            print("compliance/ is out of date; run python3 tools/build_compliance.py:", ", ".join(stale[:10]))
            sys.exit(1)
        print(f"compliance/ up to date ({len(files)} files)")
    else:
        print(f"wrote {len(stale)} of {len(files)} files in compliance/")


if __name__ == "__main__":
    main()
