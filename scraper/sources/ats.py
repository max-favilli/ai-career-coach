"""Company career-site sources: the public job lists of six applicant-tracking systems.

These endpoints and feeds are published by the vendors for exactly this purpose (listing a
company's open jobs), need no login, and are the default source of the hunt.

Configure a watchlist in hunt-config.json:

    "sources": {"ats": {"companies": [
        {"ats": "greenhouse", "board": "examplecompany", "name": "Example Company"},
        {"ats": "lever",      "board": "examplecompany"},
        {"ats": "lever",      "board": "examplecompany", "region": "eu"},
        {"ats": "ashby",      "board": "ExampleCompany"},
        {"ats": "workable",   "board": "examplecompany-1"},
        {"ats": "personio",   "board": "examplecompany"},
        {"ats": "teamtailor", "board": "examplecompany"},
        {"ats": "teamtailor", "board": "careers.example.com"}
    ]}}

"board" is the slug in the company's careers URL:
    boards.greenhouse.io/<board>   or   job-boards.greenhouse.io/<board>
    jobs.lever.co/<board>          (jobs.eu.lever.co/<board>: add "region": "eu" to the entry)
    jobs.ashbyhq.com/<board>
    apply.workable.com/<board>
    <board>.jobs.personio.de       (or <board>.jobs.personio.com: the same board)
    <board>.teamtailor.com         (a career site on the company's own domain: give the whole
                                    host name as the board, for example "careers.example.com")

Personio and Teamtailor career sites belong to the company, not to the vendor. Before reading
one, the script reads the site's robots.txt once. A site that says there that its content must
not be given to AI models (Content-Signal: ai-input=no) is not read: the hunt hands postings
to a model, so the company's wish is respected and the board is reported as refused.

Lever hosts some customers in its EU data centre. Their careers address is
jobs.eu.lever.co/<board> and their board is served by api.eu.lever.co, not api.lever.co:
give such a company "region": "eu". A link to jobs.eu.lever.co is recognised by itself when
the queue is checked for closed postings.

The first four adapters were smoke-tested against a live public board on 2026-12-13. The Lever
EU path (list a board, check an open and a closed link) was smoke-tested against one live public
EU-hosted board on the same day. Personio (its documented XML feed of open positions) and
Teamtailor (its documented jobs feed: the address of the jobs page with ".rss") were
smoke-tested against live public boards on 2026-12-19.

Two systems were looked at and left out on purpose. SmartRecruiters documents a public posting
API, but the robots.txt of that API host asks every automated client except one named bot to
stay out. Recruitee's careers-site API still answers without a key, but Recruitee's
documentation says a token of the company's becomes mandatory in February 2027.
"""
import email.utils
import html as html_mod
import re
import unicodedata
import xml.etree.ElementTree as ET

import requests

HEADERS = {"User-Agent": "job-hunter/1.1 (personal job search tool)", "Accept": "application/json"}
TIMEOUT = 30
XML_HEADERS = {"User-Agent": HEADERS["User-Agent"], "Accept": "*/*"}
PREFIX = {"greenhouse": "gh", "lever": "lv", "ashby": "ab", "workable": "wk", "personio": "ps", "teamtailor": "tt"}
TEAMTAILOR_NS = {"tt": "https://teamtailor.com/locations"}
TEAMTAILOR_PAGE = 100  # the feed's own page size; larger boards are read page by page

URL_PATTERNS = [
    ("greenhouse", re.compile(r"greenhouse\.io/(?:embed/job_app\?for=)?([^/?#&]+)/jobs/(\d+)", re.I)),
    ("lever", re.compile(r"jobs\.(?:eu\.)?lever\.co/([^/?#]+)/([0-9a-f-]{20,})", re.I)),
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([^/?#]+)/([0-9a-f-]{20,})", re.I)),
    ("workable", re.compile(r"apply\.workable\.com/([^/?#]+)/j/([A-Za-z0-9]+)", re.I)),
    ("personio", re.compile(r"//([a-z0-9-]+)\.jobs\.personio\.(?:de|com)/job/(\d+)", re.I)),
    ("teamtailor", re.compile(r"//([a-z0-9-]+)\.teamtailor\.com/jobs/(\d+)", re.I)),
]
# A Teamtailor career site on the company's own domain cannot be recognised from the link alone.
# The job id the hunt writes as the link's label can: tt-<host>-<number>.
TEAMTAILOR_LABEL = re.compile(r"^tt-([a-z0-9.-]+)-(\d+)$", re.I)


class BoardRefused(Exception):
    """The career site asks not to be read for this purpose (see ai_input_refused)."""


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


def _get_bytes(url, session=None):
    """The raw body of a feed. Bytes, not text: the feeds are UTF-8 and do not always say so."""
    r = (session or requests).get(url, headers=XML_HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r.content


def _get_robots(base, session=None):
    """robots.txt of a career site as text, or "" when there is none or it cannot be read."""
    try:
        r = (session or requests).get(base + "/robots.txt", headers=XML_HEADERS, timeout=TIMEOUT)
        if r.status_code != 200:
            return ""
        return r.content.decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return ""


def ai_input_refused(robots_text):
    """True when a robots.txt says its content must not be given to AI models.

    The line looks like "Content-Signal: search=yes, ai-train=no, ai-input=no". The hunt hands
    postings to a model (the screening step, and the assistant that reads the digest), which is
    what "ai-input" names. No such line, or "ai-input=yes", means no objection was stated."""
    for line in (robots_text or "").splitlines():
        key, _, value = line.partition(":")
        if key.strip().lower() == "content-signal" and re.search(r"\bai-input\s*=\s*no\b", value, re.I):
            return True
    return False


def _check_site_allows(base, session=None):
    if ai_input_refused(_get_robots(base, session)):
        raise BoardRefused(f"the career site {base} asks in its robots.txt not to be used as input for AI "
                           "models (Content-Signal: ai-input=no), so it is not read; look at it by hand")


def _parse_xml(raw):
    """Parse a feed. A document type or entity declaration is refused: a job feed has neither."""
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    head = bytes(raw[:4096]).lower()
    if b"<!doctype" in head or b"<!entity" in head:
        raise ValueError("the feed declares a document type or entities; refusing to parse it")
    return ET.fromstring(raw)


def _clean_board(board, pattern, what):
    board = (board or "").strip()
    if not re.fullmatch(pattern, board):
        raise ValueError(f"{board!r} is not a valid {what}")
    return board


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
            # one separator between places, so that a comma only ever sits inside one place
            loc = " · ".join(([loc] if loc else []) + extra)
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


def personio_base(board):
    """Address of a Personio career site. The .de and .com addresses serve the same board."""
    return f"https://{_clean_board(board, r'[A-Za-z0-9-]+', 'Personio board').lower()}.jobs.personio.de"


def personio(board, name=None, session=None, language="en", check_site=True):
    """Open positions from the company's Personio XML feed (one request, texts included).

    `language` is the feed's language parameter (en, de, fr, es, nl, it, pt); a career site that
    has no such version answers in its default language."""
    base = personio_base(board)
    lang = _clean_board(language or "en", r"[A-Za-z]{2}", "feed language").lower()
    if check_site:
        _check_site_allows(base, session)
    root = _parse_xml(_get_bytes(f"{base}/xml?language={lang}", session))
    out = []
    for pos in root.iter("position"):
        pid = (pos.findtext("id") or "").strip()
        if not pid:
            continue
        offices = [(pos.findtext("office") or "").strip()]
        offices += [(o.text or "").strip() for o in pos.findall("additionalOffices/office")]
        parts = []
        for block in pos.findall("jobDescriptions/jobDescription"):
            head = (block.findtext("name") or "").strip()
            body = html_to_text(block.findtext("value") or "")
            if head or body:
                parts.append((head + "\n" + body).strip())
        out.append(_rec("personio", board.strip().lower(), name or (pos.findtext("subcompany") or "").strip() or None,
                        pid, pos.findtext("name"), " · ".join(dict.fromkeys(o for o in offices if o)),
                        f"{base}/job/{pid}?language={lang}", pos.findtext("createdAt"), "\n\n".join(parts)))
    return out


def teamtailor_base(board):
    """Address of a Teamtailor career site: <board>.teamtailor.com, or the company's own host
    when the board is given as a host name ("careers.example.com")."""
    board = _clean_board(board, r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*", "Teamtailor board").lower()
    return f"https://{board}" if "." in board else f"https://{board}.teamtailor.com"


def _teamtailor_location(item):
    places = []
    for loc in item.findall("tt:locations/tt:location", TEAMTAILOR_NS):
        city = (loc.findtext("tt:city", "", TEAMTAILOR_NS) or loc.findtext("tt:name", "", TEAMTAILOR_NS) or "").strip()
        country = (loc.findtext("tt:country", "", TEAMTAILOR_NS) or "").strip()
        place = ", ".join(x for x in (city, country) if x)
        if place and place not in places:
            places.append(place)
    where = " · ".join(places)
    mode = (item.findtext("remoteStatus") or "").strip().lower()
    if mode == "fully":
        where = (where + " (remote)") if where else "Remote"
    elif mode == "hybrid" and where:
        where += " (hybrid)"
    return where


def teamtailor(board, name=None, session=None, check_site=True):
    """Open jobs from the jobs feed of a Teamtailor career site (texts included).

    The feed is the address of the jobs page with ".rss". It gives 100 jobs per request, so most
    boards cost one request; larger ones are read page by page."""
    base = teamtailor_base(board)
    if check_site:
        _check_site_allows(base, session)
    key = board.strip().lower()
    out, seen_ids, offset, pages = [], set(), 0, 0
    while pages < 20:
        root = _parse_xml(_get_bytes(f"{base}/jobs.rss?per_page={TEAMTAILOR_PAGE}&offset={offset}", session))
        channel = root.find("channel")
        if channel is None:
            raise ValueError(f"{base}/jobs.rss is not a jobs feed")
        items = channel.findall("item")
        site_name = (channel.findtext("title") or "").strip() or None
        fresh = 0
        for item in items:
            link = (item.findtext("link") or "").strip()
            m = re.search(r"/jobs/(\d+)", link)
            if not m or m.group(1) in seen_ids:
                continue
            seen_ids.add(m.group(1))
            fresh += 1
            date = ""
            try:
                date = email.utils.parsedate_to_datetime(item.findtext("pubDate") or "").strftime("%Y-%m-%d")
            except (TypeError, ValueError):
                pass
            out.append(_rec("teamtailor", key, name or site_name, m.group(1), item.findtext("title"),
                            _teamtailor_location(item), link, date, html_to_text(item.findtext("description") or "")))
        pages += 1
        if len(items) < TEAMTAILOR_PAGE or not fresh:
            break
        offset += TEAMTAILOR_PAGE
    return out


ADAPTERS = {"greenhouse": greenhouse, "lever": lever, "ashby": ashby, "workable": workable,
            "personio": personio, "teamtailor": teamtailor}


def list_jobs(company, session=None):
    """All open jobs of one watchlist entry {"ats": ..., "board": ..., "name": ...}.
    A Lever entry may carry "region": "eu" for a board hosted at jobs.eu.lever.co; a Personio
    entry may carry "language" (default "en")."""
    ats = (company.get("ats") or "").lower()
    if ats not in ADAPTERS:
        raise ValueError(f"unknown ats {ats!r}; use one of {sorted(ADAPTERS)}")
    if ats == "lever":
        return lever(company["board"], company.get("name"), session, region=company.get("region"))
    if ats == "personio":
        return personio(company["board"], company.get("name"), session, language=company.get("language") or "en")
    return ADAPTERS[ats](company["board"], company.get("name"), session)


def needs_detail(rec):
    return rec.get("source") == "workable" and not rec.get("description")


def fetch_detail(rec, session=None):
    return workable_detail(rec, session) if rec.get("source") == "workable" else rec


def parse_url(url, label=None):
    """(ats, board, ext_id) for a posting URL of a supported ATS, else None.

    `label` is the text of the link in the queue (the job id the hunt wrote). It is only needed
    for a Teamtailor career site on the company's own domain, whose links name no vendor."""
    for ats, pat in URL_PATTERNS:
        m = pat.search(url or "")
        if m:
            return ats, m.group(1), m.group(2)
    m = TEAMTAILOR_LABEL.match((label or "").strip())
    if m and re.search(r"//%s/jobs/%s(?!\d)" % (re.escape(m.group(1)), m.group(2)), url or "", re.I):
        return "teamtailor", m.group(1).lower(), m.group(2)
    return None


def check_open(url, session=None, _cache={}, label=None):
    """'open', 'closed' or 'unknown': a posting is closed when its id is no longer on the board."""
    parsed = parse_url(url, label)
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


# --------------------------------------------------------------------------- #
# probing: which system, if any, publishes a company's board
# --------------------------------------------------------------------------- #
PROBE_ORDER = ("greenhouse", "lever", "ashby", "workable", "personio", "teamtailor")


def slug_guesses(name):
    """Board names worth trying for a company name: "Example Company" gives examplecompany and
    example-company. Accents are dropped; a careers host such as "careers.example.com" is kept."""
    name = (name or "").strip()
    if re.fullmatch(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", name):
        return [name.lower()]
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    words = re.findall(r"[a-z0-9]+", plain.lower())
    out = []
    for guess in ("".join(words), "-".join(words)):
        if guess and guess not in out:
            out.append(guess)
    return out


def board_name(ats, board, session=None):
    """The company name a board gives for itself, or None. Only Greenhouse needs a request for
    it; Personio and Teamtailor carry the name in their feed, and it arrives with the jobs."""
    if ats != "greenhouse":
        return None
    try:
        return (_get(f"https://boards-api.greenhouse.io/v1/boards/{board}", session).get("name") or "").strip() or None
    except Exception:  # noqa: BLE001
        return None


def _not_found(exc):
    return getattr(getattr(exc, "response", None), "status_code", None) in (400, 404, 410)


def probe(board, session=None, systems=PROBE_ORDER, pause=None):
    """Try one board name on the supported systems. Returns a list of results, one per system
    that did more than say "no such board":

        {"ats", "board", "entry", "board_name", "jobs"}      the board exists; jobs may be empty
        {"ats", "board", "refused": "<why>"}                 the career site asks not to be read
        {"ats", "board", "error": "<what>"}                  the request failed for another reason

    "entry" is the watchlist entry, ready for sources.ats.companies (without a display name).
    A host name ("careers.example.com") can only be a Teamtailor career site, so only that is
    tried. `pause` is called between requests (the hunt passes a short sleep)."""
    board = (board or "").strip()
    is_host = "." in board
    out = []
    for ats in systems:
        if ats not in ADAPTERS or (is_host and ats != "teamtailor"):
            continue
        if not is_host and not re.fullmatch(r"[A-Za-z0-9-]+", board):
            continue
        tries = [(None, {})] if ats != "lever" else [(None, {}), ("eu", {"region": "eu"})]
        for region, extra in tries:
            if pause:
                pause()
            entry = dict({"ats": ats, "board": board}, **extra)
            try:
                jobs = list_jobs(entry, session)
            except BoardRefused as e:
                out.append({"ats": ats, "board": board, "refused": str(e)})
                break
            except Exception as e:  # noqa: BLE001
                if not _not_found(e):
                    out.append({"ats": ats, "board": board, "error": f"{type(e).__name__}: {e}"[:200]})
                continue
            own = board_name(ats, board, session)
            if not own and ats in ("personio", "teamtailor") and jobs:
                own = jobs[0].get("company") if jobs[0].get("company") != board else None
            out.append({"ats": ats, "board": board, "entry": entry, "board_name": own, "jobs": jobs})
            break
    return out
