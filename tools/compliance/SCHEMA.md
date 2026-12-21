# Free Compliance School data (travisvought.com/compliance/)

Owner direction, Travis Vought, December 18-19, 2026: a free compliance school and service for any
regulated industry. Plain-language courses (what the rules mean, clear yes/no answers), and a builder
that writes tailored policies and procedures for anyone from a one-person shop to an enterprise.
Free to everyone. Cannabis lives on the-reefer.com (linked, not copied here).

One file per industry: `industries/<id>.json`. Shared lessons and templates: `industries/basics.json`.
Check a file: `python3 tools/compliance_check.py tools/compliance/industries/<id>.json`

## Evidence rules (never loosen these)
- Every claim carries `source_ids` that point at entries in the same file's `sources`.
- Prefer primary sources: the statute (uscode.house.gov, codes.ohio.gov), the regulation (ecfr.gov,
  codes.ohio.gov/ohio-administrative-code), the regulator's own pages and guidance. Secondary sources
  (trade groups, law firms, news, research) may support a pain point or a practical tip and must be
  labeled with their `kind`.
- `retrieved_on` is the date you actually read the page (2026-12-19 unless you read it earlier).
  A page that failed to load, asked for a bot check or refused you was NOT reviewed: list it in
  `attempts`, never in `sources`. Never work around a block (no caches, mirrors or archives).
- Never invent a fee, dollar threshold, deadline, section number, form number, phone or URL. If a
  source does not establish it, leave it out (or null) and add a line to `gaps`.
- Don't copy long text from sources. Summarize in your own plain words and link.
- Plain language, about 8th-grade reading level. Short sentences. Say who the rule applies to.
- Tone: a normal resource guide anyone can use. Describe what a rule says, how to meet it, what it
  costs, and how people can push back to the agency or lawmakers. Do not lecture people to obey,
  do not editorialize about whether a rule is good, stay nonpartisan.
- Ohio is the worked example for state rules (Ohio = "the Heart of America" if you ever name it in
  prose; never "the Heart of It All"). For other states, link an official or widely used list of
  every state's regulator when one exists (`state_directory`).

## industries/<id>.json
```json
{
  "id": "aml",                                   // file name without .json
  "name": "Money services and anti-money laundering",
  "short": "Money services and AML",             // <= 30 chars, for cards and menus
  "icon": "bank",                                // one of: bank shield leaf store truck heart people food glass target child lock gavel check doc scale wheelchair home car scissors hammer calculator phone tent medical gem
  "audience": "Who this course is for, one sentence (e.g. check cashers, money transmitters, pawn shops, car dealers taking cash).",
  "as_of": "2026-12-19",
  "summary": "Two or three plain sentences: who regulates it, what the core duties are, what trips small businesses up.",
  "regulators": [
    {"name": "FinCEN", "level": "federal", "role": "Writes and enforces the Bank Secrecy Act rules", "url": "https://www.fincen.gov/", "source_ids": ["fincen-home"]}
  ],
  "state_directory": {"title": "List of state money transmitter regulators (CSBS)", "url": "https://...", "source_ids": ["..."]},   // or null
  "first_steps": [                               // a starter checklist, 5-10 items, in order
    {"step": "Register with FinCEN within 180 days of starting", "detail": "One or two sentences.", "citation": "31 CFR 1022.380", "source_ids": ["..."]}
  ],
  "lessons": [                                   // 5-9 lessons; together they are the course
    {"id": "aml-program", "title": "Your written AML program",
     "plain": "What the rule means in everyday words, 3-6 sentences.",
     "how": ["Concrete steps to meet it, 3-7 items"],
     "qa": [                                       // 2-5 per lesson
       {"q": "Do I need a written AML program if I only cash a few checks a day?", "a": "yes",   // "yes" | "no" | "depends"
        "detail": "One or two sentences with the specifics (numbers, deadlines, exceptions).",
        "citation": "31 CFR 1022.210", "source_ids": ["ecfr-1022-210"]}
     ],
     "source_ids": ["ecfr-1022-210"]}
  ],
  "programs": [                                  // written policies/programs the rules require or regulators expect
    {"template": "aml-program",                    // id of a template in this file or in basics.json
     "required": "required",                       // "required" | "expected" | "good-practice"
     "who": "Every money services business",
     "citation": "31 CFR 1022.210",
     "must_include": ["Each item the rule says the written program must cover, in plain words"],
     "source_ids": ["ecfr-1022-210"]}
  ],
  "deadlines": [                                 // recurring filings and dates, the calendar a business lives by
    {"what": "File a Currency Transaction Report", "when": "Within 15 days after a cash transaction over $10,000", "citation": "31 CFR 1010.306", "source_ids": ["..."]}
  ],
  "mistakes": [                                  // 3-6 common, real problems, from regulator guidance or enforcement actions
    {"title": "Short plain title", "detail": "What goes wrong and how to avoid it.", "source_ids": ["..."]}
  ],
  "pain_points": [                               // 2-4 places where the rules make real life hard for small operators
    {"title": "Short plain title", "who": "Who feels it",
     "problem": "What it costs or demands in real life, with sourced numbers where a source gives them.",
     "reform_ideas": [
       {"idea": "A concrete change people could ask the agency or lawmakers for",
        "example": "Where it is already done, proposed, or asked for (state, bill number, agency's own proposed rule, SBA Office of Advocacy letter)",
        "source_ids": ["..."]}
     ],
     "source_ids": ["..."]}
  ],
  "push_back": {                                 // who to write to when a rule doesn't work in real life
    "rule_writer": "Which agency writes the rules, and under which law",
    "comment_url": "Where that agency's open rulemakings and comment dockets are (regulations.gov docket search, the agency's own page)",
    "feedback_url": "The agency's own feedback, ombudsman or small business contact page, if it has one",
    "lawmakers": "Which committees (federal and Ohio) oversee it, in plain words",
    "source_ids": ["..."]
  },
  "templates": [                                 // 3-6 ready-to-tailor written policies for THIS industry
    {"id": "aml-program", "name": "Anti-money laundering program", "icon": "shield",
     "summary": "One sentence: what this document does for the business.",
     "sections": [
       {"h": "Purpose", "blocks": [{"p": "This program explains how {business} ..."}]},
       {"h": "Procedure: ...", "blocks": [{"ol": ["Step", "Step"]}, {"table": [["Who", "What they do"], ["{owner} ({owner_title})", "..."]]}]}
     ],
     "by_size": {                                  // optional notes added for each size; leave out a size with nothing to add
       "solo": "How a one-person business meets this (the owner wears every hat; what can be simpler).",
       "small": "2 to 10 people.",
       "mid": "11 to 100 people: a named compliance lead, written sign-offs, quarterly checks.",
       "large": "Over 100 people or several sites: committee or board reporting, separation of duties, independent testing, a policy owner per site."
     },
     "risk": "One or two plain sentences: why this rule exists, the real harm it prevents.",
     "tested": "One or two plain sentences: what an inspector, examiner or auditor asks to see to check it (start with 'Expect ...').",
     "records": ["The logs and records this policy creates, and how long to keep each (with the rule if one sets it)"],
     "citations": ["31 CFR 1022.210"],
     "source_ids": ["ecfr-1022-210"]}
  ],
  "sources": [
    {"id": "ecfr-1022-210", "kind": "statute", "publisher": "eCFR (Office of the Federal Register)",
     "title": "31 CFR 1022.210, Anti-money laundering programs for money services businesses",
     "url": "https://www.ecfr.gov/current/title-31/subtitle-B/chapter-X/part-1022/subpart-B/section-1022.210",
     "retrieved_on": "2026-12-19"}
  ],
  "attempts": [{"url": "https://...", "on": "2026-12-19", "result": "403 / bot check / timed out"}],
  "gaps": ["What you could not establish and why"]
}
```
`kind` is one of: statute (statutes AND regulations), regulator, government, organization, compilation, news, research.

### Placeholders the builder fills in template text
{business} {address} {owner} {owner_title} {compliance_lead} {phone} {email} {effective} {review_date}
{license} {state_name} {regulator}
Use only these. Write template text so it reads well when a placeholder is left as a blank line.
Templates are starting points to tailor, not legal advice; write them as the business's own document
("{business} will...", "Staff must..."), in plain words, with real procedures (numbered steps, who
does what, how often, what record is kept), not vague statements.

## states/<course-id>.json (every state's regulator, added December 21, 2026)
One file per course that gets a 50-state page at `/compliance/<course-id>/states/`. Exactly 51 rows:
the 50 states plus DC, in alphabetical order by name. Same evidence rules as above: a row's facts
come only from pages actually read (listed in that row's `source_urls`), a failed fetch goes in
`attempts`, never invent an agency, URL or citation.
```json
{
  "course": "salons",
  "as_of": "2026-12-21",
  "what": "Which agency each row names, one plain sentence (e.g. the state board that licenses cosmetologists, barbers and salons).",
  "national": [                                   // official or widely used all-state lists you relied on (may be empty)
    {"title": "...", "url": "https://...", "publisher": "...", "kind": "official" , "retrieved_on": "2026-12-21"}   // kind: official | secondary
  ],
  "states": [
    {"code": "OH", "name": "Ohio",
     "status": "checked",                          // checked | partial | no-state-license | not-checked
     "agencies": [{"name": "State Cosmetology and Barber Board", "url": "https://cos.ohio.gov/", "covers": "cosmetology, barbering, salons"}],
     "lookup_url": "https://...",                  // official license lookup or verification page, or null
     "rules": {"cite": "R.C. Chapter 4713", "url": "https://codes.ohio.gov/..."},   // or null
     "note": "One short plain sentence, or empty.",
     "source_urls": ["https://..."],               // pages actually read for this row
     "retrieved_on": "2026-12-21"}
  ],
  "attempts": [{"url": "https://...", "on": "2026-12-21", "result": "403"}],
  "gaps": ["What you could not establish and why"]
}
```
- `checked`: agency confirmed from its own page or an official all-state list, plus lookup and/or rules read.
- `partial`: agency confirmed, but the lookup or rules link was not confirmed (leave those null).
- `no-state-license`: a page you read shows the state does not license this at the state level; name the
  agency that does handle it (if any) and say so in `note` (for example "Licensed by cities and counties").
- `not-checked`: nothing confirmed yet. `agencies` must be empty, `lookup_url` and `rules` null.
- Every URL is https and points at the official source (a .gov or the agency's own domain) unless the
  row's `note` says otherwise. Check a file: `python3 tools/compliance_check.py --states`
