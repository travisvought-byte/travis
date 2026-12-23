#!/usr/bin/env python3
"""Builds the honey business guide in beekeepers/.

Edit the text here, then run from the repo root:
    python3 tools/build_beekeepers.py      (writes the pages)
    python3 tests/beekeepers.py            (checks them)
Ohio resource lists (clubs, classes, gear, grants, veterans, places honey sells)
are in tools/beekeepers/*.html. The workbooks come from
tools/build_beekeepers_workbook.py.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "beekeepers"
FRAG = ROOT / "tools" / "beekeepers"
BASE = "https://travisvought.com/beekeepers/"
CHECKED = "December 23, 2026"
V = "20261223"

# ---- sources, each read on the date in CHECKED unless it says otherwise ----
S = {
 "021": ("Ohio Revised Code 3715.021", "https://codes.ohio.gov/ohio-revised-code/section-3715.021"),
 "023": ("Ohio Revised Code 3715.023", "https://codes.ohio.gov/ohio-revised-code/section-3715.023"),
 "041": ("Ohio Revised Code 3715.041", "https://codes.ohio.gov/ohio-revised-code/section-3715.041"),
 "fee": ("Ohio Administrative Code 901:3-21-01", "https://codes.ohio.gov/ohio-administrative-code/rule-901:3-21-01"),
 "22": ("Ohio Revised Code 3717.22", "https://codes.ohio.gov/ohio-revised-code/section-3717.22"),
 "221": ("Ohio Revised Code 3717.221", "https://codes.ohio.gov/ohio-revised-code/section-3717.221"),
 "38": ("Ohio Revised Code 3715.38", "https://codes.ohio.gov/ohio-revised-code/section-3715.38"),
 "909": ("Ohio Revised Code 909.02", "https://codes.ohio.gov/ohio-revised-code/section-909.02"),
 "61": ("Ohio Revised Code 1327.61", "https://codes.ohio.gov/ohio-revised-code/section-1327.61"),
 "flav": ("Ohio Administrative Code 901:3-20-04", "https://codes.ohio.gov/ohio-administrative-code/rule-901:3-20-04"),
 "oda": ("Ohio Department of Agriculture honey page", "https://agri.ohio.gov/divisions/food-safety/resources/honey"),
 "tax": ("Ohio State University sales tax bulletin", "https://farmoffice.osu.edu/sites/aglaw/files/site-library/LawBulletins/SalesTaxVendorsLicenseMarkets.pdf"),
 "cfr": ("21 CFR 1.225 to 1.243", "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-1/subpart-H"),
 "fdafee": ("FDA", "https://www.fda.gov/food/guidance-regulation-food-and-dietary-supplements/questions-regarding-whether-food-facilities-are-required-pay-registration-fees-and-private"),
 "fdaqa": ("FDA registration questions and answers", "https://fda.gov/media/85043/download"),
 "sani": ("21 CFR 1.904", "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-1/subpart-O"),
 "fdahoney": ("FDA honey labeling guidance", "https://www.fda.gov/media/110846/download"),
 "cdc": ("CDC", "https://www.cdc.gov/botulism/prevention.html"),
 "ams": ("USDA National Honey Report, November 2026", "https://ams-prod.azureedge.us/mnreports/fvmhoney.pdf"),
 "nass": ("USDA Honey report, March 2026", "https://esmis.nal.usda.gov/sites/default/release-files/795818/hony0326.txt"),
 "bc": ("Bee Culture price report, April 2026", "https://beeculture.com/wp-content/uploads/2026/04/2026-April-Honey-Report.pdf"),
 "irs": ("IRS mileage rates", "https://www.irs.gov/tax-professionals/standard-mileage-rates"),
 "1099": ("IRS", "https://www.irs.gov/businesses/small-businesses-self-employed/am-i-required-to-file-a-form-1099-or-other-information-return"),
 "drv": ("U.S. Labor Department wage data for Ohio", "https://www.onetonline.org/link/localwages/53-3033.00?st=OH"),
 "bk": ("U.S. Labor Department wage data for Ohio", "https://www.mynextmove.org/profile/wages/43-3031.00?zip=43771"),
 "flip": ("Food Liability Insurance Program", "https://www.fliprogram.com/food-business-insurance-cost"),
 "hub": ("ATTRA food hub guide", "https://www.ncat.org/wp-content/uploads/2025/12/food_hubs.pdf"),
 "roots": ("Local Roots Market, Wooster", "https://www.localrootswooster.com/producer-application"),
 "mt": ("Montana Department of Agriculture", "https://agr.mt.gov/_docs/marketing-docs/sellingtoretail/selling_to_grocery_stores-Chapter_3_pricing.pdf"),
 "grade": ("USDA honey grade standard", "https://www.ams.usda.gov/sites/default/files/media/Extracted_Honey_Standard%5B1%5D.pdf"),
 "fao": ("Food and Agriculture Organization", "https://www.fao.org/3/w0076E/w0076e04.htm"),
 "pa": ("Pennsylvania's honey guide, January 2024", "https://www.pastatebeekeepers.org/resources/Documents/Selling%20Honey%20in%20PA-%20Guidance%20for%20Industry%20Jan%202024.pdf"),
 "shelby": ("Shelby, North Carolina", "https://www.shelbyinfo.com/beekeepers-get-honey-house-cms-3499"),
 "sare": ("USDA-funded honey marketing project in Hawaii", "https://projects.sare.org/project-reports/fw22-409/"),
 "coop": ("Bee management textbook on cooperatives", "https://beekeep.info/a-treatise-on-modern-honey-bee-management/reducing-risk-through-cooperatives/"),
 "ex1": ("The Honey Exchange, Maine", "https://thehoneyexchange.com/pages/honey-extraction-services"),
 "ex2": ("Gypsy Shoals Farm, Alabama", "https://gypsyshoalsfarm.com/products/honey-extraction-services-self-service-or-full-service"),
 "ex3": ("Bee Spokane, Washington", "https://www.beespokane.com/honey-extraction"),
 "knox": ("Knox County Beekeepers Association", "https://www.knoxbees.org/"),
}
def src(k, words=None):
    n, u = S[k]
    return f'<a href="{html.escape(u)}">{words or n}</a>'

def ico(n):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="/beekeepers/assets/icons.svg#{n}"/></svg>'

def frag(n):
    t = (FRAG / f"{n}.html").read_text()
    return t

def h2(i, icon, text):
    return f'<h2 id="{i}">{ico(icon)}{text}</h2>'

COUNTER = '<script>window.goatcounter={path:function(){return "/travisvought.com"+location.pathname},referrer:function(){try{var u=new URL(document.referrer);return u.origin+u.pathname}catch(e){return ""}}};</script><script data-goatcounter="https://vhg-guide.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'

ROLES = [  # slug, stage, icon, who, pay on an $8 jar
 ("raise", "Raise", "hive", "Beekeeper", "$6.15 a jar"),
 ("jar", "Jar", "jar", "Beekeeper, or a registered honey house", "about $1.50 a jar when hired out"),
 ("gather", "Gather", "crate", "A place beekeepers already go", "50&cent; a jar"),
 ("move", "Move", "truck", "Someone already driving a route", "$1.00 a jar"),
 ("sell", "Sell", "store", "Store, booth or fundraiser", "$3.49 to $4.00 a jar"),
 ("settle", "Settle", "ledger", "Bookkeeper or club treasurer", "20&cent; a jar"),
]

def nav6(cur):
    items = [("", "The whole plan", "loop")] + [(s, t, i) for s, t, i, _, _ in ROLES] + [("start", "Start one", "start"), ("states", "Outside Ohio", "map")]
    li = "".join(f'<li><a href="/beekeepers/{s + "/" if s else ""}"{" aria-current=" + chr(34) + "page" + chr(34) if s == cur else ""}>{ico(i)}{t}</a></li>' for s, t, i in items)
    return f'<nav aria-label="Honey business guide"><ul class="nav6">{li}</ul></nav>'

def page(slug, title, desc, body, crumb=None):
    url = BASE + (slug + "/" if slug else "")
    crumbs = [("Travis Vought", "https://travisvought.com/"), ("Honey business guide", BASE)]
    if slug:
        crumbs.append((crumb, url))
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": url, "description": desc, "inLanguage": "en",
          "dateModified": "2026-12-23",
          "isPartOf": {"@type": "WebSite", "name": "Travis Vought", "url": "https://travisvought.com/"},
          "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": c, "item": u} for n, (c, u) in enumerate(crumbs)]}}
    e = html.escape
    bc = f'<p class="crumb"><a href="/beekeepers/">Honey business guide</a> / {crumb}</p>' if slug else ""
    t = f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | Travis Vought</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Travis Vought">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://travisvought.com/og.png">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#143229">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/beekeepers/assets/style.css?v={V}">
<script type="application/ld+json">{json.dumps(ld)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<div class="wrap">
<header class="top"><a href="/">Travis Vought</a><a href="/#guides">All guides</a></header>
<main id="main">
{bc}
{body}
{nav6(slug)}
</main>
<footer>
  <p>This is an open plan. Copy it, change it and run it where you live. You don't need permission from me.</p>
  <p>Plain-language summary, not legal advice. Laws, prices and pay checked {CHECKED}. Something wrong or missing? <a href="/contact/">Tell me</a> and I'll fix it.</p>
  <p>Travis Vought, Marengo, Ohio. <a href="/">All guides</a> &middot; <a href="/privacy/">Privacy</a></p>
</footer>
</div>
<script src="/beekeepers/assets/app.js?v={V}" defer></script>
{COUNTER}
</body>
</html>
'''
    d = OUT / slug if slug else OUT
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(t)

# ---------- helpers for role pages ----------
def glance(rows):
    return '<dl class="glance">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>"

def steps(items):
    return '<ol class="steps">' + "".join(f"<li>{i}</li>" for i in items) + "</ol>"

def hand(a, b):
    return f'<div class="hand"><div><b>What comes in</b>{a}</div><div><b>What goes out</b>{b}</div></div>'

def wrong(rows):
    r = "".join(f"<tr><th scope=\"row\">{a}</th><td>{b}</td></tr>" for a, b in rows)
    return f'<div class="scroll" tabindex="0" role="region" aria-label="What can go wrong"><table><thead><tr><th scope="col">What goes wrong</th><th scope="col">What stops it</th></tr></thead><tbody>{r}</tbody></table></div>'

def table(cap, heads, rows, foot=None, numcols=()):
    hd = "".join(f'<th scope="col"{" class=num" if i in numcols else ""}>{x}</th>' for i, x in enumerate(heads))
    def tr(r):
        return "<tr>" + "".join((f'<th scope="row">{c}</th>' if i == 0 else f'<td{" class=num" if i in numcols else ""}>{c}</td>') for i, c in enumerate(r)) + "</tr>"
    ft = f"<tfoot>{tr(foot)}</tfoot>" if foot else ""
    lab = html.escape(cap.split(".")[0])
    return f'<div class="scroll" tabindex="0" role="region" aria-label="{lab}"><table><caption>{cap}</caption><thead><tr>{hd}</tr></thead><tbody>{"".join(tr(r) for r in rows)}</tbody>{ft}</table></div>'

def log(cap, heads, n):
    hd = "".join(f'<th scope="col">{x}</th>' for x in heads)
    row = "<tr>" + "<td></td>" * len(heads) + "</tr>"
    return f'<div class="scroll" tabindex="0" role="region" aria-label="{html.escape(cap)}"><table class="log"><caption>{cap}</caption><thead><tr>{hd}</tr></thead><tbody>{row * n}</tbody></table></div>'

def ticks(items):
    return '<ul class="tick">' + "".join(f'<li><label><input type="checkbox"><span>{i}</span></label></li>' for i in items) + "</ul>"

_n = [0]
def fields(names):
    out = []
    for n in names:
        _n[0] += 1
        t = "date" if n.lower().endswith("date") else "text"
        out.append(f'<div class="f1"><label for="f{_n[0]}">{n}</label><input type="{t}" id="f{_n[0]}" autocomplete="off"></div>')
    return '<div class="f">' + "".join(out) + "</div>"

def sig(names):
    return '<div class="sig">' + "".join(f"<div>{n}</div>" for n in names) + "</div>"

def doc(i, title, blurb, inner):
    return f'<details class="doc" id="{i}"><summary>{title}<span>{blurb}</span></summary><div class="paper"><p class="noprint js"><button type="button" class="ask ghost" data-print>Print this page</button></p><h3>{title}</h3>{inner}</div></details>'

def kit(intro, docs):
    return f'<section class="kit" aria-labelledby="kit">{h2("kit", "kit", "Your starter kit")}<p class="col">{intro} Open one, type in it or print it blank. What you type stays on your screen: nothing is saved or sent.</p>{"".join(docs)}</section>'

# ====================================================================== main
def chain_visual():
    li = "".join(f'<li><a href="/beekeepers/{s}/">{ico(i)}<span class="n">Job {n + 1}</span><b>{t}</b><span class="who">{w}</span><span class="pay">{p}</span></a></li>' for n, (s, t, i, w, p) in enumerate(ROLES))
    return f'''<p class="flow"><span>Honey goes this way</span></p>
<ol class="chain" aria-label="The six jobs, in order from hive to sale">{li}</ol>
<p class="flow back"><span>Orders and money come back this way</span></p>'''

SPLIT = [("k1", "Beekeeper, honey in their own labeled jar", 6.15), ("k2", "Drop-off host", .50), ("k3", "Route driver", 1.00), ("k4", "Bookkeeper", .20), ("k5", "Set aside for breakage and returns", .15)]
assert abs(sum(x[2] for x in SPLIT) - 8) < 1e-9

def main_page():
    stack = "".join(f'<span class="{k}" style="width:{v / 8 * 100:.3f}%" title="{n}: ${v:.2f}"></span>' for k, n, v in SPLIT)
    month = {"k1": "$1,476.00 for 240 jars", "k2": "$22.73 an hour for 4 hours, after $29.08 a month for registration and insurance", "k3": "$22.40 an hour for 8 hours, after $60.80 in miles", "k4": "$24.00 an hour for 2 hours", "k5": "$36.00, enough to cover 4 lost jars"}
    split_t = table("Where each $8.00 goes, and what it adds up to in a 240-jar month", ["Who", "Per jar", "In a month"],
        [[f'<span class="key {k}" aria-hidden="true"></span>{n}', f"${v:.2f}", month[k]] for k, n, v in SPLIT], ["Store pays", "$8.00", "$1,920.00"], (1,))
    def ci(i, lab, val, step="1"):
        return f'<label for="{i}"><span>{lab}</span><input type="number" id="{i}" value="{val}" min="0" step="{step}" inputmode="decimal"></label>'
    return f'''<h1>A honey business that runs itself, one job at a time</h1>
<div class="col">
<p class="lede">Stores want local honey but don't have time to call ten beekeepers. Beekeepers have honey but don't want to run a sales route. Between them are six small jobs, and in most places somebody is already set up to do each one.</p>
<p>This guide maps every job from the hive to the sale: who has the best reason to do it, what it pays, what the law asks and what to do on day one. Take one job, or bring six people together and start the whole thing. Ohio is the worked example.</p>
<div class="btns"><a class="ask" href="#fit">Find the job that fits you</a><a class="ask ghost" href="/beekeepers/start/">Start one where you live</a></div>
</div>

{h2("chain", "loop", "The six jobs")}
<p class="col">Each job hands off to the next. Everyone is paid by the jar, so everyone earns more when more jars move. Pay below is for a one-pound jar a store buys at $8.</p>
{chain_visual()}
<p class="cite">Pay for Sell is what the seller adds on top: a store selling an $8 jar at $11.49, or a booth or fundraiser selling it at $12.</p>

{h2("fit", "start", "Which one fits you?")}
<p class="col">The right person for each job is usually already doing most of it. That's what keeps the cost down.</p>
<ul class="cards two pick">
<li><a href="/beekeepers/raise/">{ico("hive")}<b>I keep bees</b><span class="go">Raise it, jar it, hand it off and get back to the hives</span></a></li>
<li><a href="/beekeepers/jar/">{ico("jar")}<b>I own an extractor, or our club does</b><span class="go">Run the honey house</span></a></li>
<li><a href="/beekeepers/gather/">{ico("crate")}<b>I have a shop, barn or room beekeepers already visit</b><span class="go">Be the drop-off</span></a></li>
<li><a href="/beekeepers/move/">{ico("truck")}<b>I already deliver eggs, milk, bread or produce</b><span class="go">Add honey to the route</span></a></li>
<li><a href="/beekeepers/sell/">{ico("store")}<b>I have a counter, a market booth, or a group raising money</b><span class="go">Sell it</span></a></li>
<li><a href="/beekeepers/settle/">{ico("ledger")}<b>I'm good with books</b><span class="go">Count it and pay everyone</span></a></li>
</ul>

{h2("why", "warn", "The problem this solves")}
<ul class="facts">
<li><b>474,000 lb</b>of Ohio honey was still in beekeepers' hands on December 15, 2025. The whole 2025 crop was 765,000 pounds.</li>
<li><b>$2.23 to $2.60</b>a pound is what packers paid beekeepers in Indiana and Michigan in October 2026. The report has no Ohio price.</li>
<li><b>$12.22</b>was the average U.S. store price for a one-pound jar in early 2026.</li>
</ul>
<p class="col">The honey is there and so is the price. What's missing is the work in between, and today each beekeeper does all of it alone, a few jars at a time. <span class="cite">Sources: {src("nass")}; {src("ams")}; {src("bc")}.</span></p>

{h2("money", "money", "Where an $8 jar goes")}
<p class="col">$8 is close to what U.S. stores paid for a one-pound jar in early 2026, which averaged $8.06 by the case. This is one worked month: 240 jars, 20 cases, ten stores taking two cases each on an 80-mile loop.</p>
<div class="stack" aria-hidden="true">{stack}</div>
{split_t}
<p class="col">After about $1.50 for the jar, lid and label, the beekeeper clears <strong>$4.65 a pound</strong>. That's roughly twice the packer price, for the same honey.</p>
<ul class="bars">
<li><span class="label"><span>Sold to a packer in bulk</span><span>$2.23 to $2.60 a pound</span></span><span class="bar mute" aria-hidden="true" style="width:24.8%"></span></li>
<li><span class="label"><span>Through this plan, with a honey house doing the jarring</span><span>$3.15 a pound</span></span><span class="bar" aria-hidden="true" style="width:30%"></span></li>
<li><span class="label"><span>Through this plan, jarred by the beekeeper</span><span>$4.65 a pound</span></span><span class="bar" aria-hidden="true" style="width:44.3%"></span></li>
<li><span class="label"><span>At your own booth for $12</span><span>$10.50 a pound, before the booth fee and your day</span></span><span class="bar mute" aria-hidden="true" style="width:100%"></span></li>
</ul>
<p class="col cite">What a beekeeper keeps after the jar and label. A booth pays most per jar and always will. This plan is for the honey you don't have the days to sell.</p>

<h3>Run your own numbers</h3>
<form class="calc js" id="calc" onsubmit="return false">
<div class="in">
{ci("c-jars", "Jars moved in a month", 240, "12")}
{ci("c-price", "What the store pays per jar ($)", "8.00", "0.05")}
{ci("c-jar", "Jar, lid and label ($)", "1.50", "0.05")}
{ci("c-host", "Drop-off host, per jar ($)", "0.50", "0.05")}
{ci("c-hosth", "Host's hours in a month", 4, "0.5")}
{ci("c-route", "Driver, per jar ($)", "1.00", "0.05")}
{ci("c-routeh", "Driver's hours in a month", 8, "0.5")}
{ci("c-miles", "Miles driven in a month", 80, "5")}
{ci("c-books", "Bookkeeper, per jar ($)", "0.20", "0.05")}
{ci("c-bookh", "Bookkeeper's hours in a month", 2, "0.5")}
{ci("c-reserve", "Breakage and returns, per jar ($)", "0.15", "0.05")}
<label class="check" for="c-riding"><input type="checkbox" id="c-riding"><span>The driver already runs this route, so honey adds no miles</span></label>
</div>
<p style="margin:1rem 0 0"><button type="button" class="ask ghost" id="c-reset">Back to the example</button></p>
<div class="out">
<div class="scroll" tabindex="0" role="region" aria-label="Your numbers"><table><caption>Your month</caption><thead><tr><th scope="col">Who</th><th scope="col" class="num">Total</th><th scope="col">What that means</th></tr></thead><tbody>
<tr><th scope="row">Beekeepers</th><td class="num" id="o-bee"></td><td id="o-bee2"></td></tr>
<tr><th scope="row">Drop-off host</th><td class="num" id="o-host"></td><td id="o-host2"></td></tr>
<tr><th scope="row">Driver</th><td class="num" id="o-route"></td><td id="o-route2"></td></tr>
<tr><th scope="row">Bookkeeper</th><td class="num" id="o-books"></td><td id="o-books2"></td></tr>
<tr><th scope="row">Breakage and returns</th><td class="num" id="o-res"></td><td>Held back, then shared out at year end if it isn't used</td></tr>
</tbody><tfoot><tr><th scope="row">Stores pay</th><td class="num" id="o-total"></td><td></td></tr></tfoot></table></div>
<p class="verdict" id="o-verdict" role="status"></p>
</div>
</form>
<details class="doc"><summary>Where these numbers come from<span>What's sourced and what's my assumption</span></summary><div class="paper">
<p><b>Sourced:</b></p>
<ul class="plain">
<li>Store buys at $8.06 a jar on average, by the case of 24: {src("bc")}.</li>
<li>76 cents a mile for business driving from July 1, 2026: {src("irs")}.</li>
<li>Ohio light truck drivers earn a median $20.48 an hour: {src("drv")}. Ohio bookkeeping clerks earn a median $23.47: {src("bk")}. The per-jar rates here are set to land near those.</li>
<li>State registration is $50 a year for a space under 5,000 square feet: {src("fee")}. Food liability insurance starts at $299 a year at one national program: {src("flip")}. Ask that it covers honey.</li>
<li>Jars with lids run about $1.00 to $1.75 each by the case, and printed labels 12 to 18 cents, on bee supply sellers' own pages in December 2026.</li>
<li>Food hubs often pay farmers 60% to 80% of what the buyer pays: {src("hub")}, 2013. The beekeeper's $6.15 here is 77%.</li>
<li>Ohio hives averaged 45 pounds of honey in 2025: {src("nass")}.</li>
</ul>
<p><b>Assumed:</b> 80 miles, ten stores, and the hours for each job. Nobody publishes those for honey, so time your first two months and put your own numbers in.</p>
</div></details>

{h2("itself", "loop", "What makes it run without a boss")}
<p class="col">"Runs itself" doesn't mean nobody works. It means nobody has to chase anybody. Six rules do that.</p>
{steps([
 "<b>The shelf starts everything.</b> When a store is down to six jars, it texts the driver. The driver's orders tell the host what to pull, and the host's empty shelf tells beekeepers what to bring. Nobody guesses.",
 "<b>The calendar never moves.</b> Collection is the first Saturday. Delivery is the week after. Everyone is paid on the third Friday. No one has to send a reminder.",
 "<b>Everyone is paid by the jar.</b> The driver earns more by adding stores. The host earns more by filling shelves. No one needs managing to want more sales.",
 "<b>Every handoff is counted by two people.</b> One gives, one receives, both sign. If jars go missing, the slips show where.",
 "<b>The books are open.</b> Every person in the chain can see every jar and every dollar, every month.",
 "<b>Every job has a stand-in.</b> Miss two dates and the stand-in takes over. The chain outlasts any one person in it.",
])}
<p class="col">Those rules are written into <a href="/beekeepers/start/#agreement">a one-page agreement</a> you can print and sign.</p>

{h2("law", "law", "The law that decides who does what")}
<p class="col">In Ohio, two questions settle almost everything: whose hives did the honey come from, and is it being sold to the person who'll eat it?</p>
<ul class="law">
<li><span class="tag">No food license</span><b>A beekeeper jarring their own honey</b>You're exempt when at least 75% of the honey is from your own hives. There's no limit on hives or sales, and a licensed store can sell what you jar. <span class="cite">{src("021", "ORC 3715.021")}, {src("023", "3715.023")}</span></li>
<li><span class="tag">No food license</span><b>Anyone selling that beekeeper's jars at a farmers market</b>The exemption follows who made the honey, not who's behind the table. The same goes for a registered farm market, or a city, village or township festival of seven days or less. The table has to stick to the foods the law lists. <span class="cite">{src("22", "ORC 3717.22")}</span></li>
<li class="reg"><span class="tag">State registration</span><b>Holding jars for stores, or jarring other people's honey</b>Either one makes the building a "food processing establishment." The state inspects first, then it's $50 a year for a space under 5,000 square feet, renewed by January 31. <span class="cite">{src("021", "ORC 3715.021")}, {src("041", "3715.041")}, {src("fee", "OAC 901:3-21-01")}</span></li>
</ul>
<p class="col"><strong>So the plan is built around that line.</strong> Beekeepers fill and label their own jars, which keeps them exempt. One building, the drop-off, carries the registration. Sellers at a market table need nothing extra. Only a honey house that packs for other people takes on a second registration.</p>

{h2("begin", "start", "Start small, then let it grow")}
{steps([
 "<b>Find one store and one driver.</b> Two cases a month is enough to test it.",
 "<b>Sign three beekeepers.</b> Two cases is 24 jars, and any of them can cover that.",
 "<b>Skip the drop-off at first.</b> The driver picks up from the beekeeper and delivers the same day. Add a registered drop-off when pickups take longer than deliveries.",
 "<b>Write down the split and sign it</b> before the first jar moves.",
 "<b>Add stores until you reach about 200 jars a month.</b> Below that, the route only pays someone who's already driving it.",
])}
<p class="col">At 240 jars a month you need about 2,880 pounds a year. At Ohio's 2025 average of 45 pounds a hive, that's 64 hives, or 13 beekeepers with five hives each.</p>
<div class="btns"><a class="ask" href="/beekeepers/start/">See the 90-day plan and the agreement</a></div>

{h2("gaps", "warn", "What isn't settled yet")}
<ul class="plain col">
<li><b>The driver who never stores anything.</b> Ohio's definition covers a premises where food is "held or handled for distribution." I found nothing from the state on a driver who picks up and delivers the same day. Ask the Department of Agriculture's food safety office before you start: 614-728-6250.</li>
<li><b>What a honey house should charge in Ohio.</b> I found published prices in Maine, Alabama and Washington, and none in Ohio. If you publish one, <a href="/contact/">send it to me</a>.</li>
<li><b>Honey is seasonal.</b> Ohio honey comes off in a few weeks of summer and fall, and stores sell it all year, so somebody has to store it. Pure honey keeps, which is why this works at all, but plan the shelf space.</li>
<li><b>Honey co-ops have a mixed record.</b> A USDA co-op specialist said few beekeeping co-ops have lasted, and Sioux Honey, started by five beekeepers in 1921, is the big exception. That's why this plan starts as separate businesses with one agreement, not a new company. <span class="cite">{src("coop", "Source")}</span></li>
</ul>

{h2("ohio", "map", "Ohio help for beekeepers")}
<p class="col">Clubs, classes, gear, grants and rules, now filed under the job they help with.</p>
<ul class="jump">
<li id="register"><a href="/beekeepers/raise/#register">Register your bees</a></li>
<li id="clubs"><a href="/beekeepers/raise/#clubs">Find a club</a></li>
<li id="learn"><a href="/beekeepers/raise/#learn">Classes</a></li>
<li id="gear"><a href="/beekeepers/raise/#gear">Gear and bees</a></li>
<li id="grants"><a href="/beekeepers/raise/#money">Grants, loans and loss help</a></li>
<li id="veterans"><a href="/beekeepers/raise/#veterans">Veterans who keep bees</a></li>
<li id="selling"><a href="/beekeepers/sell/#law">Selling rules</a></li>
<li id="where"><a href="/beekeepers/sell/#where">Where honey sells</a></li>
<li id="prices"><a href="/beekeepers/sell/#prices">Honey prices</a></li>
</ul>
<p class="col" style="margin-top:1rem">Somewhere else? <a href="/beekeepers/states/">See what changes in 11 other states</a>.</p>'''

# ====================================================================== roles
def raise_page():
    return f'''<h1>Raise it: the beekeeper</h1>
<p class="lede col">You keep the bees, jar your own honey and hand over full cases once a month. You don't find stores, drive or chase money.</p>
{glance([
 ("Who it fits", "Anyone with hives and more honey than friends and family will buy."),
 ("What it pays", "$6.15 of an $8 jar. After about $1.50 for the jar, lid and label, that's $4.65 a pound, against $2.23 to $2.60 from a packer."),
 ("What it takes to start", "A registered apiary, jars, labels and a $60 to $80 moisture meter. Many clubs lend the extractor."),
 ("What the law asks", "Register your apiary by June 1. No food license if at least 75% of the honey is from your own hives."),
])}
{h2("work", "loop", "How the job works")}
{steps([
 "<b>Promise a number in spring.</b> Tell the host how many jars you can spare. The pledge tool below keeps you honest.",
 "<b>Harvest and check moisture.</b> USDA's top grades allow 18.6% water at most. Under 18% is the safer line, because honey that dry is unlikely to ferment.",
 "<b>Jar it yourself, under your own name.</b> That's what keeps you exempt. If you hate jarring, <a href=\"/beekeepers/jar/\">a registered honey house</a> can do it for a fee.",
 "<b>Put a lot number on every jar.</b> Year and harvest is plenty: 27-A for the first pull of 2027. If something's ever wrong, only that lot comes back.",
 "<b>Drop off on the first Saturday.</b> Count the jars with the host, both sign, and leave with your copy.",
 "<b>Get paid on the third Friday</b> for every jar stores paid for, with a statement showing where they went.",
])}
{hand("A text from the host saying how many jars are needed.", "Full cases of 12: labeled, lot-numbered, under 18.6% moisture, with a signed slip.")}
<p class="cite col">Moisture: {src("grade")}; {src("fao")}. USDA's grade line isn't a storage promise, and FAO says honey under 18% water stores with little to no risk of fermenting.</p>
{h2("wrong", "warn", "What can go wrong")}
{wrong([
 ("Honey ferments in the jar", "Check moisture before you jar. The host checks one jar per lot too."),
 ("You promise more than you make", "Pledge from an average year. Ohio averaged 45 pounds a hive in 2025 and 57 in 2024."),
 ("You buy honey to fill an order", "Stay at 75% or more from your own hives, or you lose the exemption. Tell the host you're short instead."),
 ("Jars turn solid on the shelf", "It's normal and still good. Put a line on the shelf card: set the jar in warm water until it clears."),
])}
{kit("A harvest checklist, a label maker and a way to work out what you can promise.", [
 doc("pledge-tool", "How many jars can I promise?", "Three numbers in, one honest pledge out.", f"""<div id="pledge" class="f">
<div><label for="p-hives">Hives going into the season</label><input type="number" id="p-hives" value="5" min="0" step="1"></div>
<div><label for="p-lb">Pounds per hive in an ordinary year</label><input type="number" id="p-lb" value="45" min="0" step="1"></div>
<div><label for="p-keep">Pounds you keep, give away or sell yourself</label><input type="number" id="p-keep" value="60" min="0" step="5"></div></div>
<p class="verdict" id="p-out" role="status">Hives times pounds per hive, minus what you keep, is what you can promise.</p>
<p class="cite">45 pounds is Ohio's 2025 average from {src("nass")}. Use your own records if you have them.</p>"""),
 doc("labels", "Label maker", "Has everything Ohio asks for. Prints ten 2 by 4 inch labels to a page.", f"""<form id="labelmaker" class="f" onsubmit="return false">
<div><label for="l-name">Business name</label><input type="text" id="l-name" autocomplete="off"></div>
<div><label for="l-addr">Business address</label><input type="text" id="l-addr" autocomplete="off"></div>
<div><label for="l-kind">Flower, if you can back it up (optional)</label><input type="text" id="l-kind" autocomplete="off"></div>
<div><label for="l-size">Net weight</label><select id="l-size"><option value="8">8 oz</option><option value="12">12 oz</option><option value="16" selected>1 lb</option><option value="32">2 lb</option></select></div>
<div><label for="l-lot">Lot number</label><input type="text" id="l-lot" autocomplete="off"></div></form>
<div class="labels" id="l-out" role="group" aria-label="Label preview"></div>
<p class="cite">Ohio asks for your business name and address, the word honey, any added ingredients and the net weight, in both ounces and grams for anything sold away from your place. The lot number and the baby warning are extra, and worth having: {src("cdc", "CDC says")} not to feed honey to a child younger than 1. Rules: {src("023", "ORC 3715.023")}, {src("oda", "Ohio Department of Agriculture")}.</p>"""),
 doc("harvest", "Harvest day checklist", "From pulling frames to a signed drop-off slip.", ticks([
  "Apiary registration is current and the number is posted at the hives",
  "Frames are capped, and a sample reads under 18.6% moisture",
  "Extractor, buckets, strainer and bottling gate are food grade, washed and dry",
  "Hair back, hands washed, no pets, no smoking, doors and windows screened",
  "Honey is strained and settled. Nothing is added to it",
  "At least 75% of this batch is from my own hives",
  "Empty jar weighed first, so the scale reads honey only",
  "First, middle and last jar of the batch weighed at or over the label weight",
  "Label has name, address, \"Honey\", ounces and grams, and lot number",
  "Lids tight, outside of every jar wiped clean",
  "Twelve to a case, with my name and the lot number on the box",
  "Written down: lot, harvest date, hives, moisture, number of jars",
  "Two jars from this lot kept on my own shelf for a year",
 ])),
])}
{frag("register")}
{frag("clubs")}
{frag("learn")}
{frag("gear")}
{frag("money")}
{frag("veterans")}
<p class="cite">Ohio clubs, classes, gear, grants and veteran programs were checked against each source on November 27, 2026.</p>'''

def jar_page():
    eq = table("What a small honey house costs. Prices from sellers' own pages, December 2026, before shipping", ["Item", "Price", "Where I saw it"], [
      ["Extractor, 9 or 18 frames, motorized", "$1,999.99", '<a href="https://www.mannlakeltd.com/18-9-frame-motorized-extractor">Mann Lake</a>'],
      ["Bottling tank, 18 gallon, water jacketed", "$449.95", '<a href="https://www.lappesbeesupply.com/18-gallon-water-jacketed-honey-bottling-tank/">Lappe&#39;s Bee Supply</a>'],
      ["Legal-for-trade scale", "$139.99 and up", '<a href="https://www.webstaurantstore.com/14309/legal-for-trade-scales.html">WebstaurantStore</a>'],
      ["Moisture meter", "$59.36 to $79.95", '<a href="https://thebeesupply.com/products/refractometer">The Bee Supply</a>, <a href="https://foxhoundbeecompany.com/products/hand-held-honey-refractometer">Foxhound Bee</a>'],
      ["State registration, under 5,000 square feet", "$50 a year", src("fee", "OAC 901:3-21-01")],
      ["Food liability insurance", "from $299 a year", src("flip", "FLIP")],
    ], ["About", "$2,998", "first year, before sinks, tables and buckets"], (1,))
    return f'''<h1>Jar it: the honey house</h1>
<p class="lede col">Extracting and jarring is the messy part. You own the equipment and the clean room, so other beekeepers don't have to.</p>
{glance([
 ("Who it fits", "A beekeeper who already owns a motorized extractor. A club. A maple sugarhouse or a licensed kitchen that sits empty in late summer."),
 ("What it pays", "About $1.50 a pound for the full job in this plan: $1.00 to extract and strain, 50 cents to fill and label. Beekeepers bring their own jars."),
 ("What it takes to start", "About $3,000 from scratch, and much less if you already own the extractor."),
 ("What the law asks", "State inspection and registration, because the honey isn't yours. $50 a year for a small space."),
])}
{h2("two", "law", "Two ways to run it")}
<ul class="law">
<li><span class="tag">Lightest</span><b>Lend the equipment</b>The beekeeper takes the extractor home and jars their own honey, and stays exempt. Clubs already do this: the {src("knox")} lends members an extractor free.</li>
<li class="reg"><span class="tag">State registration</span><b>Do it for them</b>Beekeepers drop off frames and pick up jars. You're now packaging food that isn't from your own hives, so your building registers with the Ohio Department of Agriculture and is inspected first. <span class="cite">{src("021", "ORC 3715.021")}, {src("041", "3715.041")}</span></li>
</ul>
<p class="col">In between is a shared room where each beekeeper jars their own honey. Ohio's law doesn't say how it treats one. Pennsylvania's guide does: the club's extracting site registers, the beekeepers using it don't, and the club keeps a log of who extracted when. Call 614-728-6250 and ask Ohio before you open one. <span class="cite">{src("pa")}</span></p>
<p class="col">A club in {src("shelby")} got a grant for a building where members extract and bottle, so this can be a club project instead of one person's loan. In Ohio, the <a href="/beekeepers/raise/#money">Specialty Crop Block Grant</a> takes honey projects from clubs.</p>
{h2("work", "loop", "How the job works")}
{steps([
 "<b>Book by the day.</b> One beekeeper's honey at a time, so lots never mix.",
 "<b>Weigh and test on arrival.</b> Write down supers, weight and moisture with the beekeeper standing there. Turn away anything over 18.6%.",
 "<b>Extract, strain and settle.</b> Warm it only enough to flow. FDA treats heating to pasteurize as food processing, which brings its own registration.",
 "<b>Fill, weigh and label</b> with the beekeeper's name, your registered address on file and one lot number.",
 "<b>Clean down before the next one.</b> Wash, dry, log it.",
 "<b>Send the cases straight to the drop-off</b> with the beekeeper's slip, or hold them for pickup.",
])}
{hand("Capped supers from one beekeeper, with their registration number and jars.", "Labeled cases from that beekeeper only, a lot record, and their wax and wet frames.")}
<h3>Whose name goes on the jar?</h3>
<p class="col">Once you do the jarring, the beekeeper's own exemption no longer covers the jar. Ask the state inspector how your label should name the packer and the beekeeper. Settle it at your first inspection, before you print a roll.</p>
{h2("cost", "money", "What it costs, and what others charge")}
{eq}
{table("What honey houses charge, on their own pages", ["Who", "Extracting", "Filling"], [
  [src("ex1"), "$5 a medium frame, $6 a deep, $80 minimum. Or a third of the honey", "Price of the jar plus 50 cents"],
  [src("ex2"), "$4 a frame, $50 minimum. $2 if you run the machine yourself", "Not listed"],
  [src("ex3"), "$4 a medium frame, $64 minimum", "$2 a jar, filled"],
])}
<p class="col">A full medium frame gives roughly 4 pounds, so those prices work out near $1.00 to $1.25 a pound. I found no published Ohio price.</p>
<p class="col"><strong>Does the money work?</strong> At $1.50 a pound, 2,000 pounds in a season is $3,000. That pays back a from-scratch setup in about a year, before your hours.</p>
{h2("wrong", "warn", "What can go wrong")}
{wrong([
 ("Two people's honey gets mixed", "One beekeeper a day, one lot number, buckets marked before they're filled."),
 ("Short weight", "Use a legal-for-trade scale and weigh the first, middle and last jar. Your county auditor tests commercial scales. Selling with an incorrect scale is against state law."),
 ("Wet honey", "Test at the door with the beekeeper watching. Over 18.6% goes home."),
 ("Everyone wants the same week in August", "Take bookings in May with a $25 deposit. Morning and evening slots."),
])}
<p class="cite">Scales: {src("61", "ORC 1327.61")}. Heating: {src("fdaqa")}.</p>
{kit("A price sheet, a ticket for every batch and a lot log. That's the paperwork an inspector and a beekeeper will both want to see.", [
 doc("prices", "Honey house price sheet", "Finished prices you can post. Change any you like.", table("Prices", ["Service", "Price"], [
   ["Extract and strain", "$1.00 a pound of finished honey"], ["Fill and label, your jars and labels", "50 cents a jar"], ["Fill into your buckets", "No filling charge"],
   ["Minimum for a booking", "$50"], ["Deposit to hold a day", "$25, taken off the bill"], ["Moisture test only", "Free with a booking"], ["Wax cappings", "Yours to take, or leave them and we clean up"]], None, (1,)) +
   "<p>We run one beekeeper's honey at a time. Honey over 18.6% moisture goes home unextracted, and there's no charge. Jars are ready within three days. Pay when you pick up.</p>"),
 doc("ticket", "Batch ticket", "One per beekeeper per day. Both sign it twice.", fields(["Beekeeper", "Phone", "Apiary registration number", "Drop-off date", "Supers or frames in", "Moisture %", "Jar size and count", "Lot number"]) +
   "<p>This honey is from the beekeeper named above. Nothing has been added to it. We'll keep it apart from every other batch, add nothing, and return all of it.</p>" + sig(["Beekeeper, dropping off", "Honey house, receiving"]) +
   fields(["Pounds of finished honey", "Jars filled", "Amount due", "Pickup date"]) + sig(["Honey house, handing back", "Beekeeper, receiving"])),
 doc("lotlog", "Lot and cleaning log", "Keep it on the wall. It answers every question about any jar.", log("Lot and cleaning log", ["Date", "Beekeeper", "Lot", "Moisture %", "Pounds", "Jars", "Scale checked", "Cleaned by"], 14)),
 doc("room", "Room readiness checklist", "Walk through this before you call for the inspection.", ticks([
  "Floors, walls and tables are smooth, sealed and washable", "Hot and cold running water, and a sink just for hands with soap and towels",
  "A separate sink or tub big enough to wash the largest part of the extractor", "Doors and windows close tight or have screens", "Lights over open honey are covered",
  "Everything that touches honey is stainless or food-grade plastic", "Cleaners and bee medications are stored in another room", "The scale is legal for trade and the county has tested it",
  "Water is from a public supply, or the well test is current", "Lot log, batch tickets and price sheet are printed", "Called the Department of Agriculture's food safety office, 614-728-6250, to ask what else they'll look for",
 ])),
])}'''

def gather_page():
    return f'''<h1>Gather it: the drop-off</h1>
<p class="lede col">Beekeepers bring cases to one place on one day. You check them, count them and set them aside for the driver.</p>
{glance([
 ("Who it fits", "A bee supply shop, feed store, farm market or bakery with spare shelves. A business that's already registered and insured has almost no new cost."),
 ("What it pays", "50 cents a jar. In a 240-jar month that's $120 for about four hours, or $22.73 an hour after registration and insurance. It also brings beekeepers through your door."),
 ("What it takes to start", "Shelving, a table, a moisture meter, $50 a year for registration and about $299 a year for insurance."),
 ("What the law asks", "State registration and an inspection, because you're holding food to go to stores. Free federal registration too, unless it's in your home."),
])}
{h2("work", "loop", "How the job works")}
{steps([
 "<b>Text the order out</b> two weeks ahead: how many jars, from whom, taking turns so everyone sells some.",
 "<b>Open the first Saturday, 9 to 11.</b> The same hours every month. If your club meets monthly, make it the same day.",
 "<b>Check every case.</b> Label, lot number, lids, and one jar per lot on the moisture meter.",
 "<b>Count it together and both sign.</b> From here until the driver signs, those jars are yours to look after.",
 "<b>Shelve it by lot, oldest in front.</b>",
 "<b>Hand the driver their order</b> and sign again.",
])}
{hand("Cases of 12 from beekeepers, with a signed slip.", "Picked orders for the driver, with a signed slip. A photo of both slips goes to the bookkeeper that day.")}
<p class="col"><strong>The honey isn't yours.</strong> It belongs to the beekeeper until a store buys it. You never have to put up money for stock, which is why this can start with no loan.</p>
{h2("law", "law", "What the law asks")}
<ul class="plain col">
<li><b>Ohio registration.</b> A place where food is "held or handled for distribution to another location or for sale at wholesale" is a food processing establishment. The state inspects it, then it's $50 a year under 5,000 square feet, renewed by January 31. The law has no exception for a garage or barn. <span class="cite">{src("021", "ORC 3715.021")}, {src("041", "3715.041")}, {src("fee", "OAC 901:3-21-01")}</span></li>
<li><b>Federal registration.</b> A building that holds food to sell to stores registers with FDA. It's free and renews every even-numbered year. A private home doesn't count as a facility, and neither does a shop that sells mostly to shoppers. <span class="cite">{src("cfr")}, {src("fdafee")}</span></li>
<li><b>If you only sell from your own counter,</b> you're a store, not a drop-off. <a href="/beekeepers/sell/">See the selling job</a>.</li>
</ul>
{h2("wrong", "warn", "What can go wrong")}
{wrong([
 ("A case comes up short", "Two people count at every handoff. The gap is between two signatures, so you know where to look."),
 ("A label is missing something", "It goes home with the beekeeper. Never fix or relabel someone else's jar, because that's packaging."),
 ("One beekeeper fills every order", "Take turns down the list. The stock card shows who's next."),
 ("A lot has to come back", "The lot number says which jars and which stores. Call the driver the same day."),
 ("Jars freeze, bake or get mice", "Keep them indoors, dry, off the floor and out of the sun."),
])}
{kit("Everything for a two-hour collection day.", [
 doc("runsheet", "Collection day run sheet", "Tape it to the table.", ticks([
  "<b>Two weeks before:</b> order texted to beekeepers, in turn", "<b>8:30:</b> table, moisture meter, slips, two pens, tape and a marker out", "<b>9:00:</b> doors open",
  "Slip matches the cases on the table", "Every label has name, address, \"Honey\", ounces and grams, and lot", "One jar per lot tested: under 18.6%", "Lids tight, jars clean, no cracks",
  "Both sign. Beekeeper keeps one copy", "Case marked with beekeeper and lot, oldest lots moved to the front", "<b>11:00:</b> doors close. Count the shelf and match it to the stock card",
  "<b>11:15:</b> photos of every slip sent to the bookkeeper", "<b>Before the driver comes:</b> orders picked and stacked by stop"])),
 doc("slip", "Drop-off slip", "One per beekeeper. This is the first count.", fields(["Beekeeper", "Drop-off date", "Lot number", "Cases of 12", "Loose jars", "Total jars", "Moisture %", "Apiary registration number"]) +
  "<p>The honey is from the beekeeper's own hives, at least 75%, with nothing added. It stays the beekeeper's until a store buys it. The host looks after it from this signature until the driver signs.</p>" + sig(["Beekeeper, dropping off", "Host, receiving"])),
 doc("stock", "Stock card", "One line for every case in or out.", log("Stock card", ["Date", "Beekeeper", "Lot", "Jars in", "Jars out", "Going to", "Jars left", "Initials"], 16)),
 doc("text", "The three texts you'll send", "Copy these. They're the whole communication plan.", """<p><b>Two weeks before collection:</b> "Honey order for [month]: we need [number] jars from you, one-pound, by Saturday the [date], 9 to 11. Reply yes, or how many you can do."</p>
<p><b>The day before:</b> "Drop-off is tomorrow, 9 to 11. Bring the slip and check your labels have a lot number."</p>
<p><b>If someone can't:</b> "No problem, you keep your place in line. I'll ask the next person." Then ask the next person.</p>"""),
])}'''

def move_page():
    return f'''<h1>Move it: the route</h1>
<p class="lede col">You take cases to stores once a month, fill the shelf, and take the next order while you're standing there. You're the one the stores know.</p>
{glance([
 ("Who it fits", "Someone who already stops at stores: an egg, milk, bread, produce or coffee route. A farm that delivers. A retiree or veteran who wants steady part-time driving."),
 ("What it pays", "$1.00 a jar. Ten stores taking two cases each is $240 a month for about eight hours, or $22.40 an hour after miles. If you already drive the route, it's nearly all yours."),
 ("What it takes to start", "A clean vehicle and a phone. Tell your auto insurer you're delivering for pay."),
 ("What the law asks", "Very little. Vehicles aren't food facilities under federal rules, and sealed jars are outside the food transport rule."),
])}
{h2("work", "loop", "How the job works")}
{steps([
 "<b>Pick up the order</b> from the drop-off, count it with the host and both sign.",
 "<b>Drive the loop</b> the week after collection. Same day, same order, every month.",
 "<b>At each store: count, fill, face the labels out.</b> Take back anything cracked or leaking.",
 "<b>Get the slip signed and get paid.</b> The store pays the chain's account on delivery, by card, check or transfer. You never carry cash for anyone.",
 "<b>Take next month's order</b> before you leave. Two cases, or what the shelf says.",
 "<b>Send the slips to the bookkeeper</b> that night.",
])}
{hand("Picked cases from the drop-off, with a signed slip.", "Jars on shelves, a signed delivery slip and payment from each store, and next month's order.")}
<h3>Why the driver owns the store relationship</h3>
<p class="col">You're the only person who sees every shelf. You know who's running low, who moved the jars behind the chips, and who just opened down the road. Paying you by the jar means the person who can grow sales is the one who earns from it.</p>
{h2("ten", "map", "Getting your first ten stores")}
{steps([
 "<b>Start where you already stop.</b> They know you, so it's one question: \"Want local honey on the next run?\"",
 "<b>Then try the easy yeses:</b> farm markets, independent grocers, butchers, bakeries, coffee shops, garden centers, gift shops. Leave big chains for later. They ask for barcodes, higher insurance and warehouse delivery.",
 "<b>Bring a jar and the one-page store sheet</b> from the kit below. Ask for one shelf and two cases.",
 "<b>Offer to swap, not to refund.</b> Anything that hasn't sold in 90 days, you'll trade for fresh jars.",
 "<b>Keep stops within one loop.</b> A store 30 miles out needs to take five cases to be worth the trip.",
])}
<p class="cite col">Five cases at $1.00 a jar is $60. A 60-mile round trip at the IRS rate of 76 cents is $45.60. {src("irs", "IRS rate")}.</p>
{h2("law", "law", "What the law asks")}
<ul class="plain col">
<li><b>Federal:</b> a vehicle that holds food only while carrying it isn't a facility, and food "completely enclosed by a container" that needs no refrigeration is outside the sanitary transport rule. <span class="cite">{src("cfr")}, {src("sani")}</span></li>
<li><b>Ohio:</b> registration is tied to a premises. If you store jars overnight at your place for stores, that's holding food for distribution, and <a href="/beekeepers/gather/#law">the drop-off rules</a> apply. I found no state answer on same-day pickup and delivery with no storage, so ask: 614-728-6250.</li>
<li><b>Your auto policy:</b> many personal policies leave out deliveries for pay. One call settles it.</li>
</ul>
{h2("wrong", "warn", "What can go wrong")}
{wrong([
 ("A store doesn't pay", "Payment on delivery, for everyone. No payment, no jars."),
 ("Jars break on the road", "Dividers in every case, and nothing stacked more than three high. The breakage money covers accidents."),
 ("The route takes all day for $100", "Drop the farthest stop or raise its minimum. Check dollars per mile every three months."),
 ("You get sick in December", "Your stand-in rides along twice a year, so they know the stops before you need them."),
])}
{kit("What to carry, what to say and what to leave behind.", [
 doc("storesheet", "Store sheet: local honey, one delivery", "Hand this to the store manager with a jar.", """<p class="lede">Local honey on your shelf, without calling a single beekeeper.</p>
<ul class="plain"><li><b>What you get:</b> one-pound jars from beekeepers in this area, each with the beekeeper's name and address on the label.</li>
<li><b>What it costs:</b> $8.00 a jar, by the case of 12. Sell it at $11.49 and you make $3.49 a jar, about 30%.</li>
<li><b>How it works:</b> one delivery a month. We fill the shelf, turn the labels out and take away anything damaged. Pay on delivery.</li>
<li><b>If it doesn't sell:</b> we swap any jar older than 90 days for a fresh one.</li>
<li><b>Is it legal to sell?</b> Yes. Ohio law says honey from an exempt beekeeper, labeled this way, is acceptable for a licensed store to sell. Ohio Revised Code 3715.023(B).</li>
<li><b>Sales tax:</b> none on honey sold to take home.</li></ul>""" + fields(["Your driver", "Driver's phone", "First delivery date"])),
 doc("delivery", "Delivery slip", "One per stop. This is the second count, and the bill.", fields(["Store", "Delivery date", "Lot numbers", "Jars delivered", "Price per jar", "Damaged jars taken back", "Amount paid", "Paid by check, card or transfer", "Next order, cases"]) + sig(["Driver", "Store"])),
 doc("route", "Route sheet", "Your loop on one page.", log("Route sheet", ["Stop", "Store and contact", "Jars on shelf", "Jars left today", "Paid", "Next order", "Note"], 12)),
 doc("reorder", "Reorder card for the shelf", "Leave one behind the last six jars at every store.", """<p class="lede" style="text-align:center"><b>Six jars left?</b></p><p style="text-align:center">Text your honey driver. Fresh jars come on the next run.</p>""" + fields(["Driver", "Text this number", "Delivery week"])),
])}'''

def sell_page():
    bars = f'''<ul class="bars">
<li><span class="label"><span>Bulk, sold to packers</span><span>$2.23 to $2.60 a pound</span></span><span class="bar mute" aria-hidden="true" style="width:21.3%"></span><span class="src">Indiana and Michigan, October 2026: {src("ams")}</span></li>
<li><span class="label"><span>Ohio average, every way it's sold</span><span>$6.45 a pound</span></span><span class="bar mute" aria-hidden="true" style="width:52.8%"></span><span class="src">2025 crop: {src("nass")}</span></li>
<li><span class="label"><span>Store buys a 1 lb jar</span><span>$8.06</span></span><span class="bar" aria-hidden="true" style="width:66%"></span><span class="src">U.S. average, early 2026: {src("bc")}</span></li>
<li><span class="label"><span>Ohio beekeepers selling a 1 lb jar direct</span><span>$11.99</span></span><span class="bar" aria-hidden="true" style="width:98.1%"></span><span class="src">Middle price of 33 listings on 20 Ohio sellers' own pages, November 29, 2026. Half fell between $9.87 and $15.00</span></li>
<li><span class="label"><span>Store shelf, 1 lb jar</span><span>$12.22</span></span><span class="bar" aria-hidden="true" style="width:100%"></span><span class="src">U.S. average, early 2026: {src("bc")}</span></li>
</ul>'''
    return f'''<h1>Sell it: the store, the booth or the fundraiser</h1>
<p class="lede col">Honey sells best where people are already buying something else. You have the counter, the table or the crowd. The honey comes to you.</p>
{glance([
 ("Who it fits", "Any shop with a shelf, any market vendor with room on the table, and any school, club, church or veterans' post that raises money."),
 ("What it pays", "Store: $3.49 a jar at $11.49. Booth or fundraiser: $4.00 a jar at $12."),
 ("What it takes to start", "Two cases: $192."),
 ("What the law asks", "At a farmers market table, nothing extra. A licensed store can sell it as is. Other places depend on the kind of event."),
])}
{h2("three", "store", "Three ways to sell")}
<ul class="cards two">
<li><b>On a store shelf</b><span class="what">Two cases a month at $8.00 a jar. Priced at $11.49, that's $83.76 a month from about two feet of shelf. Grocery margins often run 25% to 35%, and this is 30%. <span class="cite">({src("mt")})</span></span></li>
<li><b>At a market booth</b><span class="what">24 jars at $12 is $96 after you pay for the honey. If you already have the table for eggs or bread, that's all extra. If you rent a booth just for honey, take off about $25 a day and you'll want 36 jars to make $23.80 an hour over five hours.</span></li>
<li><b>As a fundraiser</b><span class="what">Take orders at $12, collect the money, then buy exactly that many jars. 200 jars raises $800, a third of every sale, with nothing left over. Honey is easy to carry and doesn't melt.</span></li>
</ul>
<p class="cite">Booth fees published for 2026: <a href="https://www.mainstreetdelaware.com/farmers-market-vendor-information/farmers-market-regulations/">Delaware</a> $20 a week plus $20 to register, <a href="https://form.jotform.com/260046592047153">Haymaker in Kent</a> $40 a week, <a href="https://form.jotform.com/260404300952143">Geauga Fresh</a> $25 a week plus $25 a year, <a href="https://www.eventeny.com/events/vendor/?id=40593">Westerville</a> $25 a booth plus $30 to apply.</p>
{hand("Full cases from the driver, a reorder card and a delivery slip.", "Payment on delivery, and a text when you're down to six jars.")}
{h2("law", "law", "What Ohio law asks")}
{table("Where you can sell an exempt beekeeper's jars in Ohio", ["Where", "Food license?", "The rule"], [
 ["Farmers market", "Not needed", "Honey made by an exempt beekeeper is on the list, whoever is selling it. Stick to foods on that list."],
 ["Registered farm market", "Not needed", f"Same list. Registering with the state is voluntary. {src('221', 'ORC 3717.221')}"],
 ["Festival run by a city, village, township or county", "Not needed", "Up to seven days in a row. Same list."],
 ["A 501(c)(3) raising money", "Not needed", "Indoors, for up to seven days in a row or 52 separate days in a license year. It also covers a group raising money for the 501(c)(3)."],
 ["Licensed grocery, shop or restaurant", "Uses the one it has", f"State law calls these jars acceptable to sell or cook with. {src('023', 'ORC 3715.023(B)')}"],
 ["Shop with no food license", "Usually not needed", "Shelf-stable packaged food in displays under 200 cubic feet. The law says \"commercially prepackaged,\" so ask your health department if it counts a home beekeeper's jars."],
 ["The beekeeper's own place", "Not needed", "Selling only honey, straight to the buyer, where it's jarred."],
 ["Private events and anything else", "Ask first", "Call the county or city health department."],
])}
<p class="cite">All from {src("22")} unless another section is named.</p>
<h3>Good to know</h3>
<ul class="plain col">
<li><b>Sales tax.</b> Ohio doesn't tax food taken home, and a seller with nothing taxable doesn't need a vendor's license. Candles, soap and lip balm are taxable, and then you do. <span class="cite">{src("tax")}</span></li>
<li><b>Only honey is honey.</b> Nothing with added sweetener can be sold as honey, and a blend has to say so at least as boldly. <span class="cite">{src("38", "ORC 3715.38")}, {src("fdahoney")}</span></li>
<li><b>Flavored honey</b> is a cottage food in Ohio. Keep it in state, with "This product is home produced" on the label. <span class="cite">{src("flav", "OAC 901:3-20-04")}, {src("oda")}</span></li>
<li><b>Babies.</b> Tell buyers not to give honey to a child younger than 1. <span class="cite">{src("cdc")}</span></li>
<li><b>Ohio Proud.</b> A beekeeper can add <a href="https://ohioproud.org/?p=70">the state's Ohio-made logo</a> for $50 a year.</li>
</ul>
{h2("prices", "money", "What honey sells for")}
{bars}
<p class="col">Compare that with a co-op store: {src("roots")} keeps 30% on shelf-stable goods, pays producers twice a month and charges $50 a year to join.</p>
{h2("wrong", "warn", "What can go wrong")}
{wrong([
 ("Jars sit", "Move them to the register or beside bread and tea. After 90 days the driver swaps them."),
 ("Shoppers think solid honey is spoiled", "The shelf card says what to do: set the jar in warm water until it clears."),
 ("Fundraiser orders don't match the money", "Collect when they order. Buy only what's paid for."),
 ("You run out on a Saturday", "Reorder at six jars, not zero."),
])}
{kit("A card for the shelf, a plan for the booth and a fundraiser you can run in four weeks.", [
 doc("shelfcard", "Shelf card", "Print, fold and stand it by the jars.", """<p class="lede" style="text-align:center"><b>Honey from beekeepers near here</b></p>
<p style="text-align:center">The beekeeper's name is on every jar.<br>Turned solid? That's real honey. Set the jar in warm water until it clears.<br>Not for babies under 1 year old.</p>"""),
 doc("booth", "Booth day checklist", "For a market table, new or already yours.", ticks([
  "Market application approved and booth fee paid", "36 jars, and one open jar with clean single-use sticks if the market allows samples", "Price sign readable from ten feet: one jar $12, two for $23",
  "Card reader charged, and $60 in ones and fives", "Shelf card and the beekeeper's story, in one sentence you can say out loud", "Table stays with honey and other foods on the state's list", "Jars counted at the start: ____  and at the end: ____",
  "Sales written down before you leave", "Reorder sent to the driver if you're under a case"])),
 doc("fund", "Four-week fundraiser plan", "No stock bought until the money's in.", table("Four-week fundraiser plan", ["Week", "Do this"], [
   ["1", "Set a goal. 200 jars at $4 is $800. Tell the driver the date and your best guess at jars."], ["2", "Hand out order forms. Collect the $12 when people order. Aim for ten sellers with twenty jars each."],
   ["3", "Close orders on Friday. Count forms, match the money, order exactly that many jars and round up to a full case."], ["4", "Pick up or take delivery, pay $8 a jar, hand out honey, and thank everyone with the total raised."]]) +
   "<p>In Ohio, a 501(c)(3) can do this without a food license if sales are indoors and run no more than seven days in a row or 52 separate days in a license year.</p>"),
 doc("orderform", "Fundraiser order form", "One per seller.", fields(["Group", "Seller", "Orders due by date", "Pick up date"]) + log("Orders at $12 a jar", ["Name", "Phone", "Jars", "Total", "Paid"], 15)),
])}
{frag("where")}
<p class="cite">Places to sell were checked on November 27, 2026.</p>'''

def settle_page():
    return f'''<h1>Settle it: the books</h1>
<p class="lede col">You match the slips, pay everyone on the third Friday and show the whole chain where every jar went. When people trust the numbers, nobody needs a manager.</p>
{glance([
 ("Who it fits", "A bookkeeper with room for one small client, a club treasurer, or anyone careful with a spreadsheet. Best if you don't hold any other job in the chain."),
 ("What it pays", "20 cents a jar. In a 240-jar month that's $48 for about two hours. It grows with sales and the work barely does."),
 ("What it takes to start", "The free workbook below and a bank account used for nothing else."),
 ("What the law asks", "No license. In 2026, a 1099 goes to anyone paid $2,000 or more in a year for services."),
])}
{h2("work", "loop", "How the job works")}
{steps([
 "<b>Collect the slips.</b> The host and driver send photos the same day.",
 "<b>Type them in.</b> One line per lot dropped off, one line per delivery.",
 "<b>Do the three matches.</b> They take ten minutes and catch nearly everything.",
 "<b>Pay on the third Friday,</b> from the split everyone signed.",
 "<b>Send one page to everyone:</b> jars in, jars sold, jars left, dollars in, dollars out.",
])}
{hand("Signed drop-off slips, signed delivery slips and store payments in the bank.", "Payments to every person in the chain, a statement for each beekeeper, and one summary everyone can see.")}
{h2("match", "ledger", "The three matches")}
<ul class="cards">
<li><b>1. Jars</b><span class="what">Jars dropped off = jars delivered + jars on the host's shelf + jars written off.</span></li>
<li><b>2. Money in</b><span class="what">Jars delivered &times; price = deposits in the bank.</span></li>
<li><b>3. Money out</b><span class="what">Deposits = beekeepers + host + driver + bookkeeper + breakage money.</span></li>
</ul>
<p class="col">If one doesn't match, stop and find it before anyone's paid. The signatures tell you which two people to call.</p>
{h2("safe", "law", "Keeping other people's money safe")}
<ul class="plain col">
<li><b>One separate account.</b> Honey money never mixes with a club's or a shop's own money.</li>
<li><b>Two people can see it.</b> You pay from it. A second person, a beekeeper, gets the bank statement straight from the bank.</li>
<li><b>You don't approve your own pay.</b> The second person does.</li>
<li><b>No advances.</b> Nobody's paid for a jar until a store has paid for it.</li>
<li><b>Changes to where money goes</b> are confirmed by calling the person at a number you already have, never from a text or email.</li>
</ul>
<h3>Taxes, in short</h3>
<p class="col">The host, driver and bookkeeper are paid for services, so they get a 1099-NEC when they reach $2,000 in 2026. Each beekeeper reports their own honey sales, and your year-end statement gives them the number. <span class="cite">{src("1099")}</span></p>
{h2("wrong", "warn", "What can go wrong")}
{wrong([
 ("Payday slips", "The date is in the agreement. Pay what's been matched, and carry the rest to next month in writing."),
 ("The breakage money keeps growing", "At year end, whatever's left goes back to beekeepers by jars sold."),
 ("Someone thinks the split is unfair", "Show them the workbook. The split changes once a year, by vote, with 30 days' notice."),
 ("You move away", "The workbook and the account's second person mean the stand-in can run the next payday."),
])}
<section class="kit" aria-labelledby="kit">{h2("kit", "kit", "Your starter kit")}
<p class="col">The workbook does the arithmetic. Download the blank one to use, and the example to see a finished month.</p>
<div class="btns"><a class="ask" href="/beekeepers/assets/honey-workbook.xlsx" download>Blank workbook (Excel)</a><a class="ask ghost" href="/beekeepers/assets/honey-workbook-example.xlsx" download>Example month (Excel)</a></div>
<p class="col cite">Both open in Excel, Google Sheets, Numbers and LibreOffice. You fill in the yellow cells: people, drop-offs, deliveries and payments. It works out what each beekeeper and each job is owed, the stock left, and the three matches. The people and stores in the example are made up.</p>
{doc("close", "Payday checklist", "Third Friday, start to finish.", ticks([
  "Every drop-off slip is typed in", "Every delivery slip is typed in", "Match 1: jars in = jars delivered + jars on the shelf + write-offs", "Match 2: jars delivered x price = bank deposits", "Match 3: deposits = all shares added up",
  "Second person has looked at the bank statement and the summary", "Beekeepers paid", "Host and driver paid", "Second person approves the bookkeeper's pay", "Breakage money moved to its own line", "Statements sent to each beekeeper", "One-page summary sent to everyone",
 ]))}
{doc("statement", "Beekeeper statement", "What each beekeeper gets on payday.", fields(["Beekeeper", "Month", "Jars on hand at the start", "Jars dropped off", "Jars sold", "Jars returned or broken", "Jars on hand at the end", "Your share per jar", "Paid to you this month", "Paid to you this year"]) + log("Where your honey went", ["Store", "Lot", "Jars", "Date delivered"], 8))}
{doc("summary", "One-page summary for everyone", "Post it where all of you can see it.", fields(["Month", "Jars in", "Jars sold", "Jars on the shelf", "Stores served", "Dollars in", "To beekeepers", "To the host", "To the driver", "To the bookkeeper", "Breakage money held"]))}
</section>'''

def start_page():
    return f'''<h1>Start one where you live</h1>
<p class="lede col">Somebody has to call the first meeting. After that, the calendar and the agreement do most of the work.</p>
<div class="col"><p><b>Who should call it?</b> Whoever already knows the most people in the chain. That's often a bee club officer, a bee supply shop owner or a farm market manager. You don't have to take a job yourself, and calling the meeting doesn't make you the boss.</p></div>
{h2("plan", "start", "The first 90 days")}
{table("The first 90 days", ["When", "Do this", "You're done when"], [
 ["Week 1", "Ask three beekeepers how many jars they can't sell. Ask three stores if they'd take two cases a month at $8.00 a jar.", "Two stores say yes"],
 ["Week 2", "Call the state's food safety office, 614-728-6250. Describe the plan: labeled jars from exempt beekeepers, one drop-off, one driver, stores.", "You have a name, a date and their answer in writing"],
 ["Week 3", "Hold the first meeting. Fill all six jobs, even if one person takes two.", "Every job has a name next to it"],
 ["Week 4", "Read the agreement out loud, change what you need to and sign it. Open the bank account.", "Everyone has a signed copy"],
 ["Weeks 5 to 8", "First round, straight from beekeeper to store the same day: 48 jars, two stores. Host applies for registration.", "First payday happens on time"],
 ["Weeks 9 to 12", "Second and third rounds through the drop-off, once it's registered. Add two stores each time.", "Six stores, and all three matches balance"],
 ["Day 90", "Look at the hours and the pay for each job. Fix the split if one job isn't worth doing.", "All six people say they'd do another year"],
])}
<p class="col">Start in late summer if you can, right after honey comes off. The Hawaii project that tested shared honey marketing with 25 farmers learned to start with a core group of three to six people who agree on rules first. <span class="cite">{src("sare")}</span></p>
{h2("ways", "money", "Two ways to handle the honey money")}
<ul class="law">
<li><span class="tag">Start here</span><b>Pay when the store pays</b>Honey stays the beekeeper's until a store buys it. Nobody needs cash up front. Beekeepers wait two to three weeks for their money.</li>
<li><span class="tag">Later, if you want</span><b>Pay at the drop-off</b>Beekeepers leave with a check. Somebody has to carry the stock: 240 jars at $6.15 is $1,476 every month, plus the risk that it doesn't sell. Whoever carries it should earn more per jar.</li>
</ul>
<p class="col">Most of the way this runs itself comes from the first one: no loan, no stock to buy, and nobody owed money for honey that's still on a shelf.</p>
{h2("grow", "loop", "How it grows")}
<ul class="plain col">
<li><b>More stores on the same loop.</b> That raises the driver's pay and costs almost nothing.</li>
<li><b>A second route,</b> with its own driver, once the first loop fills a day.</li>
<li><b>A second drop-off in the next county.</b> Copy the agreement. Don't stretch one host across 60 miles.</li>
<li><b>A formal co-op</b> when the shared account gets big enough to need one. Beekeepers own it, vote on the split and hire the other jobs.</li>
</ul>
{kit("The agreement, the first meeting and the sheet that puts a name on every job.", [
 doc("agreement", "The honey chain agreement", "One page, plain words, everyone signs the same copy.", fields(["Name of this group", "Area it covers", "Start date"]) + """<ol class="terms">
<li><b>We're separate.</b> Each of us runs our own business. We each handle our own taxes, licenses, registration and insurance.</li>
<li><b>Whose honey it is.</b> Honey belongs to the beekeeper until a store or seller buys it.</li>
<li><b>What beekeepers promise.</b> The apiary is registered. At least 75% of the honey is from their own hives and nothing is added. Every jar is under 18.6% moisture, full weight and labeled with name, address, ounces, grams and a lot number.</li>
<li><b>The calendar.</b> Drop-off is the first Saturday, 9 to 11. Delivery is the week after. Payday is the third Friday.</li>
<li><b>The price and the split.</b> Stores pay $8.00 for a one-pound jar. The beekeeper gets $6.15, the host 50 cents, the driver $1.00, the bookkeeper 20 cents, and 15 cents is set aside for breakage and returns.</li>
<li><b>Stores pay on delivery.</b> Nobody is paid for a jar until it's been paid for.</li>
<li><b>Every handoff is counted.</b> The person giving and the person receiving count together and both sign. Whoever signed last is responsible for the jars.</li>
<li><b>Breakage.</b> Honest accidents come out of the breakage money and the beekeeper is paid their full share. Carelessness is paid by whoever was careless. What's left at year end goes back to beekeepers by jars sold.</li>
<li><b>Taking turns.</b> Orders go down the list of beekeepers in turn. Miss a turn and you keep your place.</li>
<li><b>Recalls.</b> If a jar may be unsafe, whoever learns of it calls everyone the same day. The driver pulls that lot within two days.</li>
<li><b>Open books.</b> The money sits in one account used only for this. A second person sees every bank statement. Everyone gets the monthly summary.</li>
<li><b>Stand-ins.</b> Every job has a named stand-in. Miss two dates in a row and the stand-in takes over until we all decide otherwise.</li>
<li><b>Changes.</b> We meet four times a year for 30 minutes. One person, one vote. The price or the split can change once a year, with 30 days' notice.</li>
<li><b>Leaving.</b> Give 30 days' notice. You're paid for everything sold, and unsold jars come back to you within 14 days.</li>
<li><b>Disagreements.</b> We look at the slips first. If that doesn't settle it, we pick one person from outside the group and go with what they say.</li>
</ol>""" + sig(["Beekeeper and date", "Beekeeper and date", "Beekeeper and date", "Drop-off host and date", "Driver and date", "Bookkeeper and date"]) + "<p class=\"cite\">This is a plain-language agreement between separate businesses. If a lot of money starts moving through it, have a lawyer read it.</p>"),
 doc("jobs", "Who's doing what", "One name and one stand-in for every job.", table("Who's doing what", ["Job", "Who", "Phone", "Stand-in"], [[t, "", "", ""] for _, t, *_ in ROLES] + [["Second person on the bank account", "", "", ""]]).replace("<table>", '<table class="log">')),
 doc("meeting", "First meeting: a one-hour agenda", "Ends with six names on a page.", table("First meeting: a one-hour agenda", ["Minutes", "What happens"], [
   ["0 to 10", "Go around the room: what do you already do that touches honey, stores, driving or books?"], ["10 to 20", "Draw the six jobs on a board. Put names on the ones people are already doing."],
   ["20 to 30", "Fill the gaps. If nobody fits a job, write down who to ask and who's asking them."], ["30 to 45", "Walk through one $8 jar: who gets what, and when. Change it if it isn't fair."],
   ["45 to 55", "Set the first Saturday, the first two stores and the first three beekeepers."], ["55 to 60", "Pick stand-ins. Set the date to sign the agreement."]])),
 doc("call", "What to ask the state", "Read it into the phone. Write down the answers.", """<p>"I'm helping a few beekeepers get honey into local stores. Each one jars their own honey, at least 75% from their own hives, with their own label. I have four questions."</p>""" + ticks([
   "If a driver picks up from the beekeeper and delivers to stores the same day, with no storage, does anyone need to register?", "If we use one drop-off to hold jars for a week, what does that building need to pass inspection?",
   "Can that building be a room in a shop, a barn or a home?", "If a club lets members jar their own honey in a shared room, does the room register, the members, or both?"]) + fields(["Who I spoke to", "Call date", "What they said", "Email for a written answer"]) + "<p>Ohio Department of Agriculture, Division of Food Safety: 614-728-6250 or foodsafety@agri.ohio.gov.</p>"),
])}'''

STATES = [
 ("Pennsylvania", "Honey made and sold on the same farm pays no fee. The state's honey guide says no registration either; its web page says register anyway.", "Allowed. Register, no fee, inspected about every 24 months.", "Register and pay $35 a year. A separate storage site registers too. A club honey house registers once and its members don't.", [("Guide", S["pa"][1])]),
 ("Michigan", "Producers under $50,000 a year in sales.", "Allowed, grocery stores included. The label must say the facility wasn't inspected by the state.", "The page doesn't say. Ask.", [("State page", "https://www.michigan.gov/mdard/food-dairy/maple-syrup-and-honey")]),
 ("Kentucky", "Under 500 gallons a year of honey you produced in Kentucky. It was 150 before 2025.", "The law sets no limit on where it's sold.", "Outside the exemption. A food manufacturing permit is $125 to $135 a year for up to 1,000 square feet.", [("Law", "https://law.justia.com/codes/kentucky/chapter-217/section-217-187/"), ("Permit guide", "https://www.chfs.ky.gov/agencies/dph/dphps/fsb/FSDocs/ManufacturingStarterGuide2026.pdf")]),
 ("Indiana", "Home-based sellers, straight to the person who'll eat it.", "Not under the home rule. Wholesale honey processors register with the state.", "Packers and wholesale distributors register.", [("Home seller guide", "https://secure.in.gov/health/food-protection/files/Indiana-Home-Based-Vendor-Handbook-2.pdf"), ("Wholesale page", "https://secure.in.gov/health/food-protection/wholesale-manufactured-foods-program/starting-a-wholesale-food-business-in-indiana/")]),
 ("West Virginia", "Shelf-stable homemade food needs no permit. Hives must be registered.", "A shop or grocery can sell it for you.", "May need a food manufacturing permit. Ask.", [("Law", "https://code.wvlegislature.gov/pdf/19-35/"), ("State guide", "https://agriculture.wv.gov/farmers-market-vendor-guide")]),
 ("New York", "Honey processors who don't buy honey from others to repackage. No cap.", "The law doesn't say. Ask.", "A food processing license: $400 for two years, or $175 with ten or fewer full-time workers.", [("Law", "https://www.nysenate.gov/legislation/laws/AGM/251-Z-3")]),
 ("Wisconsin", "Only your own honey from your own bees. No cap.", "The page doesn't say. Ask.", "Gathering or buying honey from other beekeepers takes a food processing license.", [("State page", "https://datcp.wi.gov/Pages/Programs_Services/FSHoney.aspx")]),
 ("Minnesota", "Products of a farm you occupy and work, honey included.", "Not stated for honey. Ask.", "Food handlers and processors need a license.", [("Law", "https://www.revisor.mn.gov/statutes/2024/cite/28A/full"), ("State page", "https://www.mda.state.mn.us/food-licensing-exclusions-exemptions")]),
 ("Texas", "Honey the beekeeper produces. The old 2,500-pound cap ended September 1, 2025.", "The rule that limited it to direct sales was removed. Stores aren't named either way.", "Only honey you produce is covered. Expect a state food license.", [("2025 law", "https://capitol.texas.gov/tlodocs/89R/billtext/pdf/HB00519F.pdf")]),
 ("Georgia", "Your own honey, sold straight to households, fairs and farmers markets included.", "Needs a state food license.", "Needs a state food license.", [("State page", "https://agr.georgia.gov/basic-requirements-honey-producers")]),
 ("Florida", "Cottage food sellers up to $250,000 a year, honey included.", "Not allowed under the cottage rule.", "A state food permit. The listed fee is $335 for a honey packer and $355 for a food warehouse.", [("Law", "https://www.flsenate.gov/Laws/Statutes/2025/500.80"), ("Fees", "https://www.law.cornell.edu/regulations/florida/Fla-Admin-Code-Ann-R-5K-4-020")]),
]

def states_page():
    rows = [[n, a, b, c, ", ".join(f'<a href="{html.escape(u)}">{t}<span class="sr"> for {n}</span></a>' for t, u in l)] for n, a, b, c, l in STATES]
    return f'''<h1>Outside Ohio: what changes</h1>
<p class="lede col">The six jobs are the same everywhere. What moves is who needs a license, and whether an unlicensed beekeeper can sell through a store.</p>
<div class="col">
<p><b>Ohio's version is unusually easy.</b> It counts honey that's 75% from your own hives, sets no cap and lets stores sell it. In 11 other states I checked, none used a 75% test.</p>
</div>
{h2("ask", "law", "Three questions to ask in any state")}
{steps(["<b>Can a beekeeper jar their own honey without a food license, and is there a cap?</b> That decides who fills the jars.",
 "<b>Can a store sell that honey?</b> If not, sell at markets and through fundraisers, or have a licensed honey house do all the jarring.",
 "<b>What does a building need to hold or pack other people's honey?</b> That decides who hosts the drop-off, and what it costs."])}
<p class="col">Ask the agriculture department first. In some states, the health department has honey instead.</p>
{h2("table", "map", "Eleven states, side by side")}
{table("Honey rules in 11 states. Read December 23, 2026. Where it says ask, the page I read was silent", ["State", "Who can jar without a food license", "Selling through stores", "Packing or holding other people's honey", "Read it"], rows)}
{h2("shape", "loop", "How the plan changes")}
<ul class="cards">
<li><b>Stores allowed: Michigan, Pennsylvania, West Virginia</b><span class="what">Run it as written. Add Michigan's label line, or Pennsylvania's free registration.</span></li>
<li><b>Direct sales only: Indiana, Florida, Georgia</b><span class="what">Either sell only at markets and direct, or put one licensed honey house in the middle and let every jar go through it. Then the honey house, not the beekeeper, is the business that supplies stores.</span></li>
<li><b>Not clear from the page: New York, Wisconsin, Minnesota, Texas</b><span class="what">Get the store answer in writing before you promise a case.</span></li>
</ul>
{h2("federal", "law", "The same in every state")}
<ul class="plain col">
<li><b>A beekeeper</b> extracting and bottling their own honey on their farm doesn't register with FDA. Heating honey to pasteurize it changes that. <span class="cite">{src("fdaqa")}</span></li>
<li><b>A drop-off</b> holding jars for stores registers with FDA, unless it's a private home or sells mostly to shoppers. It's free. <span class="cite">{src("cfr")}</span></li>
<li><b>A driver</b> doesn't register, and sealed jars that need no refrigeration are outside the food transport rule. <span class="cite">{src("sani")}</span></li>
<li><b>A store or booth</b> selling mostly to shoppers doesn't register. <span class="cite">{src("cfr")}</span></li>
</ul>'''

if __name__ == "__main__":
    page("", "How to build a local honey business that runs itself", "Six small jobs take honey from hive to shelf. See who's best placed to do each one, what it pays, what Ohio law asks, and get a free starter kit for every job.", main_page())
    page("raise", "Beekeepers: jar it, hand it off, get paid", "What the beekeeper's job pays, Ohio's rules, a label maker and a harvest checklist, plus Ohio clubs, classes, grants and veteran programs.", raise_page(), "Raise")
    page("jar", "Run a honey house: extract and jar for other beekeepers", "What a small honey house costs, what others charge, what Ohio requires, and a finished price sheet, batch ticket and lot log.", jar_page(), "Jar")
    page("gather", "Be the honey drop-off", "How a shop, barn or farm market can collect honey from local beekeepers one morning a month: pay, Ohio registration, checklists and slips.", gather_page(), "Gather")
    page("move", "Drive the honey route", "Add local honey to a route you already drive: what it pays, how to get ten stores, and a store sheet, delivery slip and route sheet to print.", move_page(), "Move")
    page("sell", "Sell local honey: store, booth or fundraiser", "What a jar earns on a shelf, at a market table or in a fundraiser, where Ohio needs a food license and where it doesn't, and current honey prices.", sell_page(), "Sell")
    page("settle", "Keep the books for a honey business", "Match the slips, pay everyone on time and keep the books open. Free Excel workbook, payday checklist and statements.", settle_page(), "Settle")
    page("start", "Start a honey business where you live: 90-day plan", "A 90-day plan, a one-page agreement, a first-meeting agenda and what to ask the state, for starting a shared local honey business.", start_page(), "Start one")
    page("states", "Honey selling rules in 11 other states", "Who can jar honey without a food license, sell it through stores or pack other people's honey in 11 states, and how the plan changes.", states_page(), "Outside Ohio")
    print("built", sorted(str(p.relative_to(ROOT)) for p in OUT.rglob("index.html")))
