#!/usr/bin/env python3
"""Builds the Grants for Real guide in grants/.

Edit the page text here, then run from the repo root:
    python3 tools/build_grants.py
Every link inside grants/ is relative, so the folder can move to its own
repository and domain unchanged.
"""
import os, html, json

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "grants")
BASE = "https://travisvought.com/grants/"
CHECKED = "November 29, 2026"

def ico(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="assets/icons.svg#{name}"/></svg>'

def a(url, text):
    return f'<a href="{url}">{text}</a>'

FP = '<span class="unsourced">Field practice</span>'

# ---- sources (read for this guide on the date in CHECKED) ----
S = {
 "gusa": ("Giving USA 2026 press release", "https://givingusa.org/giving-usa-charitable-giving-rose-to-617-20-billion-in-2025-surpassing-the-600-billion-mark-for-the-first-time/"),
 "epa24": ("EPA: what's new in the 2024 revision to 2 CFR 200", "https://www.epa.gov/grants/whats-new-uniform-grants-guidance-2024-revision-2-cfr-200"),
 "205": ("2 CFR 200.205, merit review", "https://www.law.cornell.edu/cfr/text/2/200.205"),
 "206": ("2 CFR 200.206, review of risk", "https://www.law.cornell.edu/cfr/text/2/200.206"),
 "334": ("2 CFR 200.334, record retention", "https://www.law.cornell.edu/cfr/text/2/200.334"),
 "403": ("2 CFR 200.403, allowable costs", "https://www.law.cornell.edu/cfr/text/2/200.403"),
 "414": ("2 CFR 200.414, indirect costs", "https://www.law.cornell.edu/cfr/text/2/200.414"),
 "appi": ("2 CFR 200 Appendix I, what a funding notice must say", "https://www.law.cornell.edu/cfr/text/2/appendix-I_to_part_200"),
 "25200": ("2 CFR 25.200, keeping SAM.gov registration active", "https://www.law.cornell.edu/cfr/text/2/25.200"),
 "ggreg": ("Grants.gov: organization registration", "https://grants.gov/applicants/applicant-registration/organization-registration"),
 "ggerr": ("Grants.gov: error messages", "https://www.grants.gov/applicants/encountering-error-messages"),
 "ggscam": ("Grants.gov: grant-related scams", "https://www.grants.gov/learn-grants/grant-fraud/grant-related-scams.html"),
 "usagov": ("USAGov: avoid free money scams", "https://www.usa.gov/no-free-money"),
 "ftc": ("FTC consumer alert, March 2026", "https://consumer.ftc.gov/consumer-alerts/2026/03/how-avoid-government-grant-scams-offer-free-money-personal-expenses"),
 "afp": ("AFP Code of Ethical Standards, Standard 21", "https://afpglobal.org/ethical-standard-deep-dive-standard-21"),
 "sfe": ("Standards for Excellence: paying a fundraiser a percentage", "https://marylandnonprofits.org/?p=20998"),
 "irsrev": ("IRS: automatic revocation for not filing", "https://www.irs.gov/charities-non-profits/automatic-revocation-of-exemption-for-nonfiling-overview"),
 "irs990n": ("IRS: who must file Form 990-N", "https://www.irs.gov/charities-non-profits/annual-electronic-notice-form-990-n-for-small-organizations-faqs-who-must-file"),
 "teos": ("IRS Tax Exempt Organization Search", "https://www.irs.gov/charities-non-profits/tax-exempt-organization-search"),
 "pfpay": ("IRS: private foundation failure to distribute", "https://www.irs.gov/charities-non-profits/private-foundations/taxes-on-failure-to-distribute-income-private-foundations"),
 "mir": ("IRS: private foundation minimum investment return", "https://www.irs.gov/charities-non-profits/private-foundations/minimum-investment-return"),
 "ppx": ("ProPublica Nonprofit Explorer", "https://projects.propublica.org/nonprofits/"),
 "ohgp": ("Ohio Grants Partnership policy (Ohio OBM)", "https://finsource.ohio.gov/SAFEManual/Grants/ohio_grants_partnership_policy.htm"),
 "ohjob": ("Ohio OBM job aid: searching and applying for funding", "https://archives.obm.ohio.gov/Files/Grants/Job_Aid/searching_and_applying_for_funding_opportunities.pdf"),
 "ohag": ("Ohio Attorney General: starting a charity in Ohio", "https://charitable.ohioago.gov/Charity-Registration/Starting-a-Charity-in-Ohio"),
 "ohagsheet": ("Ohio Attorney General: online registration information sheet", "https://charitable.ohioago.gov/Charity-Registration/Publications/Online-Charitable-Registration-Information-Sheet"),
 "fs": ("Nonprofit Law Blog: do you really know what fiscal sponsorship is?", "https://nonprofitlawblog.com/do-you-really-know-what-fiscal-sponsorship-is/"),
 "candid": ("Candid: free access to Candid search", "https://candid.org/blogs/search-nonprofits-candid-free-access/"),
 "dol14a": ("U.S. Department of Labor: Fact Sheet 14A, nonprofits and the FLSA", "https://www.dol.gov/agencies/whd/fact-sheets/14a-flsa-non-profits"),
 "blsnp": ("Bureau of Labor Statistics: research data on the nonprofit sector", "https://www.bls.gov/bdm/nonprofits/nonprofits.htm"),
 "blsmlr": ("Monthly Labor Review: nonprofit earnings and sectoral employment since 1994", "https://www.bls.gov/opub/mlr/2024/article/nonprofit-earnings-and-sectoral-employment-in-the-united-states-since-1994.htm"),
 "p5835": ("IRS Publication 5835: excess benefit transactions", "https://www.irs.gov/pub/irs-pdf/p5835.pdf"),
 "sanct": ("IRS: intermediate sanctions excise taxes", "https://www.irs.gov/charities-non-profits/charitable-organizations/intermediate-sanctions-excise-taxes"),
 "overhead": ("BBB Wise Giving Alliance, GuideStar and Charity Navigator: letter to the donors of America (2013)", "https://www.charities.org/sites/default/files/OverheadMyth_Letter_July2013.pdf"),
 "p598": ("IRS Publication 598: tax on unrelated business income", "https://www.irs.gov/publications/p598"),
 "p3079": ("IRS Publication 3079: tax-exempt organizations and gaming", "https://www.irs.gov/pub/irs-pdf/p3079.pdf"),
 "bingoex": ("IRS: exclusion of bingo from unrelated business activity", "https://www.irs.gov/charities-non-profits/exclusion-of-bingo-from-unrelated-business-activity"),
 "ohgaming": ("Ohio Attorney General: charitable gaming", "https://charitable.ohioago.gov/Charitable-Gaming"),
 "oh5q": ("Ohio Attorney General: five common questions about fundraising in Ohio", "https://charitable.ohioago.gov/Nonprofit-News/Spring-2018/Five-Common-Questions-About-Fundraising-in-Ohio?feed=Nonprofit-News-RSS"),
 "lobby": ("IRS: lobbying by 501(c)(3) organizations", "https://www.irs.gov/charities-non-profits/lobbying"),
 "campaign": ("IRS: the ban on political campaign activity by 501(c)(3) organizations", "https://www.irs.gov/charities-non-profits/charitable-organizations/restriction-of-political-campaign-intervention-by-section-501c3-tax-exempt-organizations"),
 "p1828": ("IRS Publication 1828: tax guide for churches and religious organizations", "https://www.irs.gov/pub/irs-pdf/p1828.pdf"),
 "churchfile": ("IRS: filing requirements for churches and religious organizations", "https://www.irs.gov/charities-non-profits/churches-religious-organizations/filing-requirements-for-churches-and-religious-organizations"),
 "subst": ("IRS: substantiating charitable contributions", "https://www.irs.gov/charities-non-profits/substantiating-charitable-contributions"),
 "solic": ("IRS: charitable solicitation, state requirements", "https://www.irs.gov/charities-non-profits/charitable-organizations/charitable-solicitation-state-requirements"),
 "nasco": ("National Association of State Charity Officials", "https://www.nasconet.org/"),
 "daf": ("IRS: donor-advised funds", "https://www.irs.gov/charities-non-profits/charitable-organizations/donor-advised-funds"),
 "deduct": ("IRS: charitable contribution deductions", "https://www.irs.gov/charities-non-profits/charitable-organizations/charitable-contribution-deductions"),
 "c4": ("IRS: ongoing compliance for social welfare organizations", "https://www.irs.gov/charities-non-profits/other-non-profits/life-cycle-of-a-social-welfare-organization-ongoing-compliance"),
 "bl": ("IRS: business leagues", "https://www.irs.gov/charities-non-profits/other-non-profits/business-leagues"),
 "club": ("IRS: social clubs, support by membership dues", "https://www.irs.gov/charities-non-profits/other-non-profits/social-clubs-requirements-for-exemption-support-by-membership-dues"),
 "vets": ("IRS: veterans' organizations", "https://www.irs.gov/charities-non-profits/other-non-profits/veterans-organizations"),
 "nistrmf": ("NIST AI Risk Management Framework (AI RMF 1.0)", "https://www.nist.gov/itl/ai-risk-management-framework"),
 "nist600": ("NIST AI 600-1: Generative AI Profile (July 2024)", "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf"),
 "nihai": ("NIH notice NOT-OD-25-132: fairness and originality in applications", "https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html"),
 "nsfai": ("NSF notice: generative AI in the merit review process", "https://www.nsf.gov/news/notice-to-the-research-community-on-ai"),
}

def src(*keys):
    return '<p class="cite">Source' + ("s" if len(keys) > 1 else "") + ": " + "; ".join(a(S[k][1], S[k][0]) for k in keys) + ".</p>"

def s(k, text=None):
    return a(S[k][1], text or S[k][0])

NAV = [("index.html", "Start"), ("plan.html", "Road guide"), ("pay.html", "Run it like a business"), ("funding.html", "Funding options"), ("ready.html", "Get ready"), ("find.html", "Find grants"), ("federal.html", "Federal"),
       ("foundations.html", "Foundations"), ("write.html", "Write it"), ("sponsor.html", "No 501(c)(3)?"),
       ("ai.html", "AI policy"), ("myths.html", "Myths"), ("play.html", "Practice round"), ("sources.html", "Sources")]

SISTERS = [("https://travisvought.com/", "website", "All of Travis's guides"),
           ("https://earthrules.org/", "earth-rules", "Earth Rules"),
           ("https://mobilitytalk.org/", "mobility", "Mobility Talk"),
           ("https://vethomeguard.org/", "vhg", "Veteran Home Guardians")]

def page(slug, title, desc, h1, body, script=""):
    nav = "".join(f'<li><a href="{h}"' + (' aria-current="page"' if h == slug else "") + f'>{t}</a></li>' for h, t in NAV)
    sis = "".join(f'<li><a href="{u}">{ico(i)}{t}</a></li>' for u, i, t in SISTERS)
    url = BASE + ("" if slug == "index.html" else slug)
    full = f"{title} | Grants for Real" if slug != "index.html" else title
    crumbs = [("Travis Vought", "https://travisvought.com/"), ("Grants for Real", BASE)]
    if slug != "index.html":
        crumbs.append((title, url))
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": full, "url": url,
        "description": desc, "inLanguage": "en",
        "isPartOf": {"@type": "WebSite", "name": "Travis Vought", "url": "https://travisvought.com/"},
        "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]}},
        ensure_ascii=False).replace("</", "<\\/")
    out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Grants for Real">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="https://travisvought.com/og.png">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#143229">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="https://travisvought.com/favicon.ico" sizes="any">
<link rel="stylesheet" href="assets/site.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<div class="wrap">
<header class="top">
<a class="brand" href="index.html">{ico("bank")}Grants for Real</a>
<nav class="sitenav" aria-label="Grants for Real">
<ul>{nav}</ul>
</nav>
</header>
<main id="main">
<h1>{h1}</h1>
{body}
</main>
<footer>
<p>Grants for Real is a free guide. It explains rules and public data in plain words; it is not legal or tax advice, and no funder pays to be on it.</p>
<p>Wrong, outdated or missing something? <a href="https://travisvought.com/contact/">Tell me</a> and I'll fix it. Pages checked against their sources on {CHECKED}.</p>
<p>More free guides:</p>
<ul class="sisters">{sis}</ul>
<p>Made by Travis Vought, Marengo, Ohio. <a href="https://travisvought.com/privacy/">Privacy</a></p>
</footer>
</div>
{script}<script>window.goatcounter={{path:function(){{return "/travisvought.com"+location.pathname}},referrer:function(){{try{{var u=new URL(document.referrer);return u.origin+u.pathname}}catch(e){{return ""}}}}}};</script><script data-goatcounter="https://vhg-guide.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""
    with open(os.path.join(ROOT, slug), "w") as f:
        f.write(out)

def jump(items):
    return '<nav aria-label="On this page"><ul class="jump">' + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in items) + "</ul></nav>"

def h2(id_, icon, text):
    return f'<h2 id="{id_}">{ico(icon)}{text}</h2>'

CHK = f'<p class="checked">Checked against each source on {CHECKED}. {FP} marks experienced practitioners\' judgment rather than a rule or a dataset.</p>'

# ===================== index =====================
page("index.html", "Grants for Real: how grant funding actually works",
 "A free guide to grant writing and grant funding built from funders' own rules and public data: where grants come from, what reviewers score, what gets funded, myths versus reality, and a practice round.",
 "Grants for Real",
 f"""<p class="lede">How grant funding actually works, taken from the rules funders have to follow, their published review criteria, and public money data. Not opinions.</p>
<div class="notice stance">{ico("wage")}<div><p><strong>Run it like a business, and pay the people who do the work.</strong> Working at a nonprofit should not mean working for free. Your mission decides what you're allowed to raise money for; it doesn't make the work worth less. <a href="pay.html">Where this guide stands, and what the rules say</a>.</p></div></div>
<p>Most grant advice online is somebody's hunch repeated until it sounds like a rule. This guide sticks to what you can check: federal regulations, funders' own guidelines, IRS rules, state portals and the numbers on who gives what. Where something is experienced judgment and not a rule, it says so with a {FP} tag.</p>
{CHK}
{h2("start", "map", "Pick your starting point")}
<ul class="paths">
<li class="lead"><a href="plan.html">{ico("compass")}<span><b>Build our funding road guide</b><span>Six questions about your organization, then a printable plan: which funding streams fit, in what order, and the rules for each.</span></span></a></li>
<li><a href="funding.html">{ico("bank")}<span><b>Show us every way to fund it</b><span>Donors, earned revenue, grants, events, bingo and raffles, sponsors, dues, contracts and more, with the rules for each.</span></span></a></li>
<li><a href="ready.html">{ico("review")}<span><b>We're new to grants</b><span>The foundations a funder checks before it reads a word you wrote.</span></span></a></li>
<li><a href="sponsor.html">{ico("give")}<span><b>We don't have a 501(c)(3)</b><span>How fiscal sponsorship lets a group take grant money, and the two common setups.</span></span></a></li>
<li><a href="find.html">{ico("search")}<span><b>We're ready. Where's the money?</b><span>Federal, Ohio and other states, foundations and companies, and how to qualify a funder.</span></span></a></li>
<li><a href="federal.html">{ico("flag")}<span><b>We're going federal</b><span>Registrations, how merit and risk review work, the 2024 money rules and the errors that sink applications.</span></span></a></li>
<li><a href="write.html">{ico("pencil")}<span><b>We're writing one now</b><span>Each section of an application, what a reviewer is scoring, and where budgets go wrong.</span></span></a></li>
<li><a href="ai.html">{ico("scale")}<span><b>We're using AI</b><span>A standard ladder for nonprofit AI use: what's routine, what needs a second look, what stays with a person, and who signs off at each level.</span></span></a></li>
<li><a href="featured.html">{ico("directory")}<span><b>Get our work highlighted</b><span>Registered 501(c)(3)s doing community good can ask to be featured on a county or state page.</span></span></a></li>
<li><a href="play.html">{ico("play")}<span><b>Test yourself</b><span>Work the screening desk, then sit on a review panel and score a mock application.</span></span></a></li>
</ul>
{h2("money", "data", "Where charitable money comes from")}
<p>Grants are a slice of a bigger picture. In 2025 Americans gave $617.20 billion to charity, the first year over $600 billion. Living individuals gave most of it. Foundations gave about one dollar in five, and companies about one in fourteen.</p>
<ul class="bars" aria-label="Charitable giving by source, 2025">
<li><span class="label">Individuals</span><span class="bar" aria-hidden="true"><span class="fill" style="width:100%"></span></span><span class="val">$394.2 billion, about 64%</span></li>
<li><span class="label">Foundations</span><span class="bar" aria-hidden="true"><span class="fill" style="width:29.7%"></span></span><span class="val">$117.15 billion, about 19%</span></li>
<li><span class="label">Bequests</span><span class="bar" aria-hidden="true"><span class="fill" style="width:15.8%"></span></span><span class="val">$62.19 billion, about 10%</span></li>
<li><span class="label">Corporations</span><span class="bar" aria-hidden="true"><span class="fill" style="width:11.1%"></span></span><span class="val">$43.67 billion, about 7%</span></li>
</ul>
<p>What that means for planning: foundation and corporate grants are real money, but an organization that lives only on grants is chasing a quarter of private giving. Grants work best alongside individual donors, earned income and government contracts.</p>
{src("gusa")}
<p class="cite">Percent shares are calculated from Giving USA's dollar figures.</p>
{h2("four", "bank", "The four kinds of grant money")}
<ul class="cards">
<li><b><a href="federal.html">Federal</a></b><span class="what">The biggest single awards and the heaviest rules: registration in SAM.gov, a published funding notice, merit review, risk review, and cost rules in 2 CFR 200.</span></li>
<li><b><a href="find.html#state">State</a></b><span class="what">Ohio posts state agency funding opportunities in one place, grants.ohio.gov. Much state money is federal money passed through, so the federal cost rules often follow it.</span></li>
<li><b><a href="foundations.html">Private and community foundations</a></b><span class="what">Each sets its own focus, geography and process. Private foundations must pay out a minimum amount every year, and their tax returns show exactly whom they funded.</span></li>
<li><b><a href="foundations.html#corporate">Corporate</a></b><span class="what">Company foundations follow the private foundation rules; company giving programs and employee matching follow the company's own.</span></li>
</ul>
<div class="cta"><a class="btn" href="play.html">{ico("play")}Play the practice round</a></div>
""")

# ===================== ready =====================
page("ready.html", "Get ready: what a funder checks before reading your proposal",
 "The organizational foundations grant funders verify: legal status, IRS standing, current 990 filings, Ohio Attorney General registration, books, board and SAM.gov registration for federal money.",
 "Get ready before you ask",
 f"""<p class="lede">The first read of your application is not your story. It's whether you exist, are in good standing and can be trusted with money.</p>
<p>Funders and federal agencies check status records that anyone can look up. Fix these first, in this order. Each one takes days to weeks, and none can be rushed the week a deadline lands.</p>
{CHK}
{jump([("legal","Legal and tax status"),("filings","Annual filings"),("ohio","Ohio registration"),("books","Books and board"),("federal","Federal-ready"),("selfcheck","Check yourself")])}
{h2("legal", "review", "Legal and tax status")}
<ul class="check">
<li><b>A legal entity.</b> In Ohio, a nonprofit corporation is formed with the Secretary of State under Ohio Revised Code chapter 1702 (or 1745 for unincorporated associations). {s("ohag","Ohio AG overview")} Starting from scratch, in any state? <a href="https://earthrules.org/business/nonprofit.html">Earth Rules: the nonprofit path</a> walks through the board, articles, bylaws, EIN and Form 1023 in order.</li>
<li><b>An IRS determination letter.</b> Most foundations grant only to 501(c)(3) public charities, or to others with extra paperwork. Your status and whether donors can deduct gifts to you show up in the IRS Tax Exempt Organization Search, which draws on Publication 78 data and the determination letters. {s("teos","IRS search")}</li>
<li><b>No 501(c)(3) yet?</b> You can still take grant money through a fiscal sponsor. See <a href="sponsor.html">No 501(c)(3)?</a></li>
</ul>
{h2("filings", "book", "Annual filings: the quiet deal-breaker")}
<p>Every year your organization files a Form 990, 990-EZ or 990-N with the IRS. Organizations whose gross receipts are normally $50,000 or less can file the short 990-N e-Postcard; above that it's the 990-EZ or full 990.</p>
<div class="notice">{ico("no")}<div><p><strong>Miss three years in a row and your exemption is revoked automatically.</strong> The IRS publishes the list of revoked organizations, and anyone can search it.</p><p>{s("irsrev","IRS automatic revocation")} · {s("irs990n","Who files the 990-N")}</p></div></div>
<p>Your 990s are public. Anyone, including every program officer, can read years of them free on ProPublica's Nonprofit Explorer, which holds millions of filings back to 2001. Read your own the way a funder would: revenue trend, program spending, officer pay, and whether the mission on page one matches what you're asking money for. {FP}</p>
{src("irs990n","irsrev","ppx")}
{h2("ohio", "flag", "Ohio Attorney General registration")}
<p>Ohio charities, and any organization soliciting for a charitable purpose in Ohio, must register with the Ohio Attorney General, whether or not they're tax-exempt. Register within six months of forming. Annual reports are due on the 15th day of the fifth month after your fiscal year ends, matching an IRS extension if you take one. Fees run on a sliding scale shown at filing. Groups organized exclusively for religious purposes are the most common exemption.</p>
<p>Other states have their own charity registration offices; most sit in the attorney general's or secretary of state's office. If you raise money in a state, check its rule before you solicit there. {FP}</p>
{src("ohag","ohagsheet")}
{h2("books", "plan", "Books, board and outcomes")}
<p>None of these is a single legal rule; they're what a reviewer looks for when judging whether you can run the money. {FP}</p>
<ul class="check">
<li><b>A budget for the organization, not only the project.</b> A project budget with no organizational budget behind it reads as a group that hasn't planned past this grant.</li>
<li><b>Clean, separate books.</b> A dedicated bank account, a chart of accounts that can track restricted money by grant, and monthly statements someone other than the bookkeeper reads.</li>
<li><b>A working board.</b> Minutes, a conflict of interest policy (the Form 990 asks whether you have one) and members who aren't all related or all staff.</li>
<li><b>Outcome data you already collect.</b> Counts of who you served and what changed for them, kept the same way year to year. A new program can borrow evidence from published research; an existing one should have its own numbers.</li>
<li><b>Letters of support and partners lined up early.</b> They take weeks to collect and the best partners are asked by everyone.</li>
</ul>
{h2("federal", "flag", "Federal-ready, before any deadline")}
<ul class="steps">
<li><b>Register in SAM.gov</b> to get a Unique Entity ID. The UEI comes about a day after you enter your E-Business Point of Contact; full SAM processing takes 7 to 10 business days after everything is entered. It costs nothing.</li>
<li><b>Register in Grants.gov</b>, same day, and have your E-Business Point of Contact assign who can submit.</li>
<li><b>Keep SAM active.</b> Federal rules require an active, current registration the whole time an application is under consideration or an award is open, renewed at least once a year.</li>
<li><b>Get your written systems in order.</b> Federal agencies review the financial stability, management systems, performance history and audit findings of every applicant before an award.</li>
</ul>
{src("ggreg","25200","206")}
{h2("selfcheck", "search", "Check yourself the way a funder will")}
<ol>
<li>Search your name and EIN in the {s("teos","IRS Tax Exempt Organization Search")}: are you listed, and not on the revocation list?</li>
<li>Pull your last three returns on {s("ppx","Nonprofit Explorer")}: do they tell a consistent story?</li>
<li>Look yourself up in the Ohio Attorney General's charity search: is this year's annual report filed?</li>
<li>For federal money, sign in to SAM.gov: is the registration active, and when does it expire?</li>
</ol>
""")

# ===================== find =====================
page("find.html", "Find grants: federal, Ohio, foundations and companies",
 "Where grant opportunities are actually posted: Grants.gov, Ohio's grants.ohio.gov, free Candid search at libraries, and foundation tax returns that show who they fund.",
 "Where grants are, and how to qualify a funder",
 f"""<p class="lede">Every serious grant is posted somewhere official or shows up in a funder's tax return. Paid databases help, but the free sources below cover most of the field.</p>
{CHK}
{jump([("federal","Federal"),("state","Ohio and other states"),("foundations","Foundations"),("corporate","Companies"),("qualify","Qualify a funder"),("scams","Scams")])}
{h2("federal", "flag", "Federal")}
<ul class="cards">
<li><b><a href="https://www.grants.gov/">Grants.gov</a></b><span class="what">Where federal agencies post discretionary funding notices and where most applications are submitted. Searching is free and needs no account.</span></li>
<li><b><a href="https://sam.gov/">SAM.gov</a></b><span class="what">Registration home for any organization taking federal money, and the place to look up assistance listings that describe each federal program.</span></li>
<li><b><a href="https://www.usaspending.gov/">USAspending.gov</a></b><span class="what">Who actually received past awards from a program, how much and where. Use it to see whether organizations your size and type win, and to find the state agencies that pass money down.</span></li>
</ul>
<p>Federal money often reaches small organizations second-hand: a state or county wins the federal award and runs its own competition. Those subawards carry most federal cost rules with them. {FP}</p>
{h2("state", "map", "Ohio and other states")}
<p>Ohio's Office of Budget and Management runs the Ohio Grants Partnership, the central place where state agencies, boards and commissions post funding opportunities. The site is {a("https://grants.ohio.gov/","grants.ohio.gov")}.</p>
<ul class="steps">
<li><b>Search</b> under Funding Opportunities and filter by category, agency, eligible applicant, or federal program number.</li>
<li><b>Get an OH|ID.</b> Applicants need one to apply in the portal. Create it free at {a("https://ohid.ohio.gov/","ohid.ohio.gov")}.</li>
<li><b>Set up an Ohio payee ID</b> through {a("https://ohiopays.ohio.gov/","Ohio Pays")} so the state can pay you. It can take several days.</li>
<li><b>Apply</b> in the portal, or follow the opportunity's "More Information" link when the agency takes applications elsewhere. You can save a draft, and before the deadline you can unsubmit, edit and resubmit.</li>
</ul>
{src("ohgp","ohjob")}
<p class="cite">The state's job aid is dated 2023; the screens may have changed since.</p>
<h3>Any other state</h3>
<p>The same pattern works everywhere: look for a central state grants portal (often run by the budget office), then the agencies closest to your work, then the federal pass-through programs those agencies run. Check whether the state needs its own login and vendor or payee registration before you can be paid. {FP}</p>
{h2("foundations", "search", "Foundations")}
<ul class="cards">
<li><b><a href="https://candid.org/find-us">Candid search, free at libraries</a></b><span class="what">Candid, which absorbed Foundation Directory and GuideStar, is free at more than 2,180 partner locations, mostly public libraries, including saved searches, a letter of inquiry generator and lists of open requests for proposals. Candid also runs hundreds of free courses at learning.candid.org. {s("candid","Candid")}</span></li>
<li><b><a href="https://projects.propublica.org/nonprofits/">Foundation tax returns (Form 990-PF)</a></b><span class="what">Private foundations list the grants they paid on their 990-PF. Reading two or three years tells you what a foundation really funds, at what size and where, better than its website does. Free on Nonprofit Explorer. {s("ppx","ProPublica")}</span></li>
<li><b>Community foundations</b><span class="what">Most counties are served by one. They run local competitive grants, manage donor-advised funds and usually know which local family foundations fund what. Start with the one covering your county. {FP}</span></li>
</ul>
{h2("corporate", "give", "Companies")}
<p>Company foundations are private foundations and file the same 990-PF, so you can read their giving. Company giving programs run out of the business, favor places where they have employees or customers, and often start with an employee who volunteers with you. Employee matching gifts can double donations you already get. {FP}</p>
{h2("qualify", "scale", "Qualify a funder before you write a word")}
<div class="tablewrap"><table>
<caption>Five questions, in order. One "no" usually means stop.</caption>
<thead><tr><th scope="col">Question</th><th scope="col">Where the answer lives</th></tr></thead>
<tbody>
<tr><td>Do we fit their focus, in their words?</td><td>Funder guidelines; the funding notice's eligibility and responsiveness criteria</td></tr>
<tr><td>Do they fund our geography?</td><td>Guidelines; the addresses of past grantees on the 990-PF or USAspending</td></tr>
<tr><td>Do they fund organizations like us, at our size?</td><td>Past grant lists: type of grantee, typical award</td></tr>
<tr><td>Do they accept unsolicited requests?</td><td>Guidelines. "By invitation only" means no proposal; build a relationship or move on.</td></tr>
<tr><td>Is our ask in their usual range?</td><td>Median past award, not the largest one</td></tr>
</tbody></table></div>
<p class="cite">Federal funding notices must state eligibility, responsiveness criteria and how applications are reviewed: {s("appi","2 CFR 200 Appendix I")}. The rest is {FP}.</p>
{h2("scams", "no", "Spot a grant scam")}
<p>The government doesn't award grants for personal needs like bills or debt, doesn't call you about a grant you didn't apply for, doesn't award grants by drawing, and never charges a fee to apply or to receive a federal grant. Anyone asking for a "processing fee", gift cards, a wire or crypto is a scammer. Report it at {a("https://reportfraud.ftc.gov/","ReportFraud.ftc.gov")}.</p>
{src("ggscam","ftc","usagov")}
""")

# ===================== federal =====================
page("federal.html", "Federal grants: registration, review and the 2024 money rules",
 "How federal grants work in practice: SAM.gov and Grants.gov registration timelines, reading a funding notice, merit review and risk review, the 2024 Uniform Guidance thresholds, and the errors that get applications rejected.",
 "Federal grants",
 f"""<p class="lede">Federal grants run on one rulebook, the Uniform Guidance at 2 CFR 200. Learn its shape once and every agency's notice gets easier to read.</p>
{CHK}
{jump([("register","Register"),("nofo","Read the notice"),("review","How you're judged"),("money","Money rules"),("errors","Errors that sink you")])}
{h2("register", "review", "Register early")}
<div class="tablewrap"><table>
<caption>Registration timeline from Grants.gov</caption>
<thead><tr><th scope="col">Step</th><th scope="col">How long</th></tr></thead>
<tbody>
<tr><td>SAM.gov: Unique Entity ID</td><td>About one day after you enter your E-Business Point of Contact name and email</td></tr>
<tr><td>SAM.gov: full registration</td><td>7 to 10 business days after all information is entered</td></tr>
<tr><td>Grants.gov account and roles</td><td>Same day</td></tr>
</tbody></table></div>
<p>Plan for a month, not two weeks: anything that needs correcting restarts the clock. {FP} Keep the SAM registration active and current the whole time an application is pending or an award is open, and review it at least yearly.</p>
{src("ggreg","25200")}
{h2("nofo", "book", "Read the funding notice like a reviewer")}
<p>Every federal Notice of Funding Opportunity has to tell you how you'll be judged. Since the 2024 revision, notices follow a streamlined, plain-language template. Read these parts first, in this order:</p>
<ol class="steps">
<li><b>Eligibility and responsiveness criteria.</b> These are go/no-go screens. Fail one and nobody scores the rest.</li>
<li><b>Review criteria.</b> The notice must describe each criterion and sub-criterion, and give weights or points when criteria vary in importance. Your outline should mirror them.</li>
<li><b>The review and selection process.</b> It must describe merit review and how the agency uses the scores to decide, including any other factors such as geography or past performance.</li>
<li><b>Submission requirements.</b> Forms, page limits, file formats and the deadline time zone.</li>
</ol>
{src("appi","epa24")}
{h2("review", "scale", "How you're judged: two reviews")}
<h3>Merit review: is the project good?</h3>
<p>Agencies must run an objective merit review of discretionary applications against written standards, and the process must be described in the notice. Reviewers score your application against the published criteria, not against what they wish you'd proposed.</p>
{src("205")}
<h3>Risk review: can you be trusted with the money?</h3>
<p>Before an award, the agency reviews the risk you pose. It should consider five things:</p>
<ul class="check">
<li><b>Financial stability</b></li>
<li><b>Management systems and standards</b></li>
<li><b>History of performance</b> on past awards</li>
<li><b>Audit reports and findings</b></li>
<li><b>Ability to carry out the requirements</b> of the award</li>
</ul>
<p>For awards above the simplified acquisition threshold, the agency must also review your responsibility and integrity records in SAM.gov. A good score with a weak risk review can still mean no award, or an award with extra conditions.</p>
{src("206")}
{h2("money", "bank", "Money rules since October 1, 2024")}
<p>The 2024 revision of 2 CFR 200 applies to awards that start on or after October 1, 2024.</p>
<div class="tablewrap"><table>
<caption>Key thresholds, before and after</caption>
<thead><tr><th scope="col">Rule</th><th scope="col">Now</th><th scope="col">Before</th></tr></thead>
<tbody>
<tr><td>Single Audit required when federal spending in a year reaches</td><td>$1,000,000</td><td>$750,000</td></tr>
<tr><td>De minimis indirect cost rate (no negotiated rate)</td><td>Up to 15% of modified total direct costs</td><td>10%</td></tr>
<tr><td>Equipment threshold</td><td>$10,000</td><td>$5,000</td></tr>
<tr><td>Unused supplies to sell or account for at the end</td><td>Over $10,000 total</td><td>Over $5,000</td></tr>
<tr><td>Largest fixed amount subaward</td><td>$500,000</td><td>$250,000</td></tr>
</tbody></table></div>
{src("epa24","414")}
<h3>Indirect costs</h3>
<p>An organization without a negotiated indirect cost rate may charge up to 15% of modified total direct costs with no documentation to justify it, for as long as it likes. A negotiated rate must be accepted by every federal agency unless a statute or regulation requires otherwise or the agency approves an exception.</p>
{src("414")}
<h3>Allowable costs</h3>
<p>To be charged to a federal award, a cost must be necessary and reasonable for the project and allocable to it, follow the cost rules and the award's limits, be treated consistently with your other activities, not count as both direct and indirect, follow generally accepted accounting principles, not be used as cost share on another federal award, and be adequately documented.</p>
{src("403")}
<h3>Records</h3>
<p>Keep every record for three years from the date you submit the final financial report, longer if an audit, claim or lawsuit starts in that window.</p>
{src("334")}
{h2("errors", "no", "Errors that sink applications before review")}
<ul class="cards">
<li><b>Attachment file names</b><span class="what">Grants.gov says to use only letters, numbers and a short list of symbols (underscore, hyphen, space, period, parentheses, braces, brackets, ampersand, tilde, exclamation point, comma, semicolon, apostrophe, at sign, number sign, dollar, percent, plus, equals) and to keep names to 50 characters or fewer. Breaking the rule can get the whole application rejected. Safest habit: short names with underscores, like Budget_Narrative.pdf.</span></li>
<li><b>Roles not assigned</b><span class="what">If the person submitting hasn't been given the right role by your E-Business Point of Contact, Grants.gov refuses the submission. Test it days before the deadline.</span></li>
<li><b>An expired SAM registration</b><span class="what">Registration must be active while the application is under consideration. Check the expiration date before you start writing.</span></li>
<li><b>Submitting on the last day</b><span class="what">Validation errors show up after you press submit. Leave days to fix them. {FP}</span></li>
</ul>
{src("ggerr","25200")}
""")

# ===================== foundations =====================
page("foundations.html", "Foundation and corporate grants: how they decide",
 "How private, family, community and corporate foundations decide what to fund: the 5% payout rule, reading a 990-PF, letters of inquiry, relationships, and general operating versus project support.",
 "Foundations and companies",
 f"""<p class="lede">A foundation is a small team with its own priorities and a legal duty to give money away. Your job is to show you're the best way to do what it already wants done.</p>
{CHK}
{jump([("payout","The payout rule"),("read","Read their return"),("approach","How to approach"),("support","What kind of money"),("corporate","Companies")])}
{h2("payout", "bank", "Private foundations have to give")}
<p>A private foundation must pay out a minimum distributable amount each year, built from a minimum investment return of 5% of its non-charitable-use assets, or pay a 30% excise tax on what it failed to distribute. That money can include its own programs and administrative costs, and it chooses the recipients. So "they have to give" is true; "they have to give to you" is not.</p>
{src("mir","pfpay")}
{h2("read", "search", "Read their tax return before their website")}
<p>Pull the last three 990-PF returns free on {s("ppx","Nonprofit Explorer")} and look at the list of grants paid. Write down {FP}:</p>
<ul class="check">
<li><b>Who:</b> what kinds of organizations, and are any like yours?</li>
<li><b>Where:</b> the cities and counties of grantees.</li>
<li><b>How much:</b> the typical grant, not the biggest one.</li>
<li><b>How often:</b> the same names every year means a closed circle; new names every year means an open door.</li>
<li><b>Assets:</b> roughly 5% of them is the floor on what they'll pay out.</li>
</ul>
{h2("approach", "chat", "How to approach")}
<ul class="steps">
<li><b>Follow their process exactly.</b> If the guidelines say letter of inquiry first, send a letter of inquiry. If they say by invitation only, don't send a proposal.</li>
<li><b>Call or email the program officer</b> with one specific question the guidelines don't answer. It's how relationships start. {FP}</li>
<li><b>Write a letter of inquiry</b> of one to two pages: who you are, the problem in numbers, what you'll do, what will change, how much you need and what else funds it. Candid's free search at libraries includes a letter of inquiry generator. {s("candid","Candid")}</li>
<li><b>Report on time, every time.</b> Your next grant from the same funder depends more on the last report than on the next proposal. {FP}</li>
</ul>
{h2("support", "plan", "Project money or operating money")}
<p>Project grants pay for a defined program and must be tracked separately. General operating support pays for the organization as a whole and is the most valuable kind because it covers what projects don't: rent, finance, leadership. Ask for operating support where a funder offers it, and price projects with their real share of overhead where it doesn't. {FP}</p>
{h2("corporate", "give", "Companies")}
<p>A company foundation is a private foundation under the same payout rule, and its 990-PF is public. Giving straight from the company is a business decision: it follows where the company has employees, customers and a story to tell. Lead with the overlap, offer employee volunteer days and recognition the company can use, and ask whether it matches employee gifts. {FP}</p>
""")

# ===================== write =====================
page("write.html", "Write the application: what each section is scored on",
 "Section by section, what grant reviewers score: need, approach, outcomes and evaluation, capacity, budget and justification, and sustainability, tied to published federal review rules.",
 "Write it the way it will be scored",
 f"""<p class="lede">Reviewers score against a list. Give them the list back, in the funder's order and words, with evidence on every line.</p>
<p>Federal notices must publish their review criteria, with weights when criteria differ in importance ({s("appi","2 CFR 200 Appendix I")}). Foundations usually publish what they look for in guidelines. The section guidance below is {FP} from how review panels work; the budget rules cite the regulation.</p>
{CHK}
{jump([("before","Before you write"),("need","Need"),("approach","Approach"),("outcomes","Outcomes"),("capacity","Capacity"),("budget","Budget"),("sustain","Sustainability"),("final","Final pass")])}
{h2("before", "review", "Before you write: the go/no-go read")}
<ul class="check">
<li><b>Eligible?</b> Entity type, location, size, registrations.</li>
<li><b>Responsive?</b> Does the project do what this notice is for, not something adjacent?</li>
<li><b>Can you meet every requirement?</b> Cost share, data collection, partners, reporting.</li>
<li><b>Outline from the criteria.</b> One heading per criterion, in their order, using their words.</li>
</ul>
{h2("need", "data", "Need")}
<p>Show the problem in numbers for the place you serve, from a named public source, and compare it to the state or national rate. Then show the gap: who is already working on it and why that isn't enough. Avoid the need of your organization ("we need a van"); describe the need of the people ("62 residents can't reach appointments"). Every number gets a source and a year.</p>
{h2("approach", "plan", "Approach")}
<p>Say exactly what you'll do, for whom, how often, by whom and on what timeline. Tie it to evidence that it works: research, a model others have tested, or your own results. A logic model (inputs, activities, outputs, outcomes) on one page helps a reviewer see that the pieces connect.</p>
{h2("outcomes", "yes", "Outcomes and evaluation")}
<p>Outputs are what you do (120 visits). Outcomes are what changes (80% of residents keep their housing a year later). Give each outcome a target, a baseline, how you'll measure it, when, and who collects the data. Keep them few and measurable; reviewers distrust ten soft outcomes more than three firm ones.</p>
{h2("capacity", "vhg", "Organizational capacity")}
<p>Name the people who will run it and what they've run before. Show your financial controls and past grants managed. This section speaks directly to the federal risk review of financial stability, management systems, performance history and audit findings ({s("206","2 CFR 200.206")}).</p>
{h2("budget", "bank", "Budget and justification")}
<p>The budget is where reviewers check whether the narrative is real. Every person, activity and purchase in the narrative needs a line, and every line needs a sentence explaining it.</p>
<ul class="check">
<li><b>Match the narrative.</b> Two staff in the text means two salaries in the budget.</li>
<li><b>Allowable and reasonable.</b> Federal costs must be necessary, reasonable, allocable and documented ({s("403","2 CFR 200.403")}).</li>
<li><b>Indirect costs.</b> Without a negotiated rate you may use up to 15% of modified total direct costs on federal awards ({s("414","2 CFR 200.414")}). Foundations set their own caps; ask.</li>
<li><b>Equipment.</b> Items of $10,000 or more per unit are equipment under the 2024 federal rules, with their own tracking duties ({s("epa24","EPA summary")}).</li>
<li><b>Show the whole picture.</b> Other funding, in-kind support and what this grant covers.</li>
</ul>
{h2("sustain", "share", "Sustainability")}
<p>Say what happens when the grant ends: which costs end, which shift to other funders or earned income, and which partners take on what. "We will seek additional grants" is not a plan.</p>
{h2("final", "pencil", "Final pass")}
<ol>
<li>Score your own draft against every criterion, out loud, with a colleague who hasn't read it.</li>
<li>Check every number against its source and every budget line against the text.</li>
<li>Check page limits, fonts, file names and required forms.</li>
<li>Submit days early.</li>
</ol>
<p>A grant writer can help with all of this. Pay them a flat or hourly fee: professional ethics codes bar working for a percentage of the grant ({s("afp","AFP Standard 21")}; {s("sfe","Standards for Excellence")}).</p>
<div class="cta"><a class="btn" href="play.html#panel">{ico("play")}Score a mock application</a></div>
""")

# ===================== sponsor =====================
page("sponsor.html", "No 501(c)(3)? How fiscal sponsorship works",
 "How a group without its own 501(c)(3) can receive grants through a fiscal sponsor: the comprehensive (Model A) and pre-approved grant (Model C) setups, who controls the money, and what to check before signing.",
 "No 501(c)(3)? Use a fiscal sponsor",
 f"""<p class="lede">A fiscal sponsor is an existing nonprofit that takes in money for your project, so you can start work before, or instead of, forming your own charity.</p>
{CHK}
{h2("what", "give", "What fiscal sponsorship is")}
<p>Fiscal sponsorship isn't defined in law. It describes a relationship between a tax-exempt nonprofit, the sponsor, and a project founder who wants to carry out charitable work. Two setups are common.</p>
<div class="tablewrap"><table>
<caption>The two common models</caption>
<thead><tr><td></td><th scope="col">Comprehensive (Model A)</th><th scope="col">Pre-approved grant (Model C)</th></tr></thead>
<tbody>
<tr><th scope="row">What the project is</th><td>A program inside the sponsor, no different to a regulator from the sponsor's own projects</td><td>A separate grantee of the sponsor</td></tr>
<tr><th scope="row">Who is in charge</th><td>Day-to-day management delegated to the project's director and committee, under the ultimate authority of the sponsor's board</td><td>The project runs itself; the sponsor is the grantmaker, after advance due diligence</td></tr>
<tr><th scope="row">Who employs staff</th><td>Usually the sponsor {FP}</td><td>The project's own entity {FP}</td></tr>
<tr><th scope="row">Who the funder pays</th><td>The sponsor</td><td>The sponsor, which re-grants to the project</td></tr>
</tbody></table></div>
{src("fs")}
{h2("check", "review", "What to check before you sign")}
<p>{FP}</p>
<ul class="check">
<li><b>A written agreement</b> that names the model, the fee, who owns what the project creates, and how you leave, including taking your money and work with you to your own 501(c)(3).</li>
<li><b>The fee</b> and what it buys: accounting, payroll, insurance, grant reporting.</li>
<li><b>How fast you get paid</b> and who approves spending.</li>
<li><b>Mission fit.</b> The sponsor must be able to say your project furthers its own charitable purpose.</li>
<li><b>Funder acceptance.</b> Ask each funder whether it accepts sponsored projects before you apply. Government funders often require the sponsor to apply as the lead.</li>
</ul>
<p class="cite">Fee ranges vary widely and no public dataset this guide could verify sets a standard; ask several sponsors.</p>
{h2("ohio", "flag", "In Ohio")}
<p>A sponsored project solicits under its sponsor's registration with the Ohio Attorney General; a project that forms its own charity must register within six months. {s("ohagsheet","Ohio AG")}</p>
""")

# ===================== myths =====================
def myth(q, verdict, body, srcs):
    v = {"false": ("v-false", "no", "Myth"), "true": ("v-true", "yes", "True"), "half": ("v-half", "myth", "Partly true")}[verdict]
    return f'<article class="myth"><h2>{q}</h2><span class="verdict {v[0]}">{ico(v[1])}{v[2]}</span>{body}{srcs}</article>'

M = [
 myth("“The government gives free grant money to individuals for bills, debt or a new business.”", "false",
  "<p>Government grants aren't awarded for personal needs. They fund specific programs, research and projects. Offers of personal \"free money\" from the government are scams. Individuals may qualify for benefits or loans, which are different things. Starting a business? <a href=\"https://earthrules.org/business/funding.html\">Earth Rules: paying for a business</a> covers the loans and programs that do exist.</p>", src("usagov","ftc","ggscam")),
 myth("“You pay a fee to apply for or receive a federal grant.”", "false",
  "<p>The government charges no fee to apply for a federal grant, and agencies won't demand payment to give you one. A fee request is the clearest sign of a scam.</p>", src("ggscam","ftc")),
 myth("“A good grant writer works for a percentage of the award.”", "false",
  "<p>Professional codes bar it. The Association of Fundraising Professionals' Standard 21 says members shall not accept compensation based on a percentage of contributions, or finder's or contingent fees. Standards for Excellence says the same. Pay a flat or hourly fee.</p>", src("afp","sfe")),
 myth("“Grants can't pay for overhead.”", "false",
  "<p>On federal awards, an organization without a negotiated rate may charge up to 15% of modified total direct costs with no justification, and negotiated rates must be accepted by all agencies. Foundations set their own limits, and many offer general operating support.</p>", src("414","epa24")),
 myth("“Once you have your 501(c)(3), you're set.”", "false",
  "<p>Fail to file your annual 990, 990-EZ or 990-N for three years in a row and the exemption is revoked automatically. Ohio charities also file an annual report with the Attorney General.</p>", src("irsrev","ohag")),
 myth("“Foundations are where the big charitable money is.”", "false",
  "<p>In 2025, individuals gave $394.2 billion, about 64% of all giving. Foundations gave $117.15 billion, about 19%, and corporations $43.67 billion, about 7%. Grants matter, but individual donors are most of the money.</p>", src("gusa")),
 myth("“Federal grants go to whoever knows somebody.”", "false",
  "<p>Agencies must run an objective merit review against written standards described in the notice, and the notice must publish its criteria. What does favor established groups is the separate risk review, which weighs financial stability, management systems and performance history.</p>", src("205","206","appi")),
 myth("“New organizations can't win federal grants.”", "half",
  "<p>No rule bars them. But the risk review looks at history of performance, financial stability and audits, which a new organization can't show yet. Building a record with local and state grants first is the usual path.</p>", src("206")),
 myth("“Foundations have to give money away, so some of it can come to us.”", "half",
  "<p>Private foundations must pay out a minimum distributable amount, based on 5% of their non-charitable-use assets, or face a 30% tax. They decide who gets it, and their own programs and costs can count.</p>", src("mir","pfpay")),
 myth("“Grant money is free money with no strings.”", "false",
  "<p>Federal costs must be allowable and documented, records kept three years after the final report, and organizations spending $1,000,000 or more in federal money in a year need a Single Audit. Foundation grants come with their own reports.</p>", src("403","334","epa24")),
 myth("“Without a 501(c)(3), you can't get grants.”", "half",
  "<p>Many funders require one, but a fiscal sponsor that is a 501(c)(3) can receive grants for your project, either as its own program or as a re-grant to you.</p>", src("fs")),
 myth("“Send the same proposal to as many funders as you can.”", "false",
  f"<p>Funders score fit to their own criteria and priorities, and federal notices publish responsiveness screens that end the review on a mismatch. A tailored proposal to five well-qualified funders beats a generic one to fifty. {FP}</p>", src("appi")),
]
page("myths.html", "Grant myths versus reality",
 "Twelve common grant funding myths checked against federal rules, IRS rules, ethics codes and Giving USA data: free government money, percentage-paid grant writers, overhead, new organizations and more.",
 "Myths versus reality",
 f"""<p class="lede">Twelve things people repeat about grants, checked against the rules and the data.</p>
{CHK}
""" + "\n".join(M) + f"""
<div class="cta"><a class="btn" href="play.html">{ico("play")}Test yourself in the practice round</a></div>
""")

# ===================== play =====================
page("play.html", "Practice round: the grant screening desk and review panel",
 "A free grant-writing practice game: decide which applications are ready, which need fixing and which to walk away from, then sit on a review panel and pick the strongest answer for each scored criterion.",
 "Practice round",
 f"""<p class="lede">Two rounds. First, work the screening desk. Then sit on a review panel. Every answer explains why, with the rule behind it.</p>
<p>Your score stays in your browser; nothing is sent anywhere. The scenarios and the mock funding notice are made up for practice; the rules in the explanations are real.</p>
<section aria-labelledby="desk-h">
<h2 id="desk-h">{ico("review")}Round 1: the screening desk</h2>
<p>Each case lands on your desk. Is it <b>ready to submit</b>, does it need a <b>fix first</b>, or should they <b>walk away</b>?</p>
<div id="desk" class="game" aria-live="polite"><p>Loading the game. If nothing appears, your browser may be blocking scripts.</p></div>
</section>
<section aria-labelledby="panel-h">
<h2 id="panel">{ico("scale")}<span id="panel-h">Round 2: the review panel</span></h2>
<p>You're reviewing the <b>Community Readiness Fund</b>, a mock state grant for veteran-serving groups. Here are its published criteria:</p>
<ul class="criteria">
<li><b>Need</b>, 20 points</li>
<li><b>Approach</b>, 25 points</li>
<li><b>Outcomes and evaluation</b>, 20 points</li>
<li><b>Organizational capacity</b>, 15 points</li>
<li><b>Budget and justification</b>, 20 points</li>
</ul>
<p>For each criterion, three applicants wrote a passage. Pick the one that would score highest.</p>
<div id="panelgame" class="game" aria-live="polite"><p>Loading the game.</p></div>
</section>
""", script='<script src="assets/game.js" defer></script>\n')

# ===================== pay (stance) =====================
page("pay.html", "Run it like a business: fair pay and nonprofit work",
 "Grants for Real's stance: nonprofit work is work and deserves fair pay. What the labor rules say about volunteers, how the IRS defines reasonable pay, why overhead isn't waste, and how your mission sets your fundraising rules.",
 "Run it like a business",
 f"""<p class="lede">A nonprofit is a business with a public purpose. It earns, spends, hires and plans like any other business. What's different is where the surplus goes, and what the law lets you raise money for.</p>
<div class="notice stance">{ico("wage")}<div><p><strong>Where this guide stands: working at a nonprofit should not mean working for free.</strong></p><p>Fair pay for the people who do the work, founders included, is a normal cost of delivering a mission. Plan for it from the first budget, not after the organization "takes off."</p></div></div>
{CHK}
{jump([("job","If it's a job"),("reasonable","What fair pay means"),("overhead","Overhead isn't waste"),("market","It's a real job market"),("mission","Mission sets the rules")])}
{h2("job", "wage", "If it's a job, plan it as a job")}
<p>Federal labor rules let people volunteer for charitable, religious, civic or humanitarian nonprofits, but only when they serve freely, for a public purpose, "without contemplation or receipt of compensation." Volunteers typically serve part time and don't replace paid staff.</p>
<ul class="check">
<li><b>Paid staff can't volunteer the same work.</b> A nonprofit's paid employees can't volunteer to do the kind of work they're paid to do for that same organization.</li>
<li><b>Commercial work isn't volunteer work.</b> Volunteers generally can't staff a nonprofit's commercial activities, such as a gift shop.</li>
<li><b>Working now, expecting pay later, isn't volunteering.</b> If you or a founder are putting in full-time hours expecting a salary once money comes in, that's a job waiting for a payroll line. Put it in the budget and the fundraising plan now.</li>
</ul>
{src("dol14a")}
{h2("reasonable", "scale", "What fair pay means to the IRS")}
<p>The IRS defines reasonable compensation as "the amount that would ordinarily be paid for like services by like enterprises (whether taxable or tax-exempt) under like circumstances." The same market test that limits pay also supports paying market rates: if comparable organizations pay it, it's reasonable.</p>
<p>Paying an insider more than the value of the work is an excess benefit transaction. It applies to 501(c)(3) public charities, 501(c)(4) social welfare organizations and 501(c)(29) health insurance issuers. Private foundations have their own separate rules. The person who got the excess owes a 25% tax on it, rising to 200% if it isn't corrected. Board members who knowingly approved it can owe 10%, up to $20,000 per transaction.</p>
<p>In practice: have the board set pay for the top people, using salaries from comparable organizations, and record it in the minutes. {FP}</p>
{src("p5835","sanct")}
{h2("overhead", "building", "Overhead is how the work gets done")}
<p>In 2013 the heads of the BBB Wise Giving Alliance, GuideStar and Charity Navigator wrote to America's donors that overhead "is a poor measure of a charity's performance" and that "many charities should spend more on overhead." Rent, bookkeeping, payroll and leadership are what make programs run.</p>
<p>Federal awards agree in their own way: an organization without a negotiated indirect cost rate may charge up to 15% of modified total direct costs with no justification. Ask foundations for their rate, or for general operating support.</p>
{src("overhead","414")}
{h2("market", "people", "Nonprofit work is a real job market")}
<p>In 2022, more than 300,000 nonprofit establishments accounted for 12.8 million jobs, 9.9% of all private-sector jobs. Nonprofit workers earn more on average than for-profit workers, but once the Bureau of Labor Statistics controls for workers' skills, they earn less than for-profit or government workers doing comparable work.</p>
<p>That gap is the hidden subsidy. Closing it is a fundraising and budgeting decision, not a law of nature.</p>
{src("blsnp","blsmlr")}
{h2("mission", "compass", "Your mission sets your fundraising rules")}
<p>Run it like a business, but know what kind of business the law says you are. Your tax status decides whether gifts are deductible, whether you can hold a raffle, how much you can lobby and how much income can come from outsiders. Your mission decides which of those streams fit.</p>
<div class="cta"><a class="btn" href="plan.html">{ico("compass")}Build your road guide</a> <a class="btn ghost" href="funding.html">{ico("bank")}See every funding option</a></div>
""")

# ===================== funding options =====================
STREAMS = [
 ("individual", "heart", "Individual donors", "Gifts from people, from $20 online to major gifts. The largest source of charitable money.",
  f"""<p>Living individuals gave about 64% of the $617.20 billion Americans gave to charity in 2025. For most organizations this is the most dependable unrestricted money there is, and it's the one that can pay salaries without a project attached.</p>
<ul class="check">
<li><b>$250 or more:</b> the donor needs a written acknowledgment from you, sent at the time, saying whether you gave anything in return and, if you did, a good-faith estimate of its value.</li>
<li><b>Over $75 with something in return:</b> you must tell the donor in writing that only the amount above the value of what they received is deductible, with a good-faith estimate of that value. The penalty is $10 per contribution, up to $5,000 per event or mailing.</li>
<li><b>Register before you ask.</b> Most states require charities to register before soliciting their residents, and some require annual financial reports. Ohio's is the Attorney General's charity registration. For other states, the National Association of State Charity Officials points to each office.</li>
<li><b>Deductible only for some.</b> Gifts are deductible as charitable contributions to 501(c)(3) organizations and a few others, such as war veterans' organizations. Gifts to most 501(c)(4) organizations generally aren't.</li>
</ul>""", ("gusa","subst","solic","nasco","ohag","deduct","c4")),
 ("earned", "store", "Earned revenue and fees", "Charging for services or goods tied to your mission: fees, sliding scales, training, sales.",
  f"""<p>Charging for what you do is normal and often the steadiest money a nonprofit has. Income related to your exempt purpose isn't taxed. Income from a trade or business that's regularly carried on and not substantially related to your purpose is unrelated business income.</p>
<ul class="check">
<li><b>$1,000 test:</b> gross unrelated business income of $1,000 or more in a year means filing Form 990-T.</li>
<li><b>Common exclusions:</b> businesses where substantially all the work is done by volunteers, businesses run mainly for the convenience of members, students, patients or employees, and selling donated merchandise.</li>
<li><b>Price for full cost.</b> Fees set below what the service costs need a subsidy from somewhere; name it in the budget. {FP}</li>
</ul>""", ("p598","p3079")),
 ("grants", "bank", "Grants", "Foundation, corporate and government awards, usually for a defined purpose and period.",
  f"""<p>Grants are a slice of private giving: foundations gave about 19% and companies about 7% in 2025. They're best for starting, testing or growing something specific, and for capacity like systems and staff training. Few organizations can run on grants alone.</p>
<ul class="check">
<li><b>Ask for operating support</b> where the funder offers it; it's the most valuable kind. See <a href="foundations.html">Foundations</a>.</li>
<li><b>Price projects with their real overhead</b>, including the staff time that runs them. See <a href="write.html#budget">Write it</a>.</li>
<li><b>Federal money brings the most rules.</b> See <a href="federal.html">Federal grants</a>.</li>
</ul>""", ("gusa",)),
 ("events", "ticket", "Events", "Galas, dinners, runs and auctions. Part gift, part purchase.",
  f"""<p>An event ticket is usually part gift and part purchase, so the disclosure rules for anything over $75 apply to tickets, tables and auction items.</p>
<ul class="check">
<li><b>Disclose the value</b> of the dinner or item on the ticket or receipt, and the deductible amount above it.</li>
<li><b>Serving alcohol in Ohio</b> may need a temporary permit from the Ohio Department of Commerce, Division of Liquor Control.</li>
<li><b>Count the full cost,</b> staff time included. Events build relationships and visibility; per dollar raised they're often the most expensive stream. {FP}</li>
</ul>""", ("subst","oh5q")),
 ("gaming", "dice", "Bingo, raffles and games of chance", "Legal only where state law allows it, for the organizations the state names.",
  f"""<p>State law decides whether gaming is legal at all. Federal tax law decides whether the money is taxed.</p>
<h3>In Ohio</h3>
<ul class="check">
<li><b>Raffles:</b> only 501(c)(3), (c)(4), (c)(6), (c)(7), (c)(8), (c)(10) and (c)(19) organizations may hold them. No license is needed. Organizations other than 501(c)(3)s must give at least 50% of the net profit to a charitable purpose or a government entity. Keep records at least three years. Online raffles using a random number generator aren't allowed, and businesses and individuals may not hold raffles.</li>
<li><b>Bingo</b> is licensed and regulated by the Attorney General.</li>
<li><b>No one can be paid</b> to conduct charitable gaming or bingo.</li>
</ul>
<h3>Federal tax</h3>
<ul class="check">
<li><b>Weekly gaming is a business.</b> Gaming only at an annual fundraiser isn't "regularly carried on"; weekly gaming is, so its income is unrelated business income unless an exception applies.</li>
<li><b>Exceptions:</b> traditional bingo that's legal where played and where for-profits don't regularly run bingo, and gaming run with substantially all volunteer labor. Instant bingo and pull-tabs don't get the bingo exception, and social clubs get no bingo exception.</li>
<li><b>Prize reporting:</b> bingo prizes of $1,200 or more, and raffle prizes of $600 or more that are at least 300 times the ticket price, are reported on Form W-2G.</li>
</ul>
<p>Looking for halls or partners? See <a href="https://www.findbingo.org/">Find Bingo</a>.</p>""", ("ohgaming","oh5q","p3079","bingoex")),
 ("sponsorship", "handshake", "Business sponsorships", "Companies paying to be thanked by name. Advertising is taxed differently.",
  f"""<p>A qualified sponsorship payment is one where the business gets no substantial return beyond the use or acknowledgment of its name, logo or product lines. That's not unrelated business income.</p>
<ul class="check">
<li><b>It turns into advertising</b> when you promote the sponsor's products or services: comparative or qualitative language, endorsements, prices, or inducements to buy. Advertising income can be taxable.</li>
<li><b>Write sponsorship agreements as acknowledgment:</b> name, logo, a neutral description, and nothing that tells people to buy. {FP}</li>
</ul>""", ("p598",)),
 ("membership", "people", "Membership and dues", "The core money for business leagues, social clubs and veterans' posts; a giving program for others.",
  f"""<ul class="check">
<li><b>Business leagues (501(c)(6))</b> may need to tell members how much of their dues went to lobbying or political activity, or pay a proxy tax.</li>
<li><b>Social clubs (501(c)(7))</b> may receive up to 35% of gross receipts, investment income included, from outside their membership, and no more than 15% from the general public's use of club facilities or services.</li>
<li><b>Charities with members:</b> if members get benefits, the over-$75 disclosure rule for gifts with something in return can apply to dues.</li>
</ul>""", ("bl","club","subst")),
 ("contracts", "contract", "Government contracts", "Paid to deliver a service a government buys, often by reimbursement after you deliver.",
  f"""<p>Counties, states and federal agencies buy services from nonprofits: care, training, transportation, outreach. Unlike a grant, a contract pays for a defined service, and payment often arrives after the work is done. {FP}</p>
<ul class="check">
<li><b>Plan cash flow</b> for 60 to 90 days of costs before the first payment. {FP}</li>
<li><b>Federal work needs an active SAM.gov registration,</b> renewed at least yearly.</li>
</ul>""", ("25200",)),
 ("daf", "give", "Donor-advised funds", "Grants a donor recommends from a fund held at a community foundation or other sponsor.",
  f"""<p>A donor-advised fund is an account held by a 501(c)(3) sponsoring organization. Once the donor gives to it, the sponsor has legal control; the donor keeps advisory privileges over where grants go.</p>
<ul class="check">
<li><b>Ask the donor, receive from the sponsor.</b> Your thank-you goes to the donor; the grant comes from the sponsor.</li>
<li><b>No benefits back to the donor.</b> The IRS watches for donor-advised grants that give donors or their families economic benefits. Don't let a fund grant pay for the donor's event tickets or anything else they get in return. {FP}</li>
</ul>""", ("daf",)),
 ("online", "globe", "Online giving and crowdfunding", "Giving pages, peer-to-peer campaigns and crowdfunding platforms.",
  f"""<p>Online gifts are individual gifts with a platform in the middle, so the same acknowledgment and disclosure rules apply. Compare platform and card fees before you pick one. {FP}</p>
<ul class="check">
<li><b>State registration can be triggered online.</b> States differ on when online asks count as soliciting their residents; check with each office before a national push.</li>
</ul>""", ("solic","nasco")),
 ("planned", "legacy", "Bequests and planned gifts", "Gifts in wills and estate plans. Slow to arrive, large when they do.",
  f"""<p>Bequests were about 10% of charitable giving in 2025, $62.19 billion. Start simply: a line in your materials telling people how to name you in a will, and a gift acceptance policy. {FP}</p>""", ("gusa",)),
 ("endowment", "growth", "Endowment and investment income", "Returns on invested reserves; the main engine of private foundations.",
  f"""<p>Private foundations usually live on investment income, and must pay out a minimum each year built from 5% of their non-charitable-use assets. Other organizations can build reserves and invest them under a board-approved policy. {FP}</p>""", ("mir","pfpay")),
 ("investment", "growth", "Investors, loans and owner capital", "For LLCs and social enterprises: money that expects a return.",
  f"""<p>A business with a social mission can take investment, borrow, and keep profits. Gifts to it aren't tax-deductible, and most foundations won't grant to it directly. A fiscal sponsor can carry a charitable program a business can't. {FP}</p>
<p>See <a href="sponsor.html">No 501(c)(3)?</a></p>""", ("fs",)),
]

TYPES = [
 ("pc", "501(c)(3) public charity", "Yes", "No campaign activity. Lobbying can't be a substantial part, or elect the 501(h) spending test.", "Yes, keeps 100% of raffle profit; bingo with a license",
  ["individual","earned","grants","events","sponsorship","daf","online","planned","gaming","contracts","membership","endowment"]),
 ("pf", "Private foundation", "Yes, but donors can deduct up to 30% of adjusted gross income instead of 50%", "No campaign activity; separate private foundation rules.", "Only through its 501(c)(3) status",
  ["endowment","individual","planned"]),
 ("c4", "501(c)(4) social welfare", "Generally no", "Political activity allowed only if it doesn't become the primary activity.", "Yes; at least 50% of raffle profit to charity",
  ["individual","membership","events","earned","sponsorship","online","gaming","grants","contracts"]),
 ("c6", "501(c)(6) business league", "Not as charitable gifts", "Lobbying related to its purpose is allowed; dues notices or a proxy tax may apply.", "Yes; at least 50% of raffle profit to charity",
  ["membership","events","sponsorship","earned","gaming","online"]),
 ("c7", "501(c)(7) social club", "Not as charitable gifts", "Check the IRS page for your type before any political spending.", "Yes; at least 50% to charity; no federal bingo exception",
  ["membership","events","earned","gaming"]),
 ("c19", "501(c)(19) veterans' organization", "Yes, if at least 90% of members are war veterans. To qualify at all, 75% of members must be current or former armed forces and 97.5% veterans, cadets or certain family", "Check the IRS page for your type before any political spending.", "Yes; at least 50% of raffle profit to charity",
  ["membership","events","gaming","individual","sponsorship","earned","grants","online"]),
 ("church", "Church or house of worship", "Yes. Exempt without applying, and no Form 990", "No campaign activity. Lobbying can't be a substantial part; can't elect the 501(h) test.", "Yes, as a 501(c)(3)",
  ["individual","planned","events","daf","online","earned","gaming","grants"]),
 ("fs", "Fiscally sponsored project", "Yes, as gifts to the sponsor", "The sponsor's status and rules apply.", "Only under the sponsor",
  ["individual","grants","events","sponsorship","daf","online"]),
 ("llc", "LLC or social enterprise", "No", "No exempt-status limits; ordinary business rules.", "No: businesses may not hold raffles",
  ["earned","investment","contracts","sponsorship","online","grants"]),
 ("group", "Unincorporated group", "Not unless through a sponsor", "Depends on how it organizes.", "No: individuals may not hold raffles",
  ["individual","online","events"]),
]
TYPE_SRC = ("deduct","campaign","lobby","p1828","churchfile","c4","bl","club","vets","ohgaming","fs")

SN = {k: (i, n, l) for k, i, n, l, _, _ in STREAMS}
stream_secs = []
for k, i, n, l, body, srcs in STREAMS:
    stream_secs.append(f'<section class="stream" id="{k}">{h2(k+"-h", i, n)}<p class="streamline">{l}</p>{body}{src(*srcs)}</section>')
type_rows = "".join(f'<tr><th scope="row">{n}</th><td>{d}</td><td>{p}</td><td>{g}</td></tr>' for _, n, d, p, g, _ in TYPES)
stream_list = "".join(f'<li><a href="#{k}">{ico(i)}<span><b>{n}</b><span>{l}</span></span></a></li>' for k, i, n, l, _, _ in STREAMS)

page("funding.html", "Every way to fund a nonprofit, and the rules that come with each",
 "All the main funding streams for nonprofits and mission-driven groups: individual donors, earned revenue, grants, events, bingo and raffles, sponsorships, dues, contracts, donor-advised funds, online giving, bequests and investment, with the IRS and Ohio rules each one carries.",
 "Every way to fund it",
 f"""<p class="lede">Grants are one stream of thirteen. Here's each stream, who it fits, and the rules that come with it, so you can build a mix instead of chasing one source.</p>
<p>Want this sorted for your organization? <a href="plan.html">Build your road guide</a> and it picks the streams that fit your structure, mission and goals.</p>
{CHK}
{h2("streams", "map", "The streams")}
<ul class="paths">{stream_list}</ul>
{h2("structure", "scale", "What your structure allows")}
<p>Your tax status sets the outer limits. In this table, "Ohio gaming" covers raffles and bingo under Ohio law; other states differ.</p>
<div class="tablewrap"><table>
<caption>Funding rules by type of organization</caption>
<thead><tr><th scope="col">Type</th><th scope="col">Are gifts tax-deductible?</th><th scope="col">Lobbying and politics</th><th scope="col">Ohio gaming</th></tr></thead>
<tbody>{type_rows}</tbody></table></div>
{src(*TYPE_SRC)}
{h2("nameout", "share", "Getting your name out")}
<p>Every stream above gets easier when people already know your work. If you're a registered 501(c)(3) doing community good, <a href="featured.html">ask to be highlighted</a> on the county or state page of the guide that fits your cause: veterans, disability, families or Native communities. We check your status with the IRS and confirm the entry with you before it goes up.</p>
{"".join(stream_secs)}
<div class="cta"><a class="btn" href="plan.html">{ico("compass")}Build your road guide</a></div>
""")

# ===================== planner =====================
import json
RULE = {
 "individual": "Gifts of $250 or more need a written acknowledgment; over $75 with a benefit needs a value disclosure.",
 "earned": "Unrelated business income of $1,000 or more in a year means filing Form 990-T.",
 "grants": "Ask for general operating support where offered; price projects with their share of salaries and overhead.",
 "events": "Tickets are part gift: tell buyers the value of what they get and the deductible amount.",
 "gaming": "State law decides if it's legal. In Ohio, no one can be paid to run charitable games.",
 "sponsorship": "Thank sponsors by name and logo; promoting their products turns it into taxable advertising.",
 "membership": "Dues that buy member benefits are only partly deductible as gifts.",
 "contracts": "Contracts often pay after delivery; plan cash for the gap.",
 "daf": "Thank the donor; the grant comes from the fund's sponsor. No donor benefits paid with fund money.",
 "online": "Online asks can trigger other states' charity registration rules.",
 "planned": "Add a line on how to name you in a will, and a gift acceptance policy.",
 "endowment": "Invest reserves under a board-approved policy.",
 "investment": "Investors expect a return, and gifts to a business aren't tax-deductible.",
}
NOTOPEN = {
 "pc": [("investment", "A charity has no owners, so it can't take equity investors or pay out profits. Borrowing is still possible.")],
 "pf": [("investment", "A foundation has no owners, so it can't take equity investors or pay out profits.")],
 "c4": [("daf", "Donor-advised funds sit at 501(c)(3) sponsors, which grant mostly to charities."), ("investment", "No owners, so no equity investors.")],
 "c6": [("individual", "Gifts aren't deductible as charitable contributions, so members pay dues instead."), ("grants", "Most foundations fund charities. A related 501(c)(3) can take grants for charitable work.")],
 "c7": [("individual", "Gifts aren't deductible as charitable contributions."), ("grants", "Most foundations fund charities, not clubs.")],
 "c19": [("investment", "No owners, so no equity investors.")],
 "church": [("investment", "No owners, so no equity investors.")],
 "fs": [("earned", "Earned income runs through the sponsor's books under its rules; ask the sponsor first."), ("gaming", "Raffles and bingo happen only under the sponsor, if it allows them.")],
 "llc": [("individual", "Gifts to a business aren't tax-deductible, so donation appeals are a hard sell."), ("gaming", "Ohio doesn't let businesses hold raffles."), ("daf", "Donor-advised funds grant to charities. A fiscal sponsor can carry a charitable program for you.")],
 "group": [("gaming", "Ohio doesn't let individuals hold raffles; organize first."), ("grants", "Most funders need a tax-exempt organization or a fiscal sponsor."), ("earned", "Selling as a loose group leaves members personally on the hook; form an entity first.")],
}
NOTOPEN_SRC = {"llc": ["deduct","ohgaming"], "group": ["ohgaming","fs"], "c6": ["deduct","bl"], "c7": ["deduct","club"]}

def opt(k, label, boost=(), note=None, srcs=(), fp=False, link=None):
    return {"k": k, "label": label, "boost": list(boost), "note": note, "src": [[S[x][0], S[x][1]] for x in srcs], "fp": fp, "link": link}

Q = {
 "m": [
  opt("services", "Direct services to people: food, housing, care", ["individual","contracts","grants","earned"]),
  opt("health", "Health or disability", ["contracts","earned","grants","individual"]),
  opt("vets", "Veterans and military families", ["individual","gaming","membership","events"], "Veterans' posts that meet the IRS membership tests can receive deductible gifts when at least 90% of members are war veterans.", ["vets"]),
  opt("youth", "Education, youth or child care", ["earned","grants","contracts"]),
  opt("arts", "Arts, culture or history", ["earned","membership","individual","events"]),
  opt("env", "Environment or animals", ["individual","online","membership","grants"]),
  opt("community", "Community or economic development", ["contracts","grants","earned","sponsorship"]),
  opt("advocacy", "Advocacy, policy or rights", ["individual","online","membership"], "A 501(c)(3) can't make lobbying a substantial part of its work and can't take part in campaigns. A 501(c)(4) can do more, but its donors generally can't deduct.", ["lobby","campaign","c4"]),
  opt("faith", "Faith or religious work", ["individual","planned","events"], "Churches are exempt without applying and don't file Form 990, but can't elect the 501(h) lobbying test.", ["p1828","churchfile"]),
  opt("members", "Serving members, a trade or a profession", ["membership","events","sponsorship"]),
  opt("social", "Recreation or a social club", ["membership","events"]),
 ],
 "g": [
  opt("start", "Get started: our first money in", ["individual","online","events"], "First money comes from people who already know you. Most funders want to see that community support before they give.", fp=True),
  opt("staff", "Pay our first staff, or pay the founder", ["individual","earned","membership"], "Salaries need money without strings: individual gifts, dues, earned revenue and general operating grants. Project grants rarely cover a whole position.", fp=True),
  opt("ops", "Steady money for operations", ["individual","earned","membership","contracts"], "Steady operations run on repeat money: monthly donors, dues, fees and contracts, not one-time grants.", fp=True),
  opt("project", "Fund one project or program", ["grants","sponsorship","online"], "A defined project is what grants and sponsors fund best. Price it with its share of salaries and overhead; federal awards allow up to 15% indirect without a negotiated rate.", ["414"]),
  opt("capital", "A building, vehicle or big purchase", ["individual","grants","planned"], "Big purchases usually take a capital campaign: a few large gifts first, then foundations, then the wider public.", fp=True),
  opt("grow", "Grow or reach more people", ["contracts","earned","grants"], "Growth needs money that grows with you: contracts and fees paid per person served, plus grants for the cost of expanding.", fp=True),
 ],
 "s": [
  opt("idea", "Not formed yet", [], "Pick your structure before you raise. A fiscal sponsor can let you take tax-deductible gifts and grants now.", ["fs"], link=["sponsor.html", "How fiscal sponsorship works"]),
  opt("small", "Under $50,000 a year", ["individual","online"], "If gross receipts are normally $50,000 or less, the yearly IRS filing is the e-Postcard, Form 990-N. Miss three years in a row and exemption is revoked automatically.", ["irs990n","irsrev"]),
  opt("mid", "$50,000 to $200,000 a year", [], "Above $50,000 in normal gross receipts, file Form 990-EZ or Form 990 instead of the e-Postcard.", ["irs990n"]),
  opt("large", "$200,000 to $1 million a year", ["contracts"], "At this size funders expect a board-approved budget, clean books and financial statements.", fp=True),
  opt("big", "Over $1 million a year", ["contracts","planned","endowment"], "Federal award recipients now hit the single audit threshold at $1,000,000 of federal spending in a year (it was $750,000).", ["epa24"]),
 ],
 "p": [
  opt("none", "All volunteers, and that's the plan", [], "Volunteering works when people serve freely for a public purpose, usually part time, without expecting pay. If a role becomes regular, full time or commercial, budget it as a job.", ["dol14a"]),
  opt("hire", "Planning our first paid hire", ["individual","earned"], "Budget the first hire at the rate similar organizations pay, plus payroll taxes and benefits, and raise for it before the start date.", fp=True),
  opt("paid", "We have paid staff", [], "Have the board set top pay from comparable organizations' salaries and record it. Put full salaries and overhead in every grant budget.", ["p5835"]),
  opt("founder", "The founder wants this to be a paid job", ["individual","earned"], "Say it early: this is meant to be a paid job. Put the founder's salary in the first budget at a fair rate, set by board members with no stake in it, using comparable salaries. Full-time work done expecting pay later isn't volunteering.", ["dol14a","p5835"]),
 ],
 "w": [
  opt("oh", "Ohio", [], "Register with the Ohio Attorney General before soliciting Ohioans. Ohio raffle and bingo rules apply.", ["ohag","ohgaming"]),
  opt("other", "Another state", [], "Register with your state's charity office before soliciting, and check your state's gaming law before any raffle or bingo.", ["solic","nasco"]),
  opt("multi", "Several states, or online nationwide", ["online"], "Most states require registration before you solicit their residents. Plan a registration for each state you'll ask in.", ["solic","nasco"]),
 ],
 "x": [
  opt("native", "Native-led or serving Native communities", link=["https://ninas-map.com/", "Nina's Map"]),
  opt("black", "Black-led or serving Black communities", link=["https://afromaps.org/", "Afromaps"]),
  opt("vet", "Veterans or military families", link=["https://www.vethomeguard.org/", "Veteran Home Guardians"]),
  opt("disability", "People with disabilities", link=["https://mobilitytalk.org/", "Mobility Talk"]),
  opt("family", "Mothers, parents or families", link=["https://www.yogamomtalk.com/", "Yoga Mom Talk"]),
  opt("bingo", "We run, or want to run, bingo", link=["https://www.ohiobingo.org/", "Ohio Bingo"]),
 ],
}

PLAN = {
 "streams": {k: {"icon": i, "name": n, "line": l, "rule": RULE[k]} for k, i, n, l, _, _ in STREAMS},
 "types": {k: {"name": n, "deduct": d, "politics": p, "gaming": g, "streams": st,
               "no": [[sk, r] for sk, r in NOTOPEN.get(k, [])],
               "nosrc": [[S[x][0], S[x][1]] for x in NOTOPEN_SRC.get(k, [])]} for k, n, d, p, g, st in TYPES},
 "typesrc": [[S[x][0], S[x][1]] for x in TYPE_SRC],
 "q": Q,
 "peers": [S["ppx"][0], S["ppx"][1]],
 "teos": [S["teos"][0], S["teos"][1]],
 "contact": "https://travisvought.com/contact/",
 "featured": "featured.html",
}
page("plan.html", "Your funding road guide: a plan for your organization",
 "Answer six questions about your organization and get a printable one-page funding road guide: which funding streams fit your structure, mission and goals, the rules each carries, and how to plan for paying people.",
 "Build your road guide",
 f"""<div class="noprint">
<p class="lede">Six questions. You get a one-page plan you can print: which funding streams fit, in what order, and the rules that come with each.</p>
<p>Nothing you enter leaves your browser. Your answers are saved in the page address, so you can bookmark or share your plan.</p>
<div class="notice stance">{ico("wage")}<div><p><strong>Run it like a business, and pay people.</strong> Working at a nonprofit should not mean working for free. <a href="pay.html">Why, and what the rules say</a>.</p></div></div>
<form id="planner" class="planner" novalidate>
<fieldset><legend><span class="qn">1</span>What kind of organization are you?</legend>
<div class="opts" data-q="t"></div></fieldset>
<fieldset><legend><span class="qn">2</span>What do you do?</legend>
<div class="opts" data-q="m"></div></fieldset>
<fieldset><legend><span class="qn">3</span>What are you trying to accomplish next?</legend>
<div class="opts" data-q="g"></div></fieldset>
<fieldset><legend><span class="qn">4</span>Where are you now?</legend>
<div class="opts" data-q="s"></div></fieldset>
<fieldset><legend><span class="qn">5</span>Who does the work?</legend>
<div class="opts" data-q="p"></div></fieldset>
<fieldset><legend><span class="qn">6</span>Where do you raise money?</legend>
<div class="opts" data-q="w"></div></fieldset>
<fieldset><legend><span class="qn">+</span>Anything else that applies? <span class="hint">Optional. Points you to sister guides.</span></legend>
<div class="opts" data-q="x"></div></fieldset>
<p id="planerr" class="planerr" role="alert" hidden></p>
<div class="cta"><button class="btn" type="submit">{ico("compass")}Build my road guide</button></div>
</form>
</div>
<section id="road" class="road" hidden tabindex="-1" aria-labelledby="road-h"></section>
<script type="application/json" id="plandata">{json.dumps(PLAN)}</script>
""", script='<script src="assets/planner.js" defer></script>\n')


# ===================== featured (highlight request) =====================
FEAT_CAUSES = [
 ("veterans", "Veterans and military families", "https://www.vethomeguard.org/", "Veteran Home Guardians resource guide"),
 ("disability", "Disability and mobility", "https://mobilitytalk.org/", "Mobility Talk"),
 ("families", "Mothers, parents and families", "https://www.yogamomtalk.com/", "Yoga Mom Talk"),
 ("native", "Native-led or serving Native communities", "https://ninas-map.com/", "Nina's Map"),
 ("other", "Other community good", None, "the guide that fits best"),
]
cause_opts = "".join(f'<option value="{k}">{n}</option>' for k, n, _, _ in FEAT_CAUSES)
cause_list = "".join(f'<li><b>{n}:</b> ' + (f'<a href="{u}">{g}</a>' if u else g) + '</li>' for k, n, u, g in FEAT_CAUSES)
page("featured.html", "Get your nonprofit's work highlighted",
 "Registered 501(c)(3) nonprofits doing community good can ask to be highlighted on the county or state page of the resource guide that fits their cause.",
 "Get your work highlighted",
 f"""<p class="lede">If you run a registered 501(c)(3) doing good in your community and you're working to get your name out, we're happy to highlight your work on the county or state page that fits.</p>
{h2("how", "review", "How it works")}
<ol class="steps">
<li><b>Send a request</b> with the form below. It takes a couple of minutes.</li>
<li><b>We check your EIN</b> on <a href="{S["teos"][1]}">IRS Tax Exempt Organization Search</a>. Registered 501(c)(3) organizations only.</li>
<li><b>We write a short entry</b> about your work and send it to you. Nothing goes up until you confirm it.</li>
<li><b>It goes live</b> on the county or state page of the guide that fits your cause.</li>
</ol>
{h2("where", "directory", "Where you'd appear")}
<ul class="check">{cause_list}</ul>
{h2("request", "pencil", "Ask to be highlighted")}
<form class="planner" id="featform" novalidate data-email="travis@vethomeguard.org">
<p id="featerr" class="planerr" role="alert" hidden></p>
<fieldset><legend>Your organization</legend>
<p class="field"><label for="f-name">Legal name</label><input id="f-name" name="name" type="text" maxlength="120" required autocomplete="organization"></p>
<p class="field"><label for="f-ein">EIN</label><span class="hint" id="f-ein-hint">Nine digits, like 12-3456789.</span><input id="f-ein" name="ein" type="text" inputmode="numeric" maxlength="10" required aria-describedby="f-ein-hint"></p>
<p class="field"><label for="f-url">Website or main social page</label><input id="f-url" name="url" type="url" maxlength="200" placeholder="https://" autocomplete="url"></p>
<p class="field"><label for="f-cause">Your cause</label><select id="f-cause" name="cause" required><option value="">Choose one</option>{cause_opts}</select></p>
<p class="field"><label for="f-sum">What you do, in a sentence or two</label><span class="hint" id="f-sum-hint">300 characters at most.</span><textarea id="f-sum" name="summary" rows="3" maxlength="300" required aria-describedby="f-sum-hint"></textarea></p>
</fieldset>
<fieldset><legend>Where you work</legend>
<p class="field"><label for="f-city">City</label><input id="f-city" name="city" type="text" maxlength="80" autocomplete="address-level2"></p>
<p class="field"><label for="f-county">County</label><span class="hint" id="f-county-hint">Leave blank if you serve a whole state.</span><input id="f-county" name="county" type="text" maxlength="80" aria-describedby="f-county-hint"></p>
<p class="field"><label for="f-state">State</label><input id="f-state" name="state" type="text" maxlength="40" required autocomplete="address-level1"></p>
</fieldset>
<fieldset><legend>Who we confirm with</legend>
<p class="field"><label for="f-contact">Your name and role</label><input id="f-contact" name="contact" type="text" maxlength="100" required autocomplete="name"></p>
<p class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" maxlength="120" required autocomplete="email"></p>
</fieldset>
<p><label class="opt" for="f-ok"><input type="checkbox" id="f-ok" required><span>We're a registered 501(c)(3), and I can speak for the organization on this request.</span></label></p>
<div class="cta"><button class="btn" type="submit">{ico("share")}Send my request</button></div>
<p id="featstatus" role="status" aria-live="polite"></p>
<p class="cite">Sending saves your request straight to Travis. If that ever fails, an email to travis@vethomeguard.org opens in your own mail app instead.</p>
<div id="featdone" hidden>
<h3>If your mail app didn't open</h3>
<p>Copy the text below and email it to <a href="mailto:travis@vethomeguard.org">travis@vethomeguard.org</a>.</p>
<textarea id="feattext" rows="12" readonly aria-label="Your request, ready to email"></textarea>
<p><button class="btn ghost" type="button" id="featcopy">{ico("share")}Copy request</button> <span id="featcopied" role="status"></span></p>
</div>
</form>
<p>Not a 501(c)(3) yet? See <a href="sponsor.html">No 501(c)(3)?</a> or <a href="plan.html">build your road guide</a>.</p>
""", script='<script src="assets/site-forms.js?v=20261209" defer></script><script src="assets/featured.js" defer></script>\n')


# ===================== AI policy =====================
def rung(n, name, badge, icon, what, examples, who, check):
    cls = {"go": "v-true", "look": "v-half", "stop": "v-false"}[badge[0]]
    return f'''<article class="myth rung" id="rung{n}">
<h3><span class="rungn" aria-hidden="true">{n}</span>Level {n}: {name}</h3>
<span class="verdict {cls}">{ico(icon)}{badge[1]}</span>
<p>{what}</p>
<p><b>Examples:</b> {examples}</p>
<dl class="rungdl"><dt>Who can approve</dt><dd>{who}</dd><dt>Check before it's used</dt><dd>{check}</dd></dl>
</article>'''

R = [
 rung(1, "Look things up and think out loud", ("go", "Routine"), "yes",
  "Using AI on public information, or on your own ideas, where nothing leaves the building and nothing gets sent.",
  "researching funders or a topic, summarizing a public report or funding notice, brainstorming program names, outlining a proposal, explaining a regulation in plain words.",
  "Anyone on staff or any volunteer the organization has cleared to use its tools.",
  "Facts, numbers and citations before they're reused anywhere. AI tools invent sources and figures that look real; NIST names this \"confabulation\" as a core generative AI risk. Open the source."),
 rung(2, "Internal work product", ("go", "Routine, author checks"), "review",
  "Drafts and working files that stay inside the organization and that a person will read before anyone acts on them.",
  "meeting notes, internal memos, spreadsheet formulas, first drafts of a budget narrative, checklists, translating an internal document.",
  "The person doing the work. They own it as if they wrote it.",
  "The author reads the whole thing before it's saved as a record or handed to someone else."),
 rung(3, "Goes out under your name", ("look", "Second set of eyes"), "people",
  "Anything a funder, donor, partner or the public will read as the organization speaking.",
  "grant narratives, letters of inquiry, donor thank-yous, newsletters, social posts, website copy, reports to funders, press releases.",
  "The program or department lead for their area. Grant submissions: the official authorized to sign for the organization, who certifies it regardless of what tool helped.",
  "A person other than the drafter reviews it. Check the funder's own AI rules first; some limit or forbid AI-written applications (see below). Never invented quotes, stories, outcomes or numbers."),
 rung(4, "Touches people's information", ("look", "Approved tools only"), "contract",
  "Putting non-public information about real people into an AI tool. The question is no longer the output; it's where the data goes and who keeps it.",
  "donor lists and giving history, client or resident records, veterans' service records, health or disability details, volunteer background checks, staff files, confidential review materials.",
  "The executive director approves the tool and the use. The board approves the list of tools allowed to hold this kind of data.",
  "Only tools on the approved list, under business terms that bar training on your data and set retention. Minimum data needed, names stripped where they aren't needed. Free consumer chat tools: no."),
 rung(5, "Acts without a person in between", ("stop", "Off by default"), "no",
  "The AI does something in the world (sends, posts, pays, changes a record, decides) before a person sees it.",
  "emails or texts sent unread, auto-posting, auto-replies to donors or clients, scheduling on someone's behalf, updating the donor database, sorting who gets served first.",
  "Off unless the executive director writes a narrow exception (what it can do, to whom, how often) and the board is told. Each exception is logged and has an off switch someone owns.",
  "A person reviews a sample of what it did, on a set schedule, and anyone can stop it. Moving money and decisions about people's eligibility or services stay with a person: no exceptions."),
]

page("ai.html", "AI policy for nonprofits: who can approve what",
 "A standard AI governance ladder for nonprofits: five levels from routine research to automated actions, the questions that place a use on the ladder, who approves at each level, what funders like NIH and NSF require, and a one-page policy to adopt.",
 "AI policy: who can approve what",
 f"""<p class="lede">Every organization will use AI. Most won't write down how. This page is a standard way to decide, built on one idea: the closer a use gets to people, data and action, the more senior the person who signs off.</p>
<div class="notice stance">{ico("scale")}<div><p><strong>AI supports the work. A named person is accountable for every result.</strong></p><p>This isn't a list of orders. It lays out the reasoning so your board and staff can place any use, including ones nobody has thought of yet, and know who decides.</p></div></div>
<p class="checked">Federal funder rules and NIST guidance checked on {CHECKED}. The five-level ladder, roles and defaults are {FP}: a standard built on those sources, not a law.</p>
{jump([("ladder","The ladder"),("place","Place a new use"),("never","Never"),("roles","Who does what"),("funders","What funders say"),("tools","Approving a tool"),("adopt","Adopt it")])}

{h2("ladder", "growth", "The ladder: least to most intrusive")}
<p>Five levels. Each step up adds one thing: the output leaves the building, real people's data goes in, or the AI acts on its own. Each step up raises who approves it.</p>
<div class="tablewrap"><table>
<caption>The five levels at a glance</caption>
<thead><tr><th scope="col">Level</th><th scope="col">What changes</th><th scope="col">Default</th><th scope="col">Approves</th></tr></thead>
<tbody>
<tr><th scope="row">1. Look things up</th><td>Public information, nothing sent</td><td>Routine</td><td>Anyone cleared</td></tr>
<tr><th scope="row">2. Internal work</th><td>Stays inside, a person reads it</td><td>Routine</td><td>The author</td></tr>
<tr><th scope="row">3. Goes out under your name</th><td>Others read it as you</td><td>Second set of eyes</td><td>Program lead; signing official for grants</td></tr>
<tr><th scope="row">4. People's information</th><td>Non-public data goes in</td><td>Approved tools only</td><td>Executive director; board sets the tool list</td></tr>
<tr><th scope="row">5. Acts on its own</th><td>No person in between</td><td>Off</td><td>Written exception from the executive director; board told</td></tr>
</tbody></table></div>
""" + "\n".join(R) + f"""
{src("nist600","nistrmf")}

{h2("place", "compass", "Place a new use: six questions")}
<p>When someone proposes a use the ladder doesn't name, answer these. Start at level 1. Each yes moves it up at least one level; the highest level reached is where it lives.</p>
<ol class="steps">
<li><b>Will anyone outside the organization read it as us?</b> Yes means level 3 or higher.</li>
<li><b>Does information about a real person go in that isn't already public?</b> Yes means level 4 or higher.</li>
<li><b>Does it send, post, pay, change a record or decide anything before a person sees it?</b> Yes means level 5.</li>
<li><b>Can it be undone?</b> A post can come down; a sent email, a payment or a turned-away client can't. If not, treat it one level higher than the other answers say.</li>
<li><b>Does a funder, contract, law or the data's owner have a rule about it?</b> Their rule wins over this ladder. Read the funding notice and the grant agreement.</li>
<li><b>What's the worst realistic mistake, and who pays for it?</b> If the answer is a client, a donor or a veteran rather than the organization, go up a level.</li>
</ol>
<p>This follows the shape of NIST's AI Risk Management Framework: govern (who owns it), map (what the use touches), measure (how you'll check it) and manage (what you do when it goes wrong). The framework is voluntary and written for any size of organization. {s("nistrmf","NIST AI RMF")}</p>

{h2("never", "no", "Never, at any level")}
<div class="notice">{ico("no")}<div>
<ul class="check">
<li><b>Invented proof.</b> No AI-made testimonials, client stories, quotes, photos of \"participants\" or outcome numbers presented as real.</li>
<li><b>Pretending to be a person.</b> No AI writing as a named staff member, donor or client without that person's knowledge and approval.</li>
<li><b>Other people's confidential material in public tools.</b> Including proposals you've been asked to review for a funder or a partner.</li>
<li><b>Breaking a funder's rule.</b> If the notice limits AI use, that's the rule for that application.</li>
<li><b>Machine-only decisions about people.</b> Who gets served, hired, let go or turned away is decided by a person, who can explain why.</li>
</ul></div></div>

{h2("roles", "people", "Who does what")}
<p>Roles, not titles. In a small organization one person may hold several. The one rule that survives at any size: <b>at level 3 and above, the person who approves is not the person who made it.</b> In a two-person shop, a board member can be the second set of eyes. {FP}</p>
<div class="tablewrap"><table>
<caption>Roles and responsibilities</caption>
<thead><tr><th scope="col">Role</th><th scope="col">Responsible for</th></tr></thead>
<tbody>
<tr><th scope="row">Board</th><td>Adopts the policy and reviews it once a year. Approves the list of tools allowed to hold people's information. Is told about every level 5 exception and every incident.</td></tr>
<tr><th scope="row">Executive director</th><td>Owns the policy day to day. Approves tools and level 4 uses, writes and logs any level 5 exception, names who fills each role, and answers for incidents.</td></tr>
<tr><th scope="row">Program or department leads</th><td>Approve level 3 work in their area. Make sure their people know the ladder.</td></tr>
<tr><th scope="row">Signing official</th><td>Certifies grant applications and funder reports. Responsible for every word submitted, whoever or whatever drafted it.</td></tr>
<tr><th scope="row">Data owner</th><td>Knows where people's information lives and which tools may touch it. Often the executive director in a small organization.</td></tr>
<tr><th scope="row">Staff and volunteers</th><td>Use levels 1 and 2 freely, check what they use, ask before going up a level, and report mistakes right away without fear of blame for reporting.</td></tr>
</tbody></table></div>

{h2("funders", "flag", "What funders say about AI")}
<p>Rules are arriving funder by funder. Two federal examples show where it's heading:</p>
<ul class="check">
<li><b>NIH (July 2025).</b> Applications substantially developed by AI, or with sections that are, are not treated as the applicant's original ideas. If found after award, NIH can refer it for a research misconduct review and take enforcement action, up to termination. NIH also capped principal investigators at six applications a year, citing applicants who used AI to file dozens. {s("nihai","NIH notice")}</li>
<li><b>NSF (December 2023).</b> Reviewers may not upload proposal content to unapproved AI tools; NSF treats that as a confidentiality breach. Proposers are encouraged to say in the project description whether and how they used AI, and remain responsible for accuracy. {s("nsfai","NSF notice")}</li>
</ul>
<p>For everyone else: read the notice, the guidelines and the agreement. If a funder asks about AI use, answer plainly. If it doesn't ask and you're unsure, ask the program officer. {FP}</p>

{h2("tools", "review", "Approving a tool")}
<p>Before a tool goes on the approved list, the executive director (or whoever they name) gets written answers to these:</p>
<ul class="check">
<li><b>Does the vendor train on what you put in?</b> Can that be turned off, and is it off by default on your plan?</li>
<li><b>How long do they keep it,</b> and can you delete it?</li>
<li><b>Who in your organization has accounts,</b> and who removes access when someone leaves?</li>
<li><b>Is there a record</b> of what was sent or done, for level 4 and 5 uses?</li>
<li><b>What does it cost,</b> and who approved the spending?</li>
</ul>
<p>Keep a one-page log: tool, what it's approved for, highest level allowed, who approved it, date. Review it with the policy each year. {FP}</p>

{h2("adopt", "contract", "Adopt it: a one-page policy")}
<p>Copy this into your board minutes or handbook and fill in the names.</p>
<div class="notice"><div>
<p><strong>[Organization] AI use policy</strong></p>
<p>[Organization] uses artificial intelligence to support its work, not to replace the judgment of the people accountable for it. A named person is responsible for every result.</p>
<p>We follow the five-level Grants for Real AI ladder: (1) research and brainstorming, (2) internal work product, (3) anything published or sent under our name, (4) anything involving non-public information about people, (5) any action taken without a person reviewing it first. Levels 1 and 2 are routine. Level 3 requires review by someone other than the drafter. Level 4 is allowed only in tools on the board-approved list. Level 5 is off unless the executive director grants a written, logged exception and informs the board. Moving money and decisions about people's services or employment are always made by a person.</p>
<p>Where a funder, contract or law sets a stricter rule, that rule applies.</p>
<p>Policy owner: ____________ · Data owner: ____________ · Approved tools list kept by: ____________</p>
<p>Adopted by the board on ____________. Reviewed every year.</p>
</div></div>
<p>Want this tailored to your organization's actual tools, roles and funders? <a href="https://travisvought.com/contact/">Get in touch</a>.</p>
{src("nistrmf","nist600","nihai","nsfai")}
""")

# ===================== sources =====================
rows = "".join(f'<li>{a(u, t)}</li>' for t, u in S.values())
page("sources.html", "Sources, method and gaps",
 "Every source behind Grants for Real, how the guide was planned, and the gaps still open.",
 "Sources, method and gaps",
 f"""<p class="lede">Every rule and number on this site links to where it came from. Here is the full list, how the guide was planned, and what it doesn't cover yet.</p>
{h2("list", "book", "Sources read for this guide")}
<p>Each was read on or about {CHECKED}.</p>
<ul class="cards" style="font-size:1rem">{rows}</ul>
{h2("tags", "myth", "What the Field practice tag means")}
<p>{FP} marks guidance drawn from how grantmakers and reviewers commonly work, not from a regulation, a funder's published rule or a dataset. It's labeled so you can weigh it accordingly.</p>
{h2("method", "plan", "How the guide was planned")}
<p>It was built as an operational plan:</p>
<ul class="check">
<li><b>The problem.</b> Small and new organizations lose grants on things that have nothing to do with the quality of their work: status problems, registration delays, misread criteria, budgets that don't match, and advice that's opinion passed off as rule.</li>
<li><b>Information needed.</b> How each kind of organization is allowed to raise money, what each funding stream requires, what labor and tax rules say about pay, what funders check, what reviewers score, the money rules, where opportunities are posted, who actually gives, and how groups without a 501(c)(3) can take part.</li>
<li><b>Where it lives.</b> Federal regulation (2 CFR 200 and 25), Grants.gov and SAM.gov, IRS rules and data, the Ohio Office of Budget and Management and Attorney General, Giving USA, Candid, foundation tax returns, and professional ethics codes.</li>
<li><b>Gaps.</b> Listed below.</li>
</ul>
{h2("gaps", "search", "Known gaps")}
<ul>
<li>State pages beyond Ohio. The pattern on <a href="find.html#state">Find grants</a> applies; state-by-state pages are next.</li>
<li>Published success rates by federal program and foundation. Few funders publish them; where an agency does, it will be added.</li>
<li>Fiscal sponsor fee data from a verifiable survey.</li>
<li>A list of Ohio community foundations by county.</li>
<li>Charity registration and gaming rules for states beyond Ohio. The road guide points to each state's office through NASCO for now.</li>
<li>Salary benchmarks by role and region. Until then, compare the pay that similar organizations report on their Form 990 through ProPublica Nonprofit Explorer.</li>
</ul>
""")
print("built", len(NAV), "pages into", os.path.abspath(ROOT))
