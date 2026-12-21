# Brief: build one course's 50-state regulator list (December 21, 2026)

You are adding a 50-state page to one course of the Free Compliance School (travisvought.com/compliance/),
a free, source-linked public resource by Travis Vought. Work only in the repository at /home/user/travis.

## What to produce
One file: `tools/compliance/states/<course-id>.json`, in the format in `tools/compliance/SCHEMA.md`, section
"states/<course-id>.json". Read that section first, then the course's own file
`tools/compliance/industries/<course-id>.json` (only its `regulators`, `state_directory`, `sources` and `gaps`)
so your rows match what the course teaches. Exactly 51 rows: the 50 states plus DC, alphabetical by name
(the checker has the exact list). Ohio's row should agree with the course's own Ohio regulator.

Each row names the state agency (or agencies) that does the thing your course brief below describes,
its official license lookup or verification page if one exists, and the law or rule that sets it up.

## Evidence rules (never loosen these)
- A fact goes in a row only if you read it on a page you list in that row's `source_urls`, and the date you
  read it is `retrieved_on` (today, 2026-12-21). Search results are leads, not sources: open the page.
- Prefer official pages: the agency's own site, the state code, or an official all-state list (a federal
  agency, CSBS/NMLS, a national association of the state regulators themselves). Secondary all-state lists
  (trade groups, law firms) may lead you to the agency but the row should then be confirmed on an official page;
  if you only have the secondary list, use status `partial`, cite it, and say so in `gaps`.
- A page that failed, timed out, refused you or showed a bot check was NOT read: put it in `attempts`.
  Never work around a block (no caches, archives, mirrors or alternate copies).
- Never invent an agency name, URL, citation or "no license required" claim. If unsure, `not-checked`.
- Copy no long text. Agency names exactly as the official page gives them. Notes are one short plain sentence.
- Every URL https. Keep the agency's own URL (home page or the licensing program page).

## Fetch budget and order of work
About a dozen agents share one fetch budget (roughly 400 page fetches an hour for all of us). Plan for about
100 fetches for your course. When a fetch is refused for rate limits, wait a minute and keep going; do not stop.
1. First find an official all-state list for your course if one exists (one fetch can confirm agency names and
   URLs for many states). Record it in `national`.
2. Fill every row's agency (status `partial` at least, citing the list or the agency page).
3. Then upgrade rows to `checked` by reading the lookup page or the statute/rule page, starting with Ohio,
   then Ohio's neighbors (PA, MI, IN, KY, WV), then the largest states (CA, TX, FL, NY, IL, GA, NC, NJ, VA, WA,
   AZ, MA, TN), then the rest.
4. Save the file after every 10 or so rows so partial work survives, and run
   `python3 tools/compliance_check.py --states tools/compliance/states/<course-id>.json` until it prints ok.

Do not edit any other file. Do not commit or push; the lead session does that.

## Report back (your final message)
Counts by status, which official all-state lists you used, the rows left `not-checked` and why, and anything
surprising (a state that recently changed agencies, a state with no license, a broken official link).
