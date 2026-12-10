#!/usr/bin/env python3
"""Check every outside link on travisvought.com.

Reads every .html page in the repo, collects each http(s) link, and fetches it
once. Reports links that fail, end on another domain, or land on a page that
looks parked, unpublished or broken (Wix and GitHub Pages error pages, domain
for sale, coming soon). Prints a table and writes link-report.md.

Run:  python3 tools/check_links.py        (exit code 0 always; it only reports)
      python3 tools/check_links.py URL...  (check only these addresses, e.g. a
                                            replacement before putting it in a page)
"""
import concurrent.futures as cf
import html
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
SKIP_HOSTS = {"travisvought.com", "www.travisvought.com"}  # same site; checked as files
BAD_SIGNS = [
    "domain is for sale", "buy this domain", "parked free", "this domain may be for sale",
    "site isn't published", "site was not found", "looks like this domain isn't connected",
    "there isn't a github pages site here", "404 file not found", "page not found",
    "coming soon", "under construction", "account suspended", "this site can",
]
OWN = ("abuseofoffice.org", "afromaps.org", "earthrules.org", "grantsforreal.org",
       "vethomeguard.org", "libertarianenough.org", "mobilitytalk.org", "ninas-map.com",
       "ohioweed.org", "the-reefer.com", "voughtbooks.com", "findbingo.org",
       "ohiobingo.org", "yogamomtalk.com", "stripclubguide.org", "themif.org",
       "thepowertomovefilm.com", "whytesla.org", "ohiomom.org")


def links():
    found = {}
    for page in sorted(ROOT.rglob("*.html")):
        if ".git" in page.parts or "node_modules" in page.parts:
            continue
        text = page.read_text(errors="replace")
        for m in re.finditer(r'href="(https?://[^"]+)"', text):
            url = html.unescape(m.group(1)).split("#")[0]
            host = urllib.parse.urlsplit(url).hostname or ""
            if host in SKIP_HOSTS:
                continue
            found.setdefault(url, set()).add(str(page.relative_to(ROOT)))
    return found


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read(200000).decode("utf-8", "replace")
            return r.status, r.geturl(), body, ""
    except urllib.error.HTTPError as e:
        try:
            body = e.read(50000).decode("utf-8", "replace")
        except Exception:
            body = ""
        return e.code, url, body, ""
    except Exception as e:  # DNS, TLS, timeout
        return 0, url, "", f"{type(e).__name__}: {e}"[:160]


def judge(url, status, final, body, err):
    title = ""
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    if m:
        title = " ".join(html.unescape(m.group(1)).split())[:90]
    low = (title + " " + body[:20000]).lower()
    host0 = (urllib.parse.urlsplit(url).hostname or "").removeprefix("www.")
    host1 = (urllib.parse.urlsplit(final).hostname or "").removeprefix("www.")
    problems = []
    if err:
        problems.append(err)
    elif status >= 400:
        problems.append(f"HTTP {status}")
    if host0 != host1 and status and status < 400:
        problems.append(f"redirects to {host1}")
    own = host0.endswith(OWN)
    if body and (own or status < 400):
        for sign in BAD_SIGNS:
            if sign in low[:3000] or (own and sign in title.lower()):
                problems.append(f'says "{sign}"')
                break
    return title, problems, own


def main():
    found = {u: {"(command line)"} for u in sys.argv[1:]} or links()
    rows = []
    with cf.ThreadPoolExecutor(12) as ex:
        futs = {ex.submit(fetch, u): u for u in found}
        for f in cf.as_completed(futs):
            u = futs[f]
            status, final, body, err = f.result()
            title, problems, own = judge(u, status, final, body, err)
            rows.append((not problems, not own, u, status, final, title, problems, sorted(found[u])))
    rows.sort()
    out = ["| | Link | Status | Title | Problem | On pages |", "|---|---|---|---|---|---|"]
    for ok, _, u, status, final, title, problems, pages in rows:
        mark = "ok" if ok else "CHECK"
        out.append(f"| {mark} | {u} | {status} | {title.replace('|', '/')} | {'; '.join(problems)} | {', '.join(pages[:3])} |")
    report = "\n".join(out)
    (ROOT / "link-report.md").write_text(report + "\n")
    print(report)
    bad = sum(1 for r in rows if not r[0])
    print(f"\n{len(rows)} links, {bad} to check", file=sys.stderr)


if __name__ == "__main__":
    main()
