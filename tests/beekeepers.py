#!/usr/bin/env python3
"""Checks the honey business guide: python3 tests/beekeepers.py"""
import pathlib, re, subprocess, sys, html
from html.parser import HTMLParser
R = pathlib.Path(__file__).resolve().parent.parent
B = R / "beekeepers"
bad = []
VOID = set("meta link input br img hr".split())
class P(HTMLParser):
    def __init__(s, f):
        super().__init__(); s.f, s.st, s.ids, s.hrefs, s.fors, s.inputs, s.h, s.btn = f, [], [], [], [], [], [], 0
        s.inlab = 0; s.wrapped = set()
    def handle_starttag(s, t, a):
        a = dict(a)
        if "id" in a: s.ids.append(a["id"])
        if t == "a": s.hrefs.append(a.get("href", ""))
        if t == "label": s.inlab += 1; s.fors.append(a.get("for"))
        if t in ("input", "select"):
            s.inputs.append((a.get("id"), s.inlab > 0, a.get("aria-label")))
        if re.fullmatch("h[1-6]", t): s.h.append(int(t[1]))
        if t not in VOID: s.st.append(t)
    def handle_startendtag(s, t, a): pass
    def handle_endtag(s, t):
        if t == "label": s.inlab -= 1
        if not s.st or s.st[-1] != t: bad.append(f"{s.f}: </{t}> closes {s.st[-1:] or 'nothing'} at {s.getpos()}")
        else: s.st.pop()
pages = {}
for f in sorted(B.rglob("index.html")):
    t = f.read_text(); p = P(str(f.relative_to(R))); p.feed(t); pages["/" + str(f.parent.relative_to(R)) + "/"] = (p, t)
    n = p.f
    if p.st: bad.append(f"{n}: left open {p.st}")
    d = {i for i in p.ids if p.ids.count(i) > 1}
    if d: bad.append(f"{n}: repeated ids {d}")
    if p.h.count(1) != 1: bad.append(f"{n}: needs one h1")
    for a, b in zip(p.h, p.h[1:]):
        if b > a + 1: bad.append(f"{n}: heading jumps h{a} to h{b}")
    for i, wrapped, al in p.inputs:
        if not (wrapped or al or i in p.fors): bad.append(f"{n}: unlabeled field {i}")
    for need in ("goatcounter", 'rel="canonical"', 'name="description"', "application/ld+json"):
        if need not in t: bad.append(f"{n}: missing {need}")
    if len(re.search(r'name="description" content="([^"]*)"', t).group(1)) > 175: bad.append(f"{n}: description too long")
    words = html.unescape(re.sub(r"<[^>]+>", " ", t))
    for x in ("consignment", "through me", "I sell", "buy from me", "\u2014", "\u2013"):
        if x in words: bad.append(f"{n}: says {x!r}")
for u, (p, t) in pages.items():
    for h in p.hrefs:
        if h.startswith("http") or h.startswith("mailto"): continue
        path, _, frag = h.partition("#"); path = path or u
        if path in pages:
            if frag and frag not in pages[path][0].ids: bad.append(f"{p.f}: {h} has no such section")
        elif path.startswith("/beekeepers") and not (R / path.lstrip("/").split("?")[0]).is_file(): bad.append(f"{p.f}: {h} is missing")
        elif not path.startswith("/"): bad.append(f"{p.f}: relative link {h}")
syms = set(re.findall(r'<symbol id="([^"]+)"', (B / "assets/icons.svg").read_text())); site = set(re.findall(r'<symbol id="([^"]+)"', (R / "icons.svg").read_text()))
for u, (p, t) in pages.items():
    for a in re.findall(r'/beekeepers/assets/icons\.svg#([\w-]+)', t):
        if a not in syms: bad.append(f"{p.f}: no symbol {a}")
    for a in re.findall(r'"/icons\.svg#([\w-]+)', t):
        if a not in site: bad.append(f"{p.f}: no site symbol {a}")
sm = (R / "sitemap.xml").read_text()
for u in pages:
    if f"https://travisvought.com{u}</loc>" not in sm: bad.append(f"sitemap: {u} missing")
# the page's worked example must match the calculator
js = r'''require(%r);const a=require("assert"),c=o=>honey.chain(Object.assign({jars:240,price:8,jarCost:1.5,host:.5,route:1,books:.2,reserve:.15,miles:80,rate:.76,riding:false,hostHours:4,routeHours:8,bookHours:2,fixed:349/12,yield:45},o));
let r=c({});const e=(x,y)=>a.ok(Math.abs(x-y)<.006,x+" vs "+y);e(r.beeLb,4.65);e(r.total,1920);e(r.hostHr,22.73);e(r.routeHr,22.4);e(r.booksHr,24);e(r.miles,60.8);e(r.bee,1476);a.equal(r.colonies,64);a.equal(honey.pledge(5,45,60),165);e(c({riding:true}).miles,0);''' % str(B / "assets/app.js")
q = subprocess.run(["node", "-e", js], capture_output=True, text=True)
if q.returncode: bad.append("calculator: " + q.stderr.strip()[-300:])
# text contrast, light and dark
def lum(h):
    h = h.lstrip("#"); h = "".join(c * 2 for c in h) if len(h) == 3 else h
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def cr(a, b): a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)
css = (B / "assets/style.css").read_text(); roots = re.findall(r":root\{([^}]*)\}", css)
L = dict(re.findall(r"--([\w-]+):(#\w+)", roots[0])); D = {**L, **dict(re.findall(r"--([\w-]+):(#\w+)", roots[1]))}
for nm, c in (("light", L), ("dark", D)):
    for a, b in (("spruce", "paper"), ("spruce", "sheet"), ("spruce", "honey"), ("slate", "paper"), ("slate", "sheet"), ("brass-ink", "paper"), ("brass-ink", "sheet"), ("paper", "brass-ink"), ("slate", "honey"), ("brass-ink", "honey")):
        if cr(c[a], c[b]) < 4.5: bad.append(f"contrast {nm}: {a} on {b} is {cr(c[a], c[b]):.2f}")
print("\n".join(bad) or f"honey guide: {len(pages)} pages pass"); sys.exit(bool(bad))
