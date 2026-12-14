"""LinkedIn source: public guest search and guest job-posting pages. No login, no cookies.

OPT-IN. Automated access to LinkedIn is against LinkedIn's User Agreement even for public
pages. This source is disabled unless `sources.linkedin.enabled` is true in hunt-config.json.
If you enable it, you do so for personal, low-volume use and at your own risk: keep the
delays, never run two instances, never raise the page counts to scrape in bulk.
"""
import random
import re
import time

import requests
from bs4 import BeautifulSoup

import linkedin_jd_scraper as lj

SEARCH_ENDPOINT = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    "Accept-Language": "en-US,en;q=0.9",
}
CLOSED_RE = re.compile(r"No longer accepting applications|closed-job", re.I)
# The public page never prints "Not currently accepting applications" (a posting the employer has
# paused or whose responses are managed off LinkedIn). What it does do is drop the apply button.
APPLY_BUTTON_RE = re.compile(r"top-card-layout__cta--primary|apply-link-offsite|apply-link-onsite", re.I)
JOB_URL_RE = re.compile(r"linkedin\.com/(?:comm/)?jobs/view/(?:[^/?#]*-)?(\d{6,})", re.I)

TOS_WARNING = (
    "LinkedIn source enabled. Automated access is against LinkedIn's User Agreement, even for "
    "public pages. Personal, low-volume use only, at your own risk; keep the configured delays."
)


def job_url(job_id):
    return f"https://www.linkedin.com/jobs/view/{job_id}/"


def parse_cards(page_html):
    """Parse one page of guest search results into cards."""
    soup = BeautifulSoup(page_html, "html.parser")
    out = []
    for li in soup.select("li"):
        ent = li.select_one("[data-entity-urn]")
        if not ent:
            continue
        jid = ent["data-entity-urn"].split(":")[-1]
        if not jid.isdigit():
            continue
        t = li.select_one(".base-search-card__title")
        c = li.select_one(".base-search-card__subtitle")
        loc = li.select_one(".job-search-card__location")
        d = li.select_one("time")
        out.append({
            "job_id": jid,
            "title": t.get_text(" ", strip=True) if t else "",
            "company": c.get_text(" ", strip=True) if c else "",
            "location": loc.get_text(" ", strip=True) if loc else "",
            "date": d.get("datetime", "") if d else "",
            "url": job_url(jid),
            "source": "linkedin",
        })
    return out


def search(cfg, session, log):
    """Every keyword x location, postings from the last cfg['hours'] hours.

    Returns (found, stats): found maps job_id -> card, stats is a list of
    (category, keyword, location, cards_seen).
    """
    found = {}
    stats = []
    seconds = int(cfg["hours"]) * 3600
    pairs = [(cat, kw, loc) for cat, kws in cfg.get("keywords", {}).items()
             for kw in kws for loc in cfg.get("locations", [])]
    pairs += [(e.get("category", "C_extra"), e["keyword"], e["location"]) for e in cfg.get("extra_searches", [])]
    for cat, kw, loc in pairs:
        n = 0
        for page in range(cfg["max_pages_per_search"]):
            params = {"keywords": kw, "location": loc, "f_TPR": f"r{seconds}", "start": page * 10}
            cards = None
            for attempt in range(4):
                try:
                    r = session.get(SEARCH_ENDPOINT, params=params, headers=HEADERS, timeout=30)
                except requests.RequestException as e:
                    log(f"    search error {e}; retry")
                    time.sleep(10 * (attempt + 1))
                    continue
                if r.status_code == 200:
                    cards = parse_cards(r.text)
                    break
                if r.status_code == 400 and page > 0:
                    cards = []
                    break
                if r.status_code in (429, 500, 502, 503):
                    wait = 20 * (attempt + 1) + random.uniform(0, 5)
                    log(f"    HTTP {r.status_code} on search, backing off {wait:.0f}s")
                    time.sleep(wait)
                    continue
                log(f"    HTTP {r.status_code} on search {kw!r} {loc!r}")
                cards = []
                break
            if cards is None:
                cards = []
            for c in cards:
                c.setdefault("hits", [])
                if c["job_id"] in found:
                    found[c["job_id"]]["hits"].append(f"{cat}:{kw}@{loc}")
                else:
                    c["hits"] = [f"{cat}:{kw}@{loc}"]
                    c["category"] = cat
                    found[c["job_id"]] = c
            n += len(cards)
            time.sleep(cfg["search_delay"] + random.uniform(0, 1.5))
            if len(cards) < 10:
                break
        stats.append((cat, kw, loc, n))
        log(f"  search {kw!r} @ {loc!r}: {n} cards")
    return found, stats


def fetch_detail(job_id, session):
    """Full posting as a record (title, company, location, description, ...). Raises on HTTP errors."""
    return lj.parse_job(lj.fetch(job_id, session))


def id_from_url(url):
    m = JOB_URL_RE.search(url or "")
    return m.group(1) if m else None


def is_closed_page(page_html):
    return bool(CLOSED_RE.search(page_html or ""))


def check_open(job_id, session):
    """'open', 'closed' or 'unknown' for one posting. A page without an apply button counts as
    closed: that is how a paused posting ("Not currently accepting applications") looks when logged
    out. An open card does not prove that the employer's own portal still accepts applications."""
    try:
        page = lj.fetch(job_id, session, retries=3)
    except Exception as e:  # noqa: BLE001
        return "closed" if "404" in str(e) else "unknown"
    if is_closed_page(page):
        return "closed"
    if len(page) <= 2000:
        return "unknown"
    return "open" if APPLY_BUTTON_RE.search(page) else "closed"
