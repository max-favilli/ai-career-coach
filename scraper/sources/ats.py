"""Company career-site sources: the public job-board APIs of four applicant-tracking systems.

These endpoints are published by the vendors for exactly this purpose (listing a company's
open jobs), need no login, and are the default source of the hunt.

Configure a watchlist in hunt-config.json:

    "sources": {"ats": {"companies": [
        {"ats": "greenhouse", "board": "examplecompany", "name": "Example Company"},
        {"ats": "lever",      "board": "examplecompany"},
        {"ats": "lever",      "board": "examplecompany", "region": "eu"},
        {"ats": "ashby",      "board": "ExampleCompany"},
        {"ats": "workable",   "board": "examplecompany-1"}
    ]}}

"board" is the slug in the company's careers URL:
    boards.greenhouse.io/<board>   or   job-boards.greenhouse.io/<board>
    jobs.lever.co/<board>          (jobs.eu.lever.co/<board>: add "region": "eu" to the entry)
    jobs.ashbyhq.com/<board>
    apply.workable.com/<board>

Lever hosts some customers in its EU data centre. Their careers address is
jobs.eu.lever.co/<board> and their board is served by api.eu.lever.co, not api.lever.co:
give such a company "region": "eu". A link to jobs.eu.lever.co is recognised by itself when
the queue is checked for closed postings.

All four adapters were smoke-tested against a live public board on 2026-12-13. The Lever EU
path (list a board, check an open and a closed link) was smoke-tested against one live public
EU-hosted board on the same day.
"""
import html as html_mod
import re

import requests

HEADERS = {"User-Agent": "job-hunter/1.1 (personal job search tool)", "Accept": "application/json"}
TIMEOUT = 30
PREFIX = {"greenhouse": "gh", "lever": "lv", "ashby": "ab", "workable": "wk"}

URL_PATTERNS = [
    ("greenhouse", re.compile(r"greenhouse\.io/(?:embed/job_app\?for=)?([^/?#&]+)/jobs/(\d+)", re.I)),
    ("lever", re.compile(r"jobs\.(?:eu\.)?lever\.co/([^/?#]+)/([0-9a-f-]{20,})", re.I)),
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([^/?#]+)/([0-9a-f-]{20,})", re.I)),
    ("workable", re.compile(r"apply\.workable\.com/([^/?#]+)/j/([A-Za-z0-9]+)", re.I)),
]


def html_to_text(fragment):
    """Small, dependency-free HTML to text (ATS descriptions are simple rich text)."""
    if not fragment:
        return ""
    s = html_mod.unescape(fragment)
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", s)
    s = re.sub(r"(?i)<li[^>]*>", "\n- ", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</h[1-6]>|</ul>|</ol>|</tr>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html_mod.unescape(s).replace("\xa0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n\s*\n+", "\n\n", s)
    return s.strip()


def make_id(ats, board, ext_id):
    return f"{PREFIX[ats]}-{board}-{ext_id}".lower()


def _rec(ats, board, name, ext_id, title, location, url, date, description):
    return {
        "job_id": make_id(ats, board, ext_id),
        "ext_id": str(ext_id),
        "source": ats,
        "board": board,
        "title": (title or "").strip(),
        "company": name or board,
        "location": (location or "").strip(),
        "url": url or "",
        "date": (date or "")[:10],
        "description": description or "",
    }


def _get(url, session=None):
    r = (session or requests).get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def greenhouse(board, name=None, session=None):
    data = _get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true", session)
    out = []
    for j in data.get("jobs", []):
        out.append(_rec("greenhouse", board, name or j.get("company_name"), j.get("id"), j.get("title"),
                        (j.get("location") or {}).get("name"), j.get("absolute_url"),
                        j.get("first_published") or j.get("updated_at"), html_to_text(j.get("content"))))
    return out


def lever_api_url(board, region=None):
    """Postings endpoint of a Lever board: api.lever.co, or api.eu.lever.co for region "eu"."""
    host = "api.eu.lever.co" if (region or "").strip().lower() == "eu" else "api.lever.co"
    return f"https://{host}/v0/postings/{board}?mode=json"


def url_region(url):
    """"eu" for a link to an EU-hosted Lever board (jobs.eu.lever.co/...), else None."""
    return "eu" if re.search(r"jobs\.eu\.lever\.co/", url or "", re.I) else None


def lever(board, name=None, session=None, region=None):
    data = _get(lever_api_url(board, region), session)
    out = []
    for j in data if isinstance(data, list) else []:
        parts = [j.get("descriptionPlain") or html_to_text(j.get("description"))]
        for block in j.get("lists") or []:
            parts.append((block.get("text") or "") + "\n" + html_to_text(block.get("content")))
        parts.append(j.get("additionalPlain") or html_to_text(j.get("additional")))
        created = j.get("createdAt")
        date = ""
        if created:
            import datetime as dt
            date = dt.datetime.fromtimestamp(int(created) / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
        out.append(_rec("lever", board, name, j.get("id"), j.get("text"),
                        (j.get("categories") or {}).get("location"), j.get("hostedUrl"), date,
                        "\n\n".join(p for p in parts if p and p.strip())))
    return out


def ashby(board, name=None, session=None):
    data = _get(f"https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true", session)
    out = []
    for j in data.get("jobs", []):
        if j.get("isListed") is False:
            continue
        desc = j.get("descriptionPlain") or html_to_text(j.get("descriptionHtml"))
        comp = (j.get("compensation") or {}).get("compensationTierSummary")
        if comp:
            desc += f"\n\nCompensation: {comp}"
        loc = j.get("location") or ""
        extra = [s.get("location") for s in j.get("secondaryLocations") or [] if s.get("location")]
        if extra:
            loc += " · " + ", ".join(extra)
        out.append(_rec("ashby", board, name, j.get("id"), j.get("title"), loc, j.get("jobUrl"),
                        j.get("publishedAt"), desc))
    return out


def workable(board, name=None, session=None, with_detail=True):
    """List published jobs; descriptions need one extra request per job (see workable_detail)."""
    s = session or requests
    url = f"https://apply.workable.com/api/v3/accounts/{board}/jobs"
    body = {"query": "", "location": [], "department": [], "worktype": [], "remote": []}
    out, token, pages = [], None, 0
    while pages < 20:
        payload = dict(body, token=token) if token else body
        r = s.post(url, json=payload, headers=HEADERS, timeout=TIMEOUT)
        r.raise_for_status()
        data = r.json()
        for j in data.get("results", []):
            loc = j.get("location") or {}
            where = ", ".join(x for x in (loc.get("city"), loc.get("region"), loc.get("country")) if x)
            if j.get("remote"):
                where = (where + " (remote)").strip()
            out.append(_rec("workable", board, name, j.get("shortcode"), j.get("title"), where,
                            f"https://apply.workable.com/{board}/j/{j.get('shortcode')}/",
                            j.get("published"), ""))
        token = data.get("nextPage")
        pages += 1
        if not token:
            break
    return out


def workable_detail(rec, session=None):
    """Fill rec['description'] for a Workable record (one request)."""
    j = _get(f"https://apply.workable.com/api/v2/accounts/{rec['board']}/jobs/{rec['ext_id']}", session)
    parts = [html_to_text(j.get(k)) for k in ("description", "requirements", "benefits")]
    if j.get("salary_from") or j.get("salary_to"):
        parts.append(f"Salary: {j.get('salary_from')} - {j.get('salary_to')} "
                     f"{j.get('salary_currency_iso_code') or ''} per {j.get('salary_frequency') or 'year'}")
    rec["description"] = "\n\n".join(p for p in parts if p)
    return rec


ADAPTERS = {"greenhouse": greenhouse, "lever": lever, "ashby": ashby, "workable": workable}


def list_jobs(company, session=None):
    """All open jobs of one watchlist entry {"ats": ..., "board": ..., "name": ...}.
    A Lever entry may carry "region": "eu" for a board hosted at jobs.eu.lever.co."""
    ats = (company.get("ats") or "").lower()
    if ats not in ADAPTERS:
        raise ValueError(f"unknown ats {ats!r}; use one of {sorted(ADAPTERS)}")
    if ats == "lever":
        return lever(company["board"], company.get("name"), session, region=company.get("region"))
    return ADAPTERS[ats](company["board"], company.get("name"), session)


def needs_detail(rec):
    return rec.get("source") == "workable" and not rec.get("description")


def fetch_detail(rec, session=None):
    return workable_detail(rec, session) if rec.get("source") == "workable" else rec


def parse_url(url):
    """(ats, board, ext_id) for a posting URL of a supported ATS, else None."""
    for ats, pat in URL_PATTERNS:
        m = pat.search(url or "")
        if m:
            return ats, m.group(1), m.group(2)
    return None


def check_open(url, session=None, _cache={}):
    """'open', 'closed' or 'unknown': a posting is closed when its id is no longer on the board."""
    parsed = parse_url(url)
    if not parsed:
        return "unknown"
    ats, board, ext_id = parsed
    region = url_region(url) if ats == "lever" else None
    key = (ats, board.lower(), region)
    if key not in _cache:
        try:
            jobs = lever(board, None, session, region=region) if ats == "lever" else ADAPTERS[ats](board, None, session)
            _cache[key] = {r["ext_id"].lower() for r in jobs}
        except Exception:  # noqa: BLE001
            _cache[key] = None
    ids = _cache[key]
    if ids is None:
        return "unknown"
    return "open" if ext_id.lower() in ids else "closed"
