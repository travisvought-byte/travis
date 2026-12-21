# Brief for each research agent (Free Compliance School)

You are researching and writing ONE industry file for a free, public compliance school on
travisvought.com/compliance/. The site owner is Travis Vought: 11 years in AML/KYC compliance at
J.P. Morgan Asset Management (CAMS), founder of Veteran Home Guardians, based in Ohio. His goal, in his
words: give everyone plain-language compliance and tailored "policies, procedures, and even
enterprise" documents for free, because "there's nothing hard about any of this."

Read /home/user/travis/tools/compliance/SCHEMA.md first and follow it exactly. Write your file to
the path you were given. Valid JSON only (no comments in the file).

How to work:
- Load WebFetch and WebSearch with ToolSearch ("select:WebFetch,WebSearch") before you start.
- Research from primary sources: ecfr.gov, uscode.house.gov, codes.ohio.gov, the regulator's own
  site. Use Cornell LII (law.cornell.edu) if ecfr.gov fails. Read the page before you cite it, and
  cite the exact section. Search results are leads, not sources.
- If a page fails, asks for a bot check, or refuses you: put it in `attempts`, try another official
  page, and never work around a block (no caches, archives, mirrors).
- Check that rules are CURRENT as of December 2026 (look for recent amendments, rescissions, court
  vacaturs, delayed effective dates). Say in `gaps` what you could not confirm.
- Never invent numbers, sections, form numbers, URLs, phone numbers or dates.
- Templates are the most useful part: write real, usable procedures (numbered steps, who does what,
  how often, what record is kept), tailorable with the placeholders, with `by_size` notes from a
  one-person shop up to a 100+ person enterprise.
- Pain points and reform ideas: factual, nonpartisan. Each reform idea is tied to a real example
  (another state that does it, a filed bill, an agency's own proposal, an SBA Office of Advocacy
  letter, a GAO report). No opinion about which approach is better.
- Do not lecture readers to obey laws; explain what the rule says, how to meet it, and how to push back.
- When done, run `python3 /home/user/travis/tools/compliance_check.py <your file>` and fix every
  error it reports (the script will exist by the time you finish; if it doesn't yet, wait a minute
  and retry; if it still doesn't exist, check the JSON yourself against the schema).
- Do NOT run git, do NOT commit or push, do NOT install packages, do NOT edit any file other than your
  own output file, and do NOT call any mcp__hearthbot__ tool. Do not email or contact anyone.
- Your final message: 5-10 lines: counts (lessons, Q&As, templates, sources), anything in `gaps`
  that matters, and any rule you found that changed recently.

## Round 2 additions (December 21, 2026)
- Every template now also needs `risk` (why the rule exists, the harm it prevents) and `tested` (what an inspector,
  examiner or auditor asks to see; start with "Expect ..."). The checker enforces both.
- Template ids must be unique across ALL course files: prefix every template id with your course's short prefix
  (for example `pawn-`, `hemp-`, `hh-`). The checker reports clashes.
- Up to 7 templates per course is fine.
- The web-fetch budget is SHARED by about a dozen agents (roughly 400 fetches an hour in total). Be economical:
  read the exact section page (codes.ohio.gov/ohio-revised-code/section-X, ecfr.gov section) rather than whole
  chapters, don't re-fetch pages, and if you're rate-limited, wait a minute and continue rather than giving up.
  A rate-limited fetch is an attempt, not a review.
- Courses already in the school (don't duplicate their content; link by referring to them in text if useful):
  basics, employers, data-security, accessibility, nonprofits, food, aml, health-privacy, alcohol, tobacco-vape,
  trucking, childcare, charitable-gaming, firearms. Cannabis lives on the-reefer.com.
