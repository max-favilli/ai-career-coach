#!/usr/bin/env python3
"""
job_hunter.py — daily job discovery for the career-coach workspace.

Pipeline (run from the workspace root, or anywhere: paths are resolved from this file):
  1. search   every enabled source in hunt-config.json:
                - company career sites (Greenhouse, Lever, Ashby, Workable, Personio and
                  Teamtailor public job lists), the default: a watchlist of companies you choose;
                - LinkedIn guest search, opt-in (see sources/linkedin.py for the warning).
  2. dedupe   against hunt/seen.json, scraper/out/jobs.csv, scraper/screening-log.md,
              jd-log.md (company+title) and earlier hunt days. A new id whose company and
              title are already known is recorded in seen.json as a duplicate, not screened.
  3. title    cheap regex filters on the title (no network).
  4. fetch    full posting where the source did not already deliver it.
  5. filters  rule filters from the config: posting language, required languages,
              location rules, keyword skips, stated salary under your floor.
  6. screen   (with --screen, or "screen_enabled": true in the config) survivors go to
              `claude -p` with screening-criteria.md + hunt/profile.md; verdict strong / look /
              skip with one line each.
  7. output   scraper/digest/YYYY-MM-DD.md (strong + look), scraper/hunt/YYYY-MM-DD/<id>.md and
              <id>.json, postings dropped by a rule filter under hunt/YYYY-MM-DD/filtered/,
              a HUNT section appended to scraper/screening-log.md, hunt/seen.json updated,
              strong + look rows appended to the Inbox of the queue file (pipeline.md).

Usage:
  python -X utf8 scraper/job_hunter.py                 # search + filter; the model screen runs only if screen_enabled is true
  python -X utf8 scraper/job_hunter.py --screen        # full pipeline with the model screen, whatever the config says
  python -X utf8 scraper/job_hunter.py --no-screen     # never call the model, whatever the config says
  python -X utf8 scraper/job_hunter.py --hours 72      # wider window (first run / after a gap)
  python -X utf8 scraper/job_hunter.py --screen-only   # screen the saved postings of the last 7 days that have no verdict yet
  python -X utf8 scraper/job_hunter.py --dry-run       # re-run the filters over saved postings (kept and filtered), no network, no model
  python -X utf8 scraper/job_hunter.py --dry-run --days 7   # the same over the last 7 saved days, plus the title rules over seen.json
  python -X utf8 scraper/job_hunter.py --check-open    # are the postings in the queue still open? (--mark writes it back)
  python -X utf8 scraper/job_hunter.py --probe-boards "Example Company, Another Example"
                                                       # which career-site system publishes each company's jobs? (reads only)

Everything personal lives in files this script only reads and never writes: hunt-config.json
(searches, filters, floors), screening-criteria.md (your rules of judgement) and hunt/profile.md
(a digest of your career encyclopedia). Create them with the /hunt command. What the script has to
remember between runs (a used `hours_once`, the time of the last --check-open) goes to
hunt/state.json.

Never auto-applies. Never contacts anyone. Never edits existing files in place: logs are
append-only, written through a temp file and copied over. Everything that writes workspace
files (a run, --check-open --mark, the state file) holds hunt/hunt.lock while it does.
"""
import argparse
import csv
import datetime as dt
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import linkedin_jd_scraper as lj  # noqa: E402
from sources import ats as ats_src  # noqa: E402
from sources import linkedin as li_src  # noqa: E402

import requests  # noqa: E402



def set_workspace(scraper_dir, root=None):
    """Point every path the script reads or writes at one workspace.

    Called once at import for the real workspace (the folder this file lives in, and its parent).
    The tests call it with a temporary folder, so that they never touch real files."""
    global ROOT, CONFIG_PATH, HUNT_DIR, DIGEST_DIR, SEEN_PATH, LOG_PATH, LOCK_PATH, STATE_PATH
    global PROFILE_PATH, CRITERIA_PATH, SCREENING_LOG, JD_LOG, JOBS_CSV, JOBS_DIR
    ROOT = root or os.path.dirname(scraper_dir)
    CONFIG_PATH = os.path.join(scraper_dir, "hunt-config.json")
    HUNT_DIR = os.path.join(scraper_dir, "hunt")
    DIGEST_DIR = os.path.join(scraper_dir, "digest")
    SEEN_PATH = os.path.join(HUNT_DIR, "seen.json")
    LOG_PATH = os.path.join(HUNT_DIR, "run.log")
    LOCK_PATH = os.path.join(HUNT_DIR, "hunt.lock")
    STATE_PATH = os.path.join(HUNT_DIR, "state.json")
    PROFILE_PATH = os.path.join(HUNT_DIR, "profile.md")
    CRITERIA_PATH = os.path.join(ROOT, "screening-criteria.md")
    SCREENING_LOG = os.path.join(scraper_dir, "screening-log.md")
    JD_LOG = os.path.join(ROOT, "jd-log.md")
    JOBS_CSV = os.path.join(scraper_dir, "out", "jobs.csv")
    JOBS_DIR = os.path.join(scraper_dir, "out", "jobs")


set_workspace(HERE, ROOT)

DEFAULTS = {
    "hours": 48,
    "hours_once": 0,               # a wider window for one run; 0 = off (see take_hours_once)
    "max_pages_per_search": 3,
    "search_delay": 15.0,
    "detail_delay": 5.0,
    "max_detail_fetches": 150,
    "screen_enabled": False,       # --screen turns it on for one run, --no-screen turns it off
    "screen_batch_size": 12,
    "max_screen_per_run": 40,      # key absent = 40; null or 0 in the config = no cap
    "screen_model": "",            # empty = the Claude CLI's default model
    "claude_path": "",             # empty = found on PATH
    "retention_days": 30,          # hunt/<day>/filtered/ folders older than this are removed; null or 0 = keep
    "seen_retention_days": None,   # null = keep every entry of seen.json; see prune_seen()
    "keywords": {},
    "locations": [],
    "extra_searches": [],
    "title_require": "",
    "title_domain_require": "",
    "title_skip": [],
    "languages": {},
    "location_rules": [],
    "keyword_skips": [],
    "salary_floor": {},
    "sources": {"linkedin": {"enabled": False}, "ats": {"companies": []}},
    "queue_file": "pipeline.md",
    "queue_inbox_heading": "### Inbox from the hunt",
}

# Filter reasons that were renamed. Entries written to seen.json by earlier versions keep the
# old names; anything that reads a reason goes through canonical_reason() and accepts both.
REASON_ALIASES = {"title-not-leadership": "title-level", "title-not-tech": "title-field"}
SCREEN_ONLY_DAYS = 7  # --screen-only looks this many days back for saved, unscreened postings
MAX_DRY_RUN_DAYS = 30  # upper limit of --dry-run --days
VERDICTS = ("strong", "look", "skip")  # what the model may answer; anything else counts as unscreened
TITLE_REASONS = ("title-level", "title-field", "title-skip")  # reasons that mean "dropped on the title"
PRUNABLE_STATUSES = ("filtered", "duplicate", "expired")  # the only seen.json entries seen_retention_days removes

# --------------------------------------------------------------------------- #
# language tables
# --------------------------------------------------------------------------- #
# Small stop-word lists: enough to tell which language a posting is written in.
# "letters" is the tokeniser alphabet for that language.
LANGS = {
    "en": {"name": "english", "letters": "a-z", "words": {
        "the", "and", "with", "for", "you", "we", "our", "is", "are", "to", "of", "in", "that",
        "this", "will", "team", "experience", "role", "your", "as", "on", "be", "or", "an", "at"}},
    "de": {"name": "german", "letters": "a-zäöüß", "words": {
        "und", "der", "die", "das", "mit", "für", "sie", "wir", "ist", "nicht", "eine", "ein",
        "auf", "von", "zu", "im", "den", "dem", "sind", "werden", "oder", "als", "bei", "auch",
        "unsere", "unser", "ihre", "erfahrung", "kenntnisse", "sowie", "über", "bereich", "aufgaben"}},
    "fr": {"name": "french", "letters": "a-zàâäçéèêëîïôöùûüÿœæ", "words": {
        "et", "les", "des", "du", "une", "pour", "avec", "vous", "nous", "est", "sont", "dans",
        "sur", "aux", "qui", "notre", "votre", "vos", "nos", "ou", "par", "être", "expérience",
        "équipe", "poste", "profil", "missions", "ainsi", "au", "ce", "cette", "ses", "leur"}},
    "nl": {"name": "dutch", "letters": "a-zàáèéëïöüĳ", "words": {
        "het", "een", "van", "voor", "met", "je", "jij", "wij", "ons", "onze", "zijn", "op",
        "dat", "bij", "ook", "naar", "aan", "om", "ervaring", "binnen", "functie", "werken",
        "jouw", "wat", "niet", "door", "wordt", "deze", "kunt", "heb", "hebt", "onder"}},
    "it": {"name": "italian", "letters": "a-zàèéìíîòóùú", "words": {
        "il", "di", "del", "della", "dei", "delle", "una", "per", "con", "che", "non", "sono",
        "nel", "nella", "alla", "da", "gli", "lo", "come", "anche", "esperienza", "nostro",
        "nostra", "ruolo", "dell", "sul", "sulla", "più", "ed", "degli", "agli", "si"}},
    "es": {"name": "spanish", "letters": "a-záéíñóúü", "words": {
        "el", "los", "las", "del", "una", "para", "con", "que", "es", "son", "por", "se",
        "como", "más", "nuestro", "nuestra", "experiencia", "equipo", "puesto", "empresa",
        "tu", "sus", "su", "nuestros", "sobre", "desde", "trabajo", "también", "muy", "al"}},
}
LANG_CODE = {v["name"]: k for k, v in LANGS.items()}
# How a posting says, in that language itself, that the language is required.
NATIVE_REQUIRED = {
    "german": ["deutschkenntnisse", "verhandlungssicher", "fließend(es)? deutsch"],
    "french": ["français courant", "maîtrise du français", "francophone"],
    "dutch": ["vloeiend nederlands", "beheersing van de nederlandse taal", "nederlandstalig"],
    "italian": ["ottima conoscenza dell'italiano", "madrelingua italiana"],
    "spanish": ["español nativo", "dominio del español", "castellano nativo"],
}
SALARY_WORDS = re.compile(r"salary|salaries|gehalt|compensation|package|per annum|p\.a\.|/\s?year|annual|base pay|"
                          r"base of|remuneration|ral\b|brutto|gross|pay range|stipendio|rémunération|salaire|"
                          r"fixed|fixe|bonus", re.I)
CURRENCY_SYMBOLS = {
    "EUR": r"€|eur\b|euro[s]?\b",
    "GBP": r"£|gbp\b",
    "USD": r"\$|usd\b",
    "CHF": r"chf\b",
}
_MONEY_RE = {}
_HAVE_LOCK = False


# --------------------------------------------------------------------------- #
# utils
# --------------------------------------------------------------------------- #
def log(msg):
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line, flush=True)
    os.makedirs(HUNT_DIR, exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    touch_lock()


def rd(p, default=""):
    if not os.path.exists(p):
        return default
    with open(p, "r", encoding="utf-8-sig", newline="") as fh:
        return fh.read()


def wr(p, text):
    """Write through a temp file then copy over (never leaves a half-written file)."""
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    shutil.copyfile(tmp, p)
    os.remove(tmp)


def append(p, text):
    cur = rd(p)
    nl = "\r\n" if "\r\n" in cur else "\n"
    if cur and not cur.endswith("\n"):
        cur += nl
    wr(p, cur + text.replace("\r\n", "\n").replace("\n", nl))


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def plural(n, one, many=None):
    """The count with the right form of the noun: "1 posting", "2 postings", "0 postings"."""
    return f"{n} {one if n == 1 else (many or one + 's')}"


def pick(n, one, many):
    """The word that agrees with the count: pick(1, "was", "were") is "was"."""
    return one if n == 1 else many


def _strip_comments(o):
    """Drop "_comment" style keys so the example config can document itself."""
    if isinstance(o, dict):
        return {k: _strip_comments(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, list):
        return [_strip_comments(v) for v in o]
    return o


def apply_defaults(raw):
    cfg = dict(DEFAULTS)
    cfg.update(_strip_comments(raw))
    src = {"linkedin": {"enabled": False}, "ats": {"companies": []}}
    for k, v in (cfg.get("sources") or {}).items():
        src[k] = dict(src.get(k, {}), **(v or {}))
    cfg["sources"] = src
    return cfg


def load_raw_config():
    t = rd(CONFIG_PATH)
    if not t:
        sys.exit("No scraper/hunt-config.json. Run /hunt to create it "
                 "(or copy scraper/hunt-config.example.json and edit it).")
    return json.loads(t)


def load_config():
    return apply_defaults(load_raw_config())


def load_seen():
    t = rd(SEEN_PATH)
    return json.loads(t) if t else {}


def save_seen(seen):
    wr(SEEN_PATH, json.dumps(seen, ensure_ascii=False, indent=1))


def canonical_reason(reason):
    """The current name of a filter reason. Accepts the names older runs wrote to seen.json."""
    head, sep, tail = (reason or "").partition(":")
    return REASON_ALIASES.get(head, head) + sep + tail


def load_state():
    """hunt/state.json: the few facts the script has to remember between runs
    (a used `hours_once`, the time of the last --check-open). An unreadable file counts as empty."""
    t = rd(STATE_PATH)
    try:
        state = json.loads(t) if t else {}
    except ValueError:
        state = {}
    return state if isinstance(state, dict) else {}


def update_state(**values):
    """Set keys in hunt/state.json (read, change, write through a temp file then copy)."""
    state = load_state()
    state.update(values)
    wr(STATE_PATH, json.dumps(state, ensure_ascii=False, indent=1))
    return state


def take_hours_once(raw):
    """`hours_once` in the config: a wider look-back window for one run. Returns the hours to use
    for this run, or None.

    The config file is never written. The use is recorded in hunt/state.json with the value and
    the config file's modification time, so the same saved file does not trigger it twice. Saving
    the config again while the key is still in it arms it again."""
    try:
        once = int(raw.get("hours_once") or 0)
    except (TypeError, ValueError):
        return None
    if once <= 0:
        return None
    try:
        saved = int(os.path.getmtime(CONFIG_PATH) * 1000)
    except OSError:
        saved = None
    used = load_state().get("hours_once_used") or {}
    if used.get("value") == once and used.get("config_saved") == saved:
        return None
    update_state(hours_once_used={"value": once, "config_saved": saved,
                                  "used": f"{dt.datetime.now():%Y-%m-%d %H:%M}"})
    return once


def want_screen(args, cfg):
    """The model screen runs when --screen (or --screen-only) is passed or `screen_enabled` is
    true in the config. --no-screen always turns it off."""
    if getattr(args, "no_screen", False):
        return False
    return bool(getattr(args, "screen", False) or getattr(args, "screen_only", False)
                or cfg.get("screen_enabled"))


def screen_cap(cfg):
    """`max_screen_per_run` as a number, or None for no cap. A config without the key gets the
    default of 40 (see DEFAULTS); an explicit null or 0 means no cap."""
    try:
        cap = int(cfg.get("max_screen_per_run") or 0)
    except (TypeError, ValueError):
        cap = 0
    return cap if cap > 0 else None


# --------------------------------------------------------------------------- #
# lock: never two instances (both would write hunt/seen.json)
# --------------------------------------------------------------------------- #
LOCK_STALE_MINUTES = 90


def touch_lock():
    if _HAVE_LOCK:
        try:
            os.utime(LOCK_PATH, None)
        except OSError:
            pass


def lock_is_busy():
    """True when another process holds a fresh lock: a hunt, or --check-open --mark."""
    if _HAVE_LOCK or not os.path.exists(LOCK_PATH):
        return False
    try:
        return (time.time() - os.path.getmtime(LOCK_PATH)) / 60 < LOCK_STALE_MINUTES
    except OSError:
        return False


def acquire_lock(force=False, what="hunt"):
    """Create hunt/hunt.lock. Every command that writes workspace files takes it: a run,
    --check-open --mark, and the write of hunt/state.json. The holder refreshes its timestamp with
    every log line and every fetch; a lock untouched for LOCK_STALE_MINUTES is a crashed run and is
    taken over."""
    global _HAVE_LOCK
    os.makedirs(HUNT_DIR, exist_ok=True)
    if os.path.exists(LOCK_PATH) and not force:
        age = (time.time() - os.path.getmtime(LOCK_PATH)) / 60
        if age < LOCK_STALE_MINUTES:
            return False
    with open(LOCK_PATH, "w", encoding="utf-8") as fh:
        fh.write(f"pid {os.getpid()} started {dt.datetime.now():%Y-%m-%d %H:%M:%S} ({what})\n")
    _HAVE_LOCK = True
    return True


def release_lock():
    global _HAVE_LOCK
    if _HAVE_LOCK:
        try:
            os.remove(LOCK_PATH)
        except OSError:
            pass
    _HAVE_LOCK = False


# --------------------------------------------------------------------------- #
# retention: what a run clears away before it starts
# --------------------------------------------------------------------------- #
def _days_setting(cfg, key):
    """A whole number of days from the config, or 0 when the key is null, 0, absent or nonsense."""
    try:
        return max(0, int(cfg.get(key) or 0))
    except (TypeError, ValueError):
        return 0


def _saved_days():
    """The hunt/<YYYY-MM-DD>/ folders, oldest first."""
    return sorted(d for d in (os.listdir(HUNT_DIR) if os.path.isdir(HUNT_DIR) else [])
                  if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and os.path.isdir(os.path.join(HUNT_DIR, d)))


def prune_filtered_folders(cfg, today=None):
    """Remove hunt/<day>/filtered/ folders older than `retention_days` (default 30; null or 0 keeps
    them all). Only those folders: the kept postings of the day, seen.json and everything else
    stay. Returns the number of folders removed."""
    keep = _days_setting(cfg, "retention_days")
    if not keep:
        return 0
    cutoff = f"{(today or dt.date.today()) - dt.timedelta(days=keep):%Y-%m-%d}"
    removed = 0
    for d in _saved_days():
        folder = os.path.join(HUNT_DIR, d, "filtered")
        if d < cutoff and os.path.isdir(folder) and not os.path.islink(folder):
            shutil.rmtree(folder, ignore_errors=True)
            removed += not os.path.exists(folder)
    return removed


def prune_seen(seen, cfg, today=None):
    """Drop entries of seen.json older than `seen_retention_days` (default null: keep everything).

    Only entries with status filtered, duplicate or expired are dropped. A candidate, a screened or
    a pending posting is never dropped, whatever its age, and neither is an entry with any other
    status or without a day. A dropped posting that is still listed somewhere counts as new again.
    Changes `seen` in place and returns the number of entries removed."""
    keep = _days_setting(cfg, "seen_retention_days")
    if not keep:
        return 0
    cutoff = f"{(today or dt.date.today()) - dt.timedelta(days=keep):%Y-%m-%d}"
    old = [jid for jid, v in seen.items()
           if v.get("status") in PRUNABLE_STATUSES and v.get("day") and v["day"] < cutoff]
    for jid in old:
        del seen[jid]
    return len(old)


# --------------------------------------------------------------------------- #
# 2. dedupe
# --------------------------------------------------------------------------- #
def known_ids_and_keys(seen):
    """(ids, keys): every posting id on record, and every (company, title) pair on record mapped
    to where it was first seen (a job id, or the name of the file that holds it)."""
    ids = set(seen.keys())
    keys = {}
    for jid, v in seen.items():
        if v.get("company") and v.get("title"):
            if v.get("status") in ("filtered", "duplicate") and v.get("location"):
                # a posting a filter dropped only stands for its own location (see
                # filtered_location_keys): the same title in another city may pass the rules
                continue
            # a duplicate points at the posting it duplicates, never at another duplicate
            keys.setdefault((norm(v["company"]), norm(v["title"])), v.get("duplicate_of") or jid)
    ids |= set(re.findall(r"\b(\d{10})\b", rd(SCREENING_LOG)))
    if os.path.isdir(JOBS_DIR):
        for fn in os.listdir(JOBS_DIR):
            if fn.endswith(".md") and fn[:-3].isdigit():
                ids.add(fn[:-3])
    for d in os.listdir(HUNT_DIR) if os.path.isdir(HUNT_DIR) else []:
        sub = os.path.join(HUNT_DIR, d)
        if os.path.isdir(sub):
            for fn in os.listdir(sub):
                if fn.endswith(".md"):
                    ids.add(fn[:-3])
    csv_text = rd(JOBS_CSV)
    if csv_text:
        for row in csv.DictReader(csv_text.splitlines()):
            if row.get("job_id"):
                ids.add(row["job_id"])
            if row.get("company") and row.get("title"):
                keys.setdefault((norm(row["company"]), norm(row["title"])),
                                row.get("job_id") or "scraper/out/jobs.csv")
    for line in rd(JD_LOG).splitlines():
        if line.startswith("| 20"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 3:
                keys.setdefault((norm(cells[1].split("(")[0]), norm(cells[2].split("—")[0])), "jd-log.md")
    return ids, keys


def filtered_location_keys(seen):
    """(company, title, location) of every posting a filter dropped, mapped to its id.

    A filtered posting must not hide the same title in another place: a location rule or a
    language rule may drop the posting for one country and keep the one for another. So a
    filtered entry only blocks a new id with the same company, title AND location. Entries
    recorded before locations were stored have none and keep blocking on company and title."""
    out = {}
    for jid, v in seen.items():
        if v.get("status") == "filtered" and v.get("company") and v.get("title") and v.get("location"):
            out.setdefault((norm(v["company"]), norm(v["title"]), norm(v["location"])), jid)
    return out


# --------------------------------------------------------------------------- #
# 3 + 5. filters
# --------------------------------------------------------------------------- #
def title_filter(card, cfg):
    t = card["title"].lower()
    if cfg.get("title_require") and not re.search(cfg["title_require"], t, re.I):
        return "title-level"
    if cfg.get("title_domain_require") and not re.search(cfg["title_domain_require"], t, re.I):
        return "title-field"
    for pat in cfg.get("title_skip", []):
        if re.search(pat, t, re.I):
            return "title-skip:" + pat[:30]
    return None


def _lang_counts(text, code):
    """(hits in that language's stop words, hits in English stop words, tokens) with its tokeniser."""
    words = re.findall(f"[{LANGS[code]['letters']}]+", text.lower())
    return (sum(w in LANGS[code]["words"] for w in words),
            sum(w in LANGS["en"]["words"] for w in words), len(words))


def _distinct_hits(text, code):
    """Hits on the words only this language's list contains (used to tell languages apart)."""
    others = set().union(*(v["words"] for k, v in LANGS.items() if k != code))
    own = LANGS[code]["words"] - others
    return sum(w in own for w in re.findall(f"[{LANGS[code]['letters']}]+", text.lower()))


def posting_in_language(text, code):
    """True when the posting is written in language `code` rather than in English.

    Long enough text, more stop words of that language than English ones, and no other
    known language fitting the text better (so an Italian posting is not taken for French).
    """
    if code not in LANGS or code == "en":
        return False
    hits, en, n = _lang_counts(text, code)
    if n < 60 or not (hits > 0 and hits / (hits + en) > 0.5):
        return False
    mine = _distinct_hits(text, code)
    return not any(_distinct_hits(text, other) > mine for other in LANGS if other not in (code, "en"))


def required_language_re(name, extra_phrases=None):
    """Regex for "this language is required": 'fluent German', 'German (C1)', native-language
    phrases; 'German is a plus / an advantage / nice to have' does not count."""
    n = re.escape(name.lower())
    pat = (r"(fluent|fluency|native|business[- ]fluent|professional|excellent|very good|strong|good|c1|c2|advanced)"
           r"\s+(level\s+)?(of\s+|in\s+)?(spoken\s+|written\s+)?(and\s+written\s+)?" + n +
           r"(?![^.;\n]{0,60}(plus|advantage|nice|bonus|preferred|desirable|appreciated|asset|beneficial|welcome))"
           r"|" + n + r"\s*(\(|at\s+|language\s+)?(c1|c2|native|fluent|business|professional|mandatory|required|is a must)")
    phrases = list(NATIVE_REQUIRED.get(name.lower(), [])) + list(extra_phrases or [])
    if phrases:
        pat += "|" + "|".join(phrases)
    return re.compile(pat, re.I)


def money_re(currency):
    cur = currency.upper()
    if cur not in _MONEY_RE:
        sym = CURRENCY_SYMBOLS.get(cur) or re.escape(cur.lower()) + r"\b"
        _MONEY_RE[cur] = re.compile(
            r"(" + sym + r")\s?(\d{2,3})(?:[.,](\d{3}))?\s?(k\b)?|(\d{2,3})(?:[.,](\d{3}))?\s?(k\b)?\s?(" + sym + r")",
            re.I)
    return _MONEY_RE[cur]


def stated_amounts(text, currency="EUR", need_salary_word=True, lo=30000, hi=400000):
    """Annual amounts stated in `currency`. "120k", "120.000" and a bare "120" all read as 120000."""
    vals = []
    for m in money_re(currency).finditer(text):
        if need_salary_word:
            ctx = text[max(0, m.start() - 120): m.end() + 120]
            if not SALARY_WORDS.search(ctx):
                continue
        g = m.groups()
        whole, thou = (g[1], g[2]) if g[1] else (g[4], g[5])
        try:
            v = int(whole) * 1000 + (int(thou) if thou else 0)
        except (TypeError, ValueError):
            continue
        if lo <= v <= hi:
            vals.append(v)
    return vals


def stated_max(text, currency="EUR"):
    """Highest stated annual amount, counting only amounts near a salary word."""
    vals = stated_amounts(text, currency)
    return max(vals) if vals else None


# --- location rules: one place or several ---------------------------------- #
# A posting can be open in several places: "Lisbon; Berlin; London", "Madrid · Dublin", "Spain,
# Ireland, United Kingdom". A location rule normally fires when its pattern is found anywhere in
# that text. With "only_if_all_locations_match": true it fires only when every place named is one
# the rule is about, so a posting that can also be done elsewhere is kept.
PLACE_SEPARATORS = re.compile(r"\s*(?:[;·•|\n]|/)\s*")
WORK_MODE_WORDS = r"(?:fully |100% )?(?:remote|hybrid|on-?site|in-?office|flexible|home ?office|work from home|wfh|anywhere)"
WORK_MODE_ONLY = re.compile(rf"^(?:[\s\-–:,()]*{WORK_MODE_WORDS}[\s\-–:,()]*)+$", re.I)
WORK_MODE_PREFIX = re.compile(rf"^{WORK_MODE_WORDS}\s*(?:[-–:]|\bin\b)?\s*", re.I)
WORK_MODE_SUFFIX = re.compile(rf"\s*\(\s*{WORK_MODE_WORDS}\s*\)\s*$", re.I)
# Country names as they appear in job locations (English, lower case). Used for one thing only: to
# see that "Spain, Ireland, United Kingdom" is a list of places and not one address. Names that are
# also a region of another country (Georgia, Jersey) are left out on purpose.
COUNTRY_NAMES = frozenset("""
albania|algeria|andorra|argentina|armenia|australia|austria|azerbaijan|bahrain|bangladesh|belarus|belgium|
bolivia|bosnia and herzegovina|bosnia & herzegovina|bosnia|brazil|bulgaria|cambodia|cameroon|canada|chile|china|
colombia|costa rica|croatia|cyprus|czech republic|czechia|denmark|dominican republic|ecuador|egypt|estonia|ethiopia|
finland|france|germany|ghana|great britain|greece|guatemala|hong kong|hungary|iceland|india|indonesia|iran|iraq|
ireland|israel|italy|ivory coast|japan|jordan|kazakhstan|kenya|kosovo|kuwait|latvia|lebanon|liechtenstein|lithuania|
luxembourg|malaysia|malta|mexico|moldova|monaco|montenegro|morocco|netherlands|the netherlands|new zealand|nigeria|
north macedonia|norway|oman|pakistan|panama|paraguay|peru|philippines|poland|portugal|qatar|romania|russia|
saudi arabia|senegal|serbia|singapore|slovakia|slovenia|south africa|south korea|korea|spain|sri lanka|sweden|
switzerland|taiwan|tanzania|thailand|tunisia|turkey|türkiye|uae|united arab emirates|uganda|uk|ukraine|
united kingdom|united states|united states of america|uruguay|us|usa|uzbekistan|venezuela|vietnam
""".replace("\n", "").split("|"))


def _place_name(part):
    """A location part without the words that say how the work is done: "Remote - UK" is "uk"."""
    part = WORK_MODE_SUFFIX.sub("", part.strip())
    return WORK_MODE_PREFIX.sub("", part).strip(" -–:,").lower()


def location_places(location):
    """The separate places a location text names.

    ';', '·', '|', '/' and line breaks always separate places. A comma usually sits inside one
    place ("Lyon, Auvergne-Rhône-Alpes, France"), so a comma-separated part is split only when it
    names two or more countries ("Spain, Ireland, United Kingdom"). Parts that only say how the
    work is done ("Remote", "Hybrid") name no place and are left out."""
    places = []
    for chunk in PLACE_SEPARATORS.split(location or ""):
        chunk = chunk.strip()
        if not chunk or WORK_MODE_ONLY.match(chunk):
            continue
        parts = [p.strip() for p in chunk.split(",") if p.strip()]
        countries = {_place_name(p) for p in parts} & COUNTRY_NAMES
        if len(countries) >= 2:
            places.extend(p for p in parts if not WORK_MODE_ONLY.match(p))
        else:
            places.append(chunk)
    return places


def location_rule_applies(rule, location):
    """Does a location rule concern this posting? By default: its pattern is found in the
    location. With "only_if_all_locations_match": every place the location names matches it."""
    if not re.search(rule["match"], location or "", re.I):
        return False
    if not rule.get("only_if_all_locations_match"):
        return True
    places = location_places(location)
    return all(re.search(rule["match"], p, re.I) for p in places) if places else True


def detail_filter(rec, cfg):
    """Rule filters on the full posting. Returns a reason string, or None to keep it."""
    desc = rec.get("description", "") or ""
    loc = (rec.get("location", "") or "").lower()
    title = (rec.get("title", "") or "")
    lang = cfg.get("languages") or {}
    exempt = any(s.lower() in loc for s in lang.get("exempt_locations", []))
    if not exempt:
        for code in lang.get("skip_postings_in", []):
            code = LANG_CODE.get(code.lower(), code.lower())
            if posting_in_language(desc, code):
                return f"{LANGS[code]['name']}-language-posting"
        for name in lang.get("skip_when_required", []):
            if required_language_re(name, (lang.get("required_phrases") or {}).get(name)).search(desc):
                return f"{name.lower()}-required"
    for rule in cfg.get("location_rules", []):
        if not location_rule_applies(rule, loc):
            continue
        ok = True
        if rule.get("require_salary_min"):
            amounts = stated_amounts(desc, rule.get("currency", "EUR"), need_salary_word=False, lo=0, hi=10 ** 9)
            ok = any(a >= rule["require_salary_min"] for a in amounts)
        if ok and rule.get("require_phrase"):
            ok = bool(re.search(rule["require_phrase"], desc, re.I))
        if not ok:
            return rule.get("reason", "location-rule")
    for rule in cfg.get("keyword_skips", []):
        in_title = rule.get("in_title") and re.search(rule["pattern"], title, re.I)
        n = rule.get("min_hits_in_text")
        in_text = n and len(re.findall(rule["pattern"], desc, re.I)) >= n
        if in_title or in_text:
            return rule.get("reason", "keyword-skip")
    floor_cfg = cfg.get("salary_floor") or {}
    if floor_cfg.get("default") or floor_cfg.get("by_country"):
        mx = stated_max(desc, floor_cfg.get("currency", "EUR"))
        if mx is not None:
            floor = floor_cfg.get("default", 0)
            for pat, amount in (floor_cfg.get("by_country") or {}).items():
                if re.search(pat, loc, re.I):
                    floor = amount
                    break
            if mx < floor:
                return f"salary-below-floor:{mx}"
    return None


# --------------------------------------------------------------------------- #
# 6. screen
# --------------------------------------------------------------------------- #
SCREEN_INSTRUCTIONS = """You are the screening step of a job-hunting pipeline for one candidate. Do not use any tools: everything you need is in this message. Read the candidate profile and the screening criteria, then judge each posting below.

For each posting return a verdict:
- "strong": run a full analysis; the shape, level, geography and content fit the criteria and light up what makes this candidate different.
- "look": borderline; worth the candidate's eyes, with the doubt stated.
- "skip": fails a rule or the shape is wrong; say which.

How to judge:
- The candidate's own rules are in the screening criteria: target roles, categories, floors, languages, exceptions, disqualifiers. Apply them as written; where they conflict with these general notes, the criteria win.
- Read the requirements block, not only the mandate. A title can promise one job while the requirements describe another.
- Stated requirements are wish-lists; a single missing nice-to-have is not a skip. An entire essential section the candidate cannot meet is.
- Attendance (on-site days, hybrid, relocation) is never a reason to skip on its own; mention it in the line.
- Stated salary under the candidate's floor is a skip; unstated salary is neutral.
- Never invent facts about the candidate or the company. Never recommend applying automatically.

Output: a JSON array only, no prose, no code fence. One object per posting, in the same order:
{"id": "<job_id>", "verdict": "strong|look|skip", "line": "<one sentence, max 40 words: the decisive reason, plus comp/attendance/language if stated>", "flags": ["<short tag>", ...]}
"""


def build_prompt(cands, cfg):
    parts = [SCREEN_INSTRUCTIONS, "\n\n# CANDIDATE PROFILE\n", rd(PROFILE_PATH),
             "\n\n# SCREENING CRITERIA\n", rd(CRITERIA_PATH), "\n\n# POSTINGS\n"]
    for c in cands:
        desc = (c.get("description") or "").strip()
        if len(desc) > 7000:
            desc = desc[:7000] + "\n[...truncated]"
        parts.append(
            f"\n---\nid: {c['job_id']}\ncategory: {c.get('category')}\ntitle: {c.get('title')}\n"
            f"company: {c.get('company')}\nlocation: {c.get('location')}\nposted: {c.get('posted')} "
            f"({c.get('date')})\nseniority: {c.get('seniority_level')} · {c.get('employment_type')} · "
            f"{c.get('industries')}\napplicants: {c.get('applicants')}\nurl: {c['url']}\n\n{desc}\n")
    return "".join(parts)


def run_claude(prompt, cfg):
    exe = cfg.get("claude_path") or shutil.which("claude") or "claude"
    cmd = [exe, "-p", "--output-format", "json", "--max-turns", "1", "--tools", ""]
    if cfg.get("screen_model"):
        cmd += ["--model", str(cfg["screen_model"])]
    log(f"  screening via {os.path.basename(exe)} ({len(prompt)} chars)")
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                       cwd=ROOT, timeout=900)
    if r.returncode != 0:
        raise RuntimeError(f"claude exit {r.returncode}: {r.stderr[:500]}")
    payload = json.loads(r.stdout)
    text = payload.get("result", "") if isinstance(payload, dict) else str(payload)
    cost = payload.get("total_cost_usd") if isinstance(payload, dict) else None
    text = re.sub(r"^```(json)?\s*|\s*```$", "", text.strip(), flags=re.S)
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        raise RuntimeError(f"no JSON array in model output: {text[:300]}")
    return json.loads(m.group(0)), cost


def screen(cands, cfg):
    """Send the candidates to the model in batches. Every candidate comes back with a verdict:
    strong, look or skip from the model, or "unscreened" when it was over the cap, when the model
    call failed, or when the model's answer left it out or used a word that is not a verdict.
    An unscreened posting stays a candidate in seen.json, so --screen-only picks it up."""
    verdicts = {}
    total_cost = 0.0
    cap = screen_cap(cfg)
    todo = cands
    if cap and len(cands) > cap:
        todo = cands[:cap]
        for c in cands[cap:]:
            verdicts[c["job_id"]] = {"verdict": "unscreened", "flags": [],
                                     "line": f"over the cap of {plural(cap, 'screened posting')} per run; "
                                             "run --screen-only to screen it, or raise max_screen_per_run"}
        log(f"  screening capped at {cap} of {plural(len(cands), 'posting')} (max_screen_per_run)")
    bs = int(cfg.get("screen_batch_size", 12))
    for i in range(0, len(todo), bs):
        chunk = todo[i:i + bs]
        try:
            arr, cost = run_claude(build_prompt(chunk, cfg), cfg)
            total_cost += cost or 0
            answered = {}
            for v in arr:
                answered[str(v.get("id"))] = {
                    "verdict": v.get("verdict", "look"),
                    "line": v.get("line", ""),
                    "flags": v.get("flags", []),
                }
            lost = 0
            for c in chunk:
                v = answered.get(c["job_id"])
                if v is None:
                    v = {"verdict": "unscreened", "flags": [],
                         "line": "the model returned no verdict for this posting; run --screen-only to screen it"}
                    lost += 1
                elif v["verdict"] not in VERDICTS:
                    v = {"verdict": "unscreened", "flags": [],
                         "line": f"the model returned {str(v['verdict'])[:30]!r}, which is not a verdict; "
                                 "run --screen-only to screen it"}
                    lost += 1
                verdicts[c["job_id"]] = v
            if lost:
                log(f"  batch {i // bs + 1}: no usable verdict for {plural(lost, 'posting')}; "
                    f"{pick(lost, 'it stays', 'they stay')} unscreened")
        except Exception as e:  # keep the pipeline alive; unscreened items stay visible
            log(f"  SCREEN FAILED for batch {i // bs + 1}: {e}")
            for c in chunk:
                verdicts[c["job_id"]] = {"verdict": "unscreened", "line": f"screen failed: {e}"[:200], "flags": []}
    return verdicts, total_cost


# --------------------------------------------------------------------------- #
# 7. output
# --------------------------------------------------------------------------- #
ICON = {"strong": "🟢", "look": "🟡", "skip": "🔴", "unscreened": "⚪"}


def unscreened_backlog(seen, days=SCREEN_ONLY_DAYS):
    """Saved postings of the last `days` days that passed the filters and have no verdict yet
    (the model call failed, the cap was reached, or the run had no screening).
    Returns (day, job_id, path of the saved record), newest day first."""
    cutoff = f"{dt.date.today() - dt.timedelta(days=days):%Y-%m-%d}"
    out = []
    for jid, v in seen.items():
        d = v.get("day", "")
        if v.get("status") == "candidate" and d >= cutoff:
            p = os.path.join(HUNT_DIR, d, f"{jid}.json")
            if os.path.exists(p):
                out.append((d, jid, p))
    out.sort(reverse=True)
    return out


def write_digest(day, run_tag, cands, verdicts, filtered, stats, cost, screened=True, note=None):
    """Append one run to the day's digest. `screened` is False for a run without the model
    screen: the heading then says "N candidates (not screened)". `note` is one extra line
    under the heading."""
    path = os.path.join(DIGEST_DIR, f"{day}.md")
    strong = [c for c in cands if verdicts.get(c["job_id"], {}).get("verdict") == "strong"]
    look = [c for c in cands if verdicts.get(c["job_id"], {}).get("verdict") == "look"]
    skip = [c for c in cands if verdicts.get(c["job_id"], {}).get("verdict") == "skip"]
    unsc = [c for c in cands if verdicts.get(c["job_id"], {}).get("verdict") == "unscreened"]
    seen_total = sum(n for *_, n in stats)
    lines = []
    if not os.path.exists(path):
        lines += [f"# Job hunt digest — {day}", ""]
    head = (f"## Run {run_tag} · {plural(seen_total, 'card')} · {len(cands) + len(filtered)} new · "
            f"{len(filtered)} filtered · ")
    if screened:
        head += (f"{len(cands)} screened · "
                 f"**{len(strong)} strong · {len(look)} worth a look** · {len(skip)} skipped"
                 + (f" · {len(unsc)} unscreened" if unsc else "")
                 + (f" · model cost ${cost:.2f}" if cost else ""))
    else:
        head += f"{plural(len(cands), 'candidate')} (not screened)"
    lines += [head, ""]
    if note:
        lines += [note, ""]

    def block(title, items):
        if not items:
            return
        lines.append(f"### {title}")
        for c in items:
            v = verdicts.get(c["job_id"], {})
            flags = " · ".join(v.get("flags") or [])
            lines.append(f"- **{c.get('title')}** — {c.get('company')} · {c.get('location')} · "
                         f"[{c['job_id']}]({c['url']})" + (f" · _{flags}_" if flags else ""))
            lines.append(f"  {v.get('line', '')}")
        lines.append("")

    block("🟢 Strong — run /jd", strong)
    block("🟡 Worth a look", look)
    if unsc:
        block("⚪ Not screened — read by hand", unsc)
    if skip:
        lines.append("<details><summary>🔴 Skipped by the model (" + str(len(skip)) + ")</summary>\n")
        for c in skip:
            lines.append(f"- {c.get('title')} — {c.get('company')} · {c.get('location')} · "
                         f"[{c['job_id']}]({c['url']}): {verdicts[c['job_id']].get('line', '')}")
        lines.append("\n</details>\n")
    if filtered:
        by = {}
        for f in filtered:
            by.setdefault(canonical_reason(f["reason"]).split(":")[0], []).append(f)
        lines.append("<details><summary>Filtered before the model (" + str(len(filtered)) + ")</summary>\n")
        for reason, items in sorted(by.items()):
            lines.append(f"- **{reason}** ({len(items)}): " + "; ".join(
                f"{i.get('title')} — {i.get('company')} ({i['job_id']})" for i in items[:25])
                + (" …" if len(items) > 25 else ""))
        lines.append("\n</details>\n")
    append(path, "\n".join(lines) + "\n")
    return path, strong, look, skip


def write_hunt_files(day, cands):
    d = os.path.join(HUNT_DIR, day)
    os.makedirs(d, exist_ok=True)
    for c in cands:
        p = os.path.join(d, f"{c['job_id']}.md")
        if not os.path.exists(p):
            wr(p, lj.to_markdown({k: c.get(k, "") for k in lj.CSV_FIELDS}))
    return d


def append_screening_log(day, run_tag, cands, verdicts, strong, look, skip, hours, screen_only=False):
    if not cands:
        return
    source = (f"`scraper/job_hunter.py --screen-only` (saved postings of the last {SCREEN_ONLY_DAYS} days). "
              f"Digest: `scraper/digest/{day}.md`. Postings: `scraper/hunt/<day>/`."
              if screen_only else
              f"`scraper/job_hunter.py` (last {hours}h). "
              f"Digest: `scraper/digest/{day}.md`. Postings: `scraper/hunt/{day}/`.")
    lines = [f"\n---\n\n# HUNT {day} {run_tag} — automated daily search · {len(cands)} screened · "
             f"**{len(strong)} strong, {len(look)} worth a look, {len(skip)} skipped**", "",
             f"**Source:** {source}", "",
             "| # | Company | Title | Location | Verdict | One line |", "|---|---|---|---|---|---|"]
    order = {"strong": 0, "look": 1, "unscreened": 2, "skip": 3}
    rows = sorted(cands, key=lambda c: order.get(verdicts.get(c["job_id"], {}).get("verdict"), 9))
    for i, c in enumerate(rows, 1):
        v = verdicts.get(c["job_id"], {})
        verdict = v.get("verdict") if v.get("verdict") in ICON else "unscreened"
        line = (v.get("line") or ("no verdict recorded" if verdict == "unscreened" else "")).replace("|", "/")
        lines.append(f"| {i} | {c.get('company')} | {c.get('title')} ({c['job_id']}) | {c.get('location')} | "
                     f"{ICON[verdict]} {verdict} | {line} |")
    append(SCREENING_LOG, "\n".join(lines) + "\n")


# --------------------------------------------------------------------------- #
# the queue (pipeline.md): Inbox append, and the open/closed check
# --------------------------------------------------------------------------- #
QUEUE_COLUMNS = "| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |"
QUEUE_RULE = "|---|---|---|---|---|---|---|---|"
PIPELINE_SKELETON = """# Pipeline

_One file, three tables. **Queue**: every job that still needs a decision (/jd, /cv, apply or pass), ordered by score. **Live**: applications sent, with exactly what each company received. **Closed**: passed, rejected or closed postings. A row leaves the Queue once it is applied or passed._

## Queue

{columns}
{rule}

{inbox_heading}

_New postings land here after each hunt. Triage them with /brief: into the Queue, or dropped with a reason._

{columns}
{rule}

## Live

| Company | Role | Applied (date · channel) | What they received | Status / next action · date |
|---|---|---|---|---|

## Closed

| Company | Role | Date | Reason |
|---|---|---|---|
"""


def queue_path(cfg):
    p = cfg.get("queue_file") or "pipeline.md"
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def append_queue(day, strong, look, verdicts, cfg, path=None):
    """Queue today's strong and worth-a-look postings in the Inbox table of the queue file.

    Append-only: rows are inserted after the last row of the Inbox table; ids already present
    anywhere in the file are skipped; the file is written through a temp file. Triage (repeat
    check, /jd or pass) happens in the morning briefing; a row leaves the file once applied or passed.
    """
    path = path or queue_path(cfg)
    heading = cfg.get("queue_inbox_heading") or DEFAULTS["queue_inbox_heading"]
    # Recommendation vocabulary shared with the skills: /jd · triage: /jd or pass · /cv · Apply ·
    # Apply and ask · Hold · Pass (the script only ever writes the first two)
    items = [(c, "🟢 /jd") for c in strong] + [(c, "🟡 triage: /jd or pass") for c in look]
    if not items:
        return 0
    cur = rd(path)

    def cell(t):
        return re.sub(r"\s+", " ", str(t or "")).replace("|", "/").strip()

    rows = []
    for c, rec in items:
        if c["job_id"] in cur:
            continue
        v = verdicts.get(c["job_id"], {})
        rows.append(f"| **{cell(c.get('company'))}** | {cell(c.get('title'))} · {cell(c.get('location'))} | | "
                    f"{cell(v.get('line'))} | new · hunt {c.get('hunt_day') or day} | {rec} | "
                    f"[{c['job_id']}]({c['url']}) | |")
    if not rows:
        return 0
    if not cur:
        cur = PIPELINE_SKELETON.format(columns=QUEUE_COLUMNS, rule=QUEUE_RULE, inbox_heading=heading)
    nl = "\r\n" if "\r\n" in cur else "\n"
    lines = cur.replace("\r\n", "\n").split("\n")
    table_header = [QUEUE_COLUMNS, QUEUE_RULE]
    h = max((i for i, ln in enumerate(lines) if ln.strip() == heading.strip()), default=None)
    if h is None:
        # no Inbox yet: put it before "## Live" when the file has one, else at the end
        at = next((i for i, ln in enumerate(lines) if ln.strip().lower().startswith("## live")), None)
        block = [heading, ""] + table_header + rows + [""]
        if at is None:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += [""] + block
        else:
            lines[at:at] = block
    else:
        # last table row under the heading, before the next heading
        end = next((i for i in range(h + 1, len(lines)) if lines[i].startswith("#")), len(lines))
        last_row = max((i for i in range(h + 1, end) if lines[i].lstrip().startswith("|")), default=None)
        if last_row is None:
            lines[h + 1:h + 1] = [""] + table_header + rows
        else:
            lines[last_row + 1:last_row + 1] = rows
    text = "\n".join(lines)
    if not text.endswith("\n"):
        text += "\n"
    wr(path, text.replace("\n", nl))
    return len(rows)


LINK_RE = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")


def queue_links(text):
    """(line_index, label, url, kind) for each table row that links to a posting we can check.
    kind is 'linkedin', an ATS name, or 'other'."""
    out = []
    for i, ln in enumerate(text.replace("\r\n", "\n").split("\n")):
        if not ln.lstrip().startswith("|"):
            continue
        best = None
        for label, url in LINK_RE.findall(ln):
            if li_src.id_from_url(url):
                best = (i, label, url, "linkedin")
                break
            parsed = ats_src.parse_url(url, label)
            if parsed:
                best = (i, label, url, parsed[0])
                break
            best = best or (i, label, url, "other")
        if best:
            out.append(best)
    return out


def mark_closed(text, line_index, day):
    """Append '⚠ closed <day>' to the Recommendation cell of an 8-column queue row."""
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.replace("\r\n", "\n").split("\n")
    parts = lines[line_index].split("|")
    if len(parts) != 10 or "⚠ closed" in lines[line_index]:
        return text, False
    parts[6] = " " + (parts[6].strip() + f" ⚠ closed {day}").strip() + " "
    lines[line_index] = "|".join(parts)
    return "\n".join(lines).replace("\n", nl), True


LINKEDIN_OFF = "not checked (LinkedIn source is off)"


def check_open(cfg, mark=False, path=None, delay=None, include_linkedin=False, force_unlock=False):
    """Are the postings linked from the queue file still open?

    LinkedIn links are only requested when the LinkedIn source is enabled in the config, or when
    `include_linkedin` is set (--include-linkedin); otherwise they are reported as not checked.

    With `mark` the queue file is rewritten, so the check takes the hunt lock for its whole length
    and refuses to start while a hunt is running (exit code 2). Without `mark` it only reads, and
    runs beside a hunt. The time of the check goes to hunt/state.json (`last_check_open`) under the
    same lock; when a hunt holds the lock, that write is skipped and the output says so."""
    took_lock = False
    if mark and not _HAVE_LOCK:
        if not acquire_lock(force=force_unlock, what="check-open --mark"):
            print(f"A hunt is running (lock {LOCK_PATH}, refreshed under {LOCK_STALE_MINUTES} minutes ago). "
                  "--check-open --mark rewrites the queue file, and the hunt appends to the same file, so nothing "
                  "was checked. Run it again when the hunt has finished, or run --check-open without --mark now: "
                  "that only reads. Use --force-unlock only if that run crashed.")
            return 2
        took_lock = True
    try:
        path = path or queue_path(cfg)
        text = rd(path)
        if not text:
            print(f"No queue file at {path}.")
            return 1
        links = queue_links(text)
        session = requests.Session()
        day = f"{dt.date.today():%Y-%m-%d}"
        wait = cfg.get("detail_delay", 5.0) if delay is None else delay
        use_linkedin = include_linkedin or bool(cfg["sources"]["linkedin"].get("enabled"))
        print(f"Last check: {load_state().get('last_check_open') or 'none recorded'}")
        print(f"Checking {plural(len(links), 'posting')} in {os.path.basename(path)}\n")
        print("| Status | Posting | Source |")
        print("|---|---|---|")
        closed = 0
        skipped = 0
        for line_index, label, url, kind in links:
            touch_lock()
            if kind == "linkedin" and not use_linkedin:
                status = LINKEDIN_OFF
                skipped += 1
            elif kind == "linkedin":
                status = li_src.check_open(li_src.id_from_url(url), session)
                time.sleep(wait + random.uniform(0, 2))
            elif kind == "other":
                status = "unknown"
            else:
                status = ats_src.check_open(url, session, label=label)
            marked = ""
            if status == "closed":
                closed += 1
                if mark:
                    text, done = mark_closed(text, line_index, day)
                    marked = " (marked)" if done else " (not marked: row is not in the 8-column queue format, or already marked)"
            print(f"| {status}{marked} | [{label}]({url}) | {kind} |")
        if mark and closed:
            wr(path, text)
        print(f"\n{closed} closed of {len(links)}. 'unknown' = could not be checked (other site, or the request failed).")
        stamp = f"{dt.datetime.now():%Y-%m-%d %H:%M}"
        if _HAVE_LOCK:
            update_state(last_check_open=stamp)
        elif acquire_lock(what="check-open state"):
            try:
                update_state(last_check_open=stamp)
            finally:
                release_lock()
        else:
            print("The time of this check was not recorded: a hunt is running and holds the lock on scraper/hunt/, "
                  "and the state file is only written under that lock. The result above is complete.")
        if skipped:
            print(f"{plural(skipped, 'LinkedIn link')} {pick(skipped, 'was', 'were')} not checked: the LinkedIn source "
                  "is off in the config. Add --include-linkedin to request them anyway (automated access is against "
                  "LinkedIn's User Agreement; see the README), or open the links yourself.")
        print("Note: an open LinkedIn card does not prove that the employer's own portal still accepts "
              "applications; when you apply through a company portal, trust the portal.")
        return 0
    finally:
        if took_lock:
            release_lock()


# --------------------------------------------------------------------------- #
# dry run: filters + prompt build over postings already on disk
# --------------------------------------------------------------------------- #
def _saved_records(folder):
    recs = []
    if os.path.isdir(folder):
        for fn in sorted(os.listdir(folder)):
            if fn.endswith(".json"):
                recs.append(json.loads(rd(os.path.join(folder, fn))))
    return recs


def title_flips(seen, cfg, since=None):
    """Run the title rules of the current config over the entries of seen.json that carry a title.

    Returns (entries checked, kept -> filtered, filtered -> kept), the last two as lists of
    (job_id, entry). "Filtered" means dropped on the title at the time: title-level, title-field
    or title-skip, or the names older versions wrote. Entries that never went through the title
    rules (duplicates, entries added by hand) are left out. `since` limits the check to entries
    of that day or later."""
    checked, now_dropped, now_kept = 0, [], []
    for jid, v in seen.items():
        if not v.get("title") or v.get("status") not in ("filtered", "pending", "candidate", "screened", "expired"):
            continue
        if since and v.get("day", "") < since:
            continue
        was_dropped = (v.get("status") == "filtered"
                       and canonical_reason(v.get("reason")).split(":")[0] in TITLE_REASONS)
        now = title_filter({"title": v["title"]}, cfg)
        checked += 1
        if now and not was_dropped:
            now_dropped.append((jid, v))
        elif not now and was_dropped:
            now_kept.append((jid, v))
    return checked, now_dropped, now_kept


def dry_run(cfg, day=None, days=1, verbose=False):
    """Re-run the filters with the current config over what earlier runs saved, and report what
    would flip. No network, no model call, nothing written.

    Postings: the `days` calendar days that end with `day` (default: the latest saved day), both
    the postings that passed (hunt/<day>/<id>.json) and the ones a rule filter dropped
    (hunt/<day>/filtered/). Titles: the title rules over every entry of seen.json that carries a
    title. Counts and ids only; `verbose` adds the titles."""
    all_days = _saved_days()
    end = day or (all_days[-1] if all_days else None)
    days = max(1, min(int(days or 1), MAX_DRY_RUN_DAYS))
    print("DRY RUN: no network, no model call, nothing written.")
    src = cfg["sources"]
    print(f"  sources: linkedin={'on' if src['linkedin'].get('enabled') else 'off'} · "
          f"career sites watched={len(src['ats'].get('companies', []))}")
    print(f"  queue file: {queue_path(cfg)} · inbox heading: {cfg['queue_inbox_heading']!r}")
    print(f"  profile: {'ok' if rd(PROFILE_PATH) else 'MISSING'} · criteria: {'ok' if rd(CRITERIA_PATH) else 'MISSING'}"
          f" · claude: {cfg.get('claude_path') or shutil.which('claude') or 'NOT FOUND'}"
          f" · model: {cfg.get('screen_model') or 'default'} · cap: {screen_cap(cfg) or 'none'}"
          f" · screening without a flag: {'on' if cfg.get('screen_enabled') else 'off'}")
    seen = load_seen()
    backlog = len(unscreened_backlog(seen))
    if backlog:
        print(f"  {plural(backlog, 'saved posting')} of the last {SCREEN_ONLY_DAYS} days "
              f"{pick(backlog, 'has', 'have')} no verdict yet (--screen-only screens {pick(backlog, 'it', 'them')})")

    def describe(rec):
        return str(rec.get("job_id")) + (f" · {rec.get('title')} — {rec.get('company')}" if verbose else "")

    start = None
    kept = []
    if not end:
        print("  no saved postings under scraper/hunt/<day>/ yet; run a hunt first.")
    else:
        try:
            start = f"{dt.date.fromisoformat(end) - dt.timedelta(days=days - 1):%Y-%m-%d}"
        except ValueError:
            print(f"  --day {end!r} is not a date in the form YYYY-MM-DD.")
            return 1
        window = [d for d in all_days if start <= d <= end] or [end]
        if days > 1:
            print(f"  window: {start} to {end} · {plural(len(window), 'saved day')}")
        now_dropped, now_kept, without_filtered = [], [], 0
        for d in window:
            folder = os.path.join(HUNT_DIR, d)
            recs = _saved_records(folder)
            was_filtered = _saved_records(os.path.join(folder, "filtered"))
            reasons = {}
            day_kept = []
            for r in recs:
                reason = title_filter(r, cfg) or detail_filter(r, cfg)
                if reason:
                    reasons[reason.split(":")[0]] = reasons.get(reason.split(":")[0], 0) + 1
                    now_dropped.append(r)
                else:
                    day_kept.append(r)
            kept += day_kept
            print(f"  {d}: {plural(len(recs), 'saved posting')} · {len(day_kept)} {pick(len(day_kept), 'passes', 'pass')} "
                  "the title and rule filters"
                  + (" · filtered now: " + ", ".join(f"{k} {v}" for k, v in sorted(reasons.items())) if reasons else ""))
            back = [r for r in was_filtered if not (title_filter(r, cfg) or detail_filter(r, cfg))]
            now_kept += back
            if was_filtered:
                print(f"  {d}: {plural(len(was_filtered), 'posting')} saved as filtered · {len(back)} would pass now")
            else:
                without_filtered += 1
                print(f"  {d}: no filtered postings saved for this day.")
        if without_filtered:
            print(f"  {plural(without_filtered, 'day')} without saved filtered postings: postings dropped by a rule "
                  "filter are saved from release 1.1.0 on, so a loosened rule can only be measured on days after the "
                  "upgrade (and on days when a rule filter dropped something).")
        print(f"  flips with the current config: {len(now_dropped)} kept -> filtered · {len(now_kept)} filtered -> kept"
              + (f" (over {plural(len(window), 'saved day')})" if days > 1 else ""))
        for label, items in (("kept -> filtered", now_dropped), ("filtered -> kept", now_kept)):
            if items:
                sep = "\n      " if verbose else ", "
                print(f"    {label}:" + (sep if verbose else " ") + sep.join(describe(r) for r in items[:20])
                      + (" …" if len(items) > 20 else ""))

    # the title rules, over what seen.json remembers (titles are known even where the text was never fetched)
    print("  title rules over seen.json (entries that carry a title" + ("" if verbose else "; counts only, --verbose lists them") + "):")
    scopes = ([(f"{start} to {end}", start)] if start else []) + [("all of seen.json", None)]
    for label, since in scopes:
        checked, t_dropped, t_kept = title_flips(seen, cfg, since)
        print(f"    {label}: {plural(checked, 'entry', 'entries')} · {len(t_dropped)} kept -> filtered · "
              f"{len(t_kept)} filtered -> kept")
        if verbose:
            for name, items in (("kept -> filtered", t_dropped), ("filtered -> kept", t_kept)):
                for jid, v in items[:40]:
                    print(f"      {name}: {jid} · {v.get('title')} — {v.get('company')}")
                if len(items) > 40:
                    print(f"      {name}: … and {len(items) - 40} more")
    print("  not measured by a dry run:")
    print("    - a posting dropped on its title was never downloaded: 'filtered -> kept' in the title section means it "
          "would be fetched the next time it is found, not that it would pass the rule filters or the model;")
    print("    - postings a rule filter dropped before release 1.1.0, and filtered/ folders already removed by "
          "retention_days: their text was not kept;")
    print("    - duplicates, postings that came without a description, and postings your searches or watchlist never found;")
    print("    - the model: nothing is screened again, so a verdict is never re-checked.")

    bs = int(cfg.get("screen_batch_size", 12))
    if kept:
        prompt = build_prompt(kept[:bs], cfg)
        batches = (len(kept) + bs - 1) // bs
        print(f"  screening prompt for the first batch of {min(bs, len(kept))}: {len(prompt)} chars · "
              f"{plural(batches, 'batch', 'batches')} would be sent"
              + (f" if the {plural(len(kept), 'posting')} kept in this window were screened again" if days > 1 else ""))
    return 0


# --------------------------------------------------------------------------- #
# probe: which career-site system publishes a company's jobs
# --------------------------------------------------------------------------- #
def parse_probe_spec(spec):
    """[(company name, [board names to try])] from --probe-boards.

    `spec` is a file with one company per line, or a comma-separated list. After a colon a
    company may name the board names to try: "Example Company: examplecompany example-co".
    Without them the names are guessed from the company name. In a list a comma starts the next
    company, so board names are separated by a space or "|"; in a file a comma works too. A line
    starting with # is a comment."""
    from_file = os.path.isfile(spec)
    lines = rd(spec).replace("\r\n", "\n").split("\n") if from_file else spec.split(",")
    out = []
    for ln in lines:
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        name, _, slugs = ln.partition(":")
        name = name.strip()
        given = [s for s in re.split(r"[\s|,]+" if from_file else r"[\s|]+", slugs) if s]
        if name:
            out.append((name, given or ats_src.slug_guesses(name)))
    return out


def probe_location_match(arg):
    """The location filter the probe counts with: the flag, else the one in the config, else none."""
    if arg:
        return arg
    raw = rd(CONFIG_PATH)
    if not raw:
        return None
    try:
        return ((apply_defaults(json.loads(raw))["sources"].get("ats") or {}).get("location_match")) or None
    except (ValueError, TypeError, AttributeError):
        return None


def probe_boards(spec, location_match=None, out_path=None, delay=0.2):
    """For each company, ask every supported career-site system whether it publishes a board
    under the names to try, and print what answered. Reads only: no model call, no workspace
    file is written, the config is not changed. With `out_path` the entries that answered are
    also written to that file as JSON, for the assistant or the user to review.

    A board name is not proof of a company: another firm can own the same name. So every hit
    shows the name the board gives for itself where the system has one, and sample titles and
    locations. A board that lists no open job and gives no name proves nothing and is only
    mentioned. Nothing is added to the watchlist by this command.

    Each request goes to a different vendor, a moment apart; one company costs about ten requests
    per board name tried, so a list of fifty companies takes several minutes."""
    companies = parse_probe_spec(spec)
    if not companies:
        print("No company names given. Use a comma-separated list or a file with one company per line.")
        return 1
    loc = probe_location_match(location_match)
    loc_re = re.compile(loc, re.I) if loc else None
    session = requests.Session()
    print(f"PROBE: {plural(len(companies), 'company', 'companies')} on {', '.join(ats_src.PROBE_ORDER)}. "
          "Reads public job lists only; nothing is written" + (f" except {out_path}." if out_path else "."))
    print("location filter: " + (loc if loc else "none (give --location-match, or set sources.ats.location_match)"))
    found, missing = [], []
    for name, slugs in companies:
        hits, empty, problems, tried = [], [], [], []
        for slug in slugs:
            tried.append(slug)
            for res in ats_src.probe(slug, session, pause=lambda: time.sleep(delay + random.uniform(0, delay))):
                if not res.get("entry"):
                    problems.append(res)
                elif not res["jobs"] and not res.get("board_name"):
                    empty.append(res)
                elif not any(h["entry"] == res["entry"] for h in hits):
                    hits.append(res)
            if any(h["jobs"] for h in hits):
                break  # a board with jobs answered under this name: the other spellings are not needed
        print(f"\n{name}  (tried: {', '.join(tried)})")
        for h in hits:
            jobs = h["jobs"]
            n_loc = sum(1 for j in jobs if loc_re.search(j.get("location") or "")) if loc_re else None
            entry = dict(h["entry"], name=name)
            says = f'the board calls itself "{h["board_name"]}"' if h.get("board_name") else "the board gives no company name"
            print(f"  {h['ats']} · {h['board']} · {plural(len(jobs), 'open job')}"
                  + (f" · {n_loc} in your locations" if n_loc is not None else "") + f" · {says}")
            for j in jobs[:3]:
                print(f"      e.g. {j.get('title') or '?'} · {j.get('location') or 'no location'}")
            print(f"      entry: {json.dumps(entry, ensure_ascii=False)}")
            found.append({"company": name, "entry": entry, "board_name": h.get("board_name"), "open_jobs": len(jobs),
                          "in_your_locations": n_loc,
                          "samples": [f"{j.get('title') or '?'} · {j.get('location') or ''}" for j in jobs[:3]]})
        for p in problems:
            print(f"  {p['ats']} · {p['board']} · " + ("REFUSED: " + p["refused"] if p.get("refused") else "could not be read: " + p["error"]))
        if empty:
            print("  empty boards, not offered (no open job and no company name, so nothing shows whose they are): "
                  + ", ".join(f"{e['ats']} · {e['board']}" for e in empty))
        if not hits:
            missing.append(name)
            if not problems and not empty:
                print("  no board under these names on a supported system")
    print(f"\n{plural(len(found), 'board')} answered for {len(companies) - len(missing)} of "
          f"{plural(len(companies), 'company', 'companies')}.")
    if missing:
        print("No readable board: " + ", ".join(missing) + ". They may use another system, or another board name: "
              "open the company's careers page and read the name from its address.")
    print("Check each hit before adding it: the same board name can belong to another company. "
          "Nothing was added to the watchlist.")
    if out_path:
        wr(os.path.abspath(out_path), json.dumps({"location_match": loc, "found": found, "no_board": missing},
                                                 ensure_ascii=False, indent=2) + "\n")
        print(f"Written: {os.path.abspath(out_path)}")
    return 0


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def collect_ats(cfg, session):
    """All open jobs of every watched company. Returns (cards, stats)."""
    ats_cfg = cfg["sources"].get("ats") or {}
    loc_re = ats_cfg.get("location_match")
    cards, stats = {}, []
    for company in ats_cfg.get("companies", []):
        label = company.get("name") or company.get("board")
        try:
            jobs = ats_src.list_jobs(company, session)
        except Exception as e:  # noqa: BLE001
            log(f"  career site {label!r}: FAILED {e}")
            stats.append(("W_watchlist", label, company.get("ats"), 0))
            continue
        n = 0
        for j in jobs:
            if loc_re and not re.search(loc_re, j.get("location") or "", re.I):
                continue
            j["category"] = "W_watchlist"
            j["hits"] = [f"W_watchlist:{company.get('ats')}:{company.get('board')}"]
            cards[j["job_id"]] = j
            n += 1
        stats.append(("W_watchlist", label, company.get("ats"), n))
        log(f"  career site {label!r} ({company.get('ats')}): {plural(n, 'open job')}"
            + (f" of {len(jobs)} after the location match" if loc_re else ""))
        time.sleep(1 + random.uniform(0, 1))
    return cards, stats


def main():
    ap = argparse.ArgumentParser(description="Daily job discovery + screening. Never applies, never contacts anyone.")
    ap.add_argument("--hours", type=int, help="look-back window for searches (default from config)")
    ap.add_argument("--screen", action="store_true",
                    help="run the model screen on the survivors (also on when screen_enabled is true in the config)")
    ap.add_argument("--screen-only", action="store_true",
                    help="no search: screen the saved postings of the last 7 days that have no verdict yet "
                         "(newest first, up to max_screen_per_run)")
    ap.add_argument("--no-screen", action="store_true",
                    help="no model call in this run, even with --screen or screen_enabled in the config (free)")
    ap.add_argument("--max-fetch", type=int, help="cap on detail fetches this run")
    ap.add_argument("--dry-run", action="store_true",
                    help="re-run the filters over the saved postings of one day (kept and filtered) and build the "
                         "prompt; reports what would flip; no network, no model, no writes")
    ap.add_argument("--day", help="with --dry-run: the saved day to use (YYYY-MM-DD, default the latest)")
    ap.add_argument("--days", type=int, default=1,
                    help=f"with --dry-run: cover the N calendar days that end with --day (default 1, at most {MAX_DRY_RUN_DAYS})")
    ap.add_argument("--verbose", action="store_true",
                    help="with --dry-run: list the titles behind the counts (the default prints counts and ids only)")
    ap.add_argument("--check-open", action="store_true", help="check whether the postings in the queue file are still open")
    ap.add_argument("--mark", action="store_true", help="with --check-open: write '⚠ closed <date>' into the queue row")
    ap.add_argument("--include-linkedin", action="store_true",
                    help="with --check-open: request LinkedIn links even when the LinkedIn source is off in the config")
    ap.add_argument("--force-unlock", action="store_true", help="take over the lock of a crashed run")
    ap.add_argument("--probe-boards", metavar="COMPANIES",
                    help="no hunt: for each company (a comma-separated list, or a file with one per line, optionally "
                         "'Name: board1 board2') report which career-site system publishes its jobs, with samples to "
                         "check it is the right company and a ready watchlist entry; reads only")
    ap.add_argument("--location-match", metavar="REGEX",
                    help="with --probe-boards: count the jobs whose location matches this (default: "
                         "sources.ats.location_match from the config, if there is one)")
    ap.add_argument("--out", metavar="FILE", help="with --probe-boards: also write the result to this file as JSON")
    args = ap.parse_args()
    if args.screen_only and args.no_screen:
        ap.error("--screen-only and --no-screen contradict each other")
    if not 1 <= args.days <= MAX_DRY_RUN_DAYS:
        ap.error(f"--days must be between 1 and {MAX_DRY_RUN_DAYS}")

    if (args.location_match or args.out) and not args.probe_boards:
        ap.error("--location-match and --out only go with --probe-boards")
    if args.probe_boards:
        if args.location_match:
            try:
                re.compile(args.location_match)
            except re.error as e:
                ap.error(f"--location-match is not a valid regular expression: {e}")
        return probe_boards(args.probe_boards, args.location_match, args.out)
    if args.dry_run:
        return dry_run(load_config(), args.day, days=args.days, verbose=args.verbose)
    if args.check_open:
        return check_open(load_config(), mark=args.mark, include_linkedin=args.include_linkedin,
                          force_unlock=args.force_unlock)

    raw = load_raw_config()
    cfg = apply_defaults(raw)
    if args.max_fetch:
        cfg["max_detail_fetches"] = args.max_fetch
    do_screen = want_screen(args, cfg)

    if not acquire_lock(force=args.force_unlock):
        print(f"Another hunt is running (lock {LOCK_PATH}, refreshed under {LOCK_STALE_MINUTES} minutes ago). "
              "Never two instances: both write hunt/seen.json. --check-open --mark takes the same lock while it "
              "runs. Use --force-unlock only if that run crashed.")
        return 2
    try:
        if args.hours:
            cfg["hours"] = args.hours
        elif not args.screen_only:
            # one-off wider window (e.g. after a gap). The config is not touched: the use is
            # recorded in hunt/state.json.
            once = take_hours_once(raw)
            if once:
                cfg["hours"] = once
                log(f"one-off window of {once}h (hours_once) used for this run; recorded in hunt/state.json")
        return run(args, cfg, do_screen)
    finally:
        release_lock()


def run(args, cfg, do_screen):
    day = f"{dt.date.today():%Y-%m-%d}"
    run_tag = f"{dt.datetime.now():%H:%M}"
    seen = load_seen()
    log(f"=== run {day} {run_tag} · window {cfg['hours']}h · screen={do_screen}")

    # retention: with the defaults this removes filtered/ folders older than 30 days and nothing else
    removed = prune_filtered_folders(cfg)
    if removed:
        log(f"  removed {plural(removed, 'filtered/ folder')} older than {_days_setting(cfg, 'retention_days')} days "
            "(retention_days)")
    dropped = prune_seen(seen, cfg)
    if dropped:
        save_seen(seen)
        log(f"  removed {plural(dropped, 'entry', 'entries')} older than {_days_setting(cfg, 'seen_retention_days')} days "
            "from seen.json (seen_retention_days)")

    cands, filtered, stats = [], [], []
    rule_filtered = []
    if args.screen_only:
        for d, jid, p in unscreened_backlog(seen):
            rec = json.loads(rd(p))
            rec["hunt_day"] = d
            cands.append(rec)
        # newest first: with a cap, the freshest postings are screened first
        cands.sort(key=lambda c: (c["hunt_day"], (c.get("date") or "")[:10]), reverse=True)
        log(f"  {plural(len(cands), 'unscreened candidate')} saved in the last {SCREEN_ONLY_DAYS} days")
    else:
        session = requests.Session()
        found = {}
        use_linkedin = bool(cfg["sources"]["linkedin"].get("enabled"))
        if use_linkedin:
            marker = os.path.join(HUNT_DIR, ".linkedin-warning-shown")
            if not os.path.exists(marker):
                log("  NOTE: " + li_src.TOS_WARNING)
                wr(marker, li_src.TOS_WARNING + "\n")
            f, s = li_src.search(cfg, session, log)
            found.update(f)
            stats += s
        if cfg["sources"]["ats"].get("companies"):
            f, s = collect_ats(cfg, session)
            found.update(f)
            stats += s
        if not use_linkedin and not cfg["sources"]["ats"].get("companies"):
            log("  no source enabled: add companies to sources.ats.companies (or enable LinkedIn) with /hunt")
        log(f"  {plural(len(found), 'distinct posting')} from {plural(sum(n for *_, n in stats), 'card')}")
        ids, keys = known_ids_and_keys(seen)
        loc_keys = filtered_location_keys(seen)
        new, dups = [], []
        for jid, c in found.items():
            if jid in ids:
                continue
            key = (norm(c["company"]), norm(c["title"]))
            lkey = key + (norm(c.get("location")),)
            # A new id is a duplicate when its company and title are already on record as a
            # posting that was kept (screened, analysed, queued), or when company, title AND
            # location match a posting a filter dropped or another new card of this run.
            # Recorded, shown in the digest, never screened.
            ref = keys.get(key) or loc_keys.get(lkey)
            if ref:
                c["reason"] = f"duplicate:{ref}"
                dups.append(c)
                seen[jid] = {"day": day, "status": "duplicate", "duplicate_of": ref,
                             "company": c["company"], "title": c["title"], "location": c.get("location", "")}
                continue
            new.append(c)
            if key[0] and key[1]:
                # within one run only the same company, title and location is a repost: the same
                # title in another city is read too, because the rules may keep one and drop the
                # other (a card without a company or a title is never matched this way)
                loc_keys[lkey] = jid
        log(f"  {len(new)} new after dedupe"
            + (f" · {plural(len(dups), 'duplicate')} of a known company and title recorded" if dups else ""))

        # carry-over queue: cards that passed the title gate earlier but were never fetched
        to_fetch = []
        cutoff = f"{dt.date.today() - dt.timedelta(days=14):%Y-%m-%d}"
        for jid, v in list(seen.items()):
            if v.get("status") == "pending":
                if v.get("day", "") < cutoff:
                    v["status"] = "expired"
                    continue
                to_fetch.append({"job_id": jid, "title": v.get("title", ""), "company": v.get("company", ""),
                                 "location": v.get("location", ""), "date": v.get("date", ""),
                                 "category": v.get("category"), "hits": v.get("hits", []),
                                 "source": v.get("source", "linkedin"),
                                 "url": v.get("url") or li_src.job_url(jid)})
        if to_fetch:
            log(f"  {len(to_fetch)} carried over from earlier runs")
        for c in new:
            reason = title_filter(c, cfg)
            if reason:
                c["reason"] = reason
                filtered.append(c)
                seen[c["job_id"]] = {"day": day, "status": "filtered", "reason": reason,
                                     "company": c["company"], "title": c["title"],
                                     "location": c.get("location", "")}
            else:
                to_fetch.append(c)
        log(f"  {len(filtered)} filtered on title, {len(to_fetch)} to fetch")
        filtered += dups
        # newest postings first: a capped queue must spend its reads on fresh cards, not on the oldest backlog
        to_fetch.sort(key=lambda c: ((c.get("date") or "")[:10], seen.get(c["job_id"], {}).get("day", "")), reverse=True)

        def mark_pending(c):
            seen[c["job_id"]] = {"day": seen.get(c["job_id"], {}).get("day", day), "status": "pending",
                                 "company": c.get("company", ""), "title": c.get("title", ""),
                                 "location": c.get("location", ""), "date": c.get("date", ""),
                                 "category": c.get("category"), "hits": c.get("hits", [])}
            if c.get("source", "linkedin") != "linkedin":
                seen[c["job_id"]].update({"source": c.get("source"), "url": c.get("url", "")})

        fetched = 0
        throttled = 0
        stop_fetching = False
        for c in to_fetch:
            touch_lock()
            source = c.get("source", "linkedin")
            if source == "linkedin" or ats_src.needs_detail(c):
                if stop_fetching or fetched >= cfg["max_detail_fetches"]:
                    mark_pending(c)
                    continue
                try:
                    if source == "linkedin":
                        rec = li_src.fetch_detail(c["job_id"], session)
                    else:
                        rec = {k: "" for k in lj.CSV_FIELDS}
                        rec.update(ats_src.fetch_detail(dict(c), session))
                except Exception as e:
                    msg = str(e)
                    log(f"    {c['job_id']} fetch failed: {msg}")
                    mark_pending(c)
                    if "429" in msg:
                        throttled += 1
                        cool = min(300, 60 * throttled)
                        if throttled >= 4:
                            log("  throttled four times in a row; stopping fetches, the rest are queued for the next run")
                            stop_fetching = True
                        else:
                            log(f"  cooling down {cool}s")
                            time.sleep(cool)
                    continue
                throttled = 0
                fetched += 1
                time.sleep(cfg["detail_delay"] + random.uniform(0, 2))
            else:
                rec = {k: "" for k in lj.CSV_FIELDS}
                rec.update(c)
            rec.update({k: c[k] for k in ("job_id", "url", "date", "category", "hits")})
            rec["title"] = rec["title"] or c["title"]
            rec["company"] = rec["company"] or c["company"]
            rec["location"] = rec["location"] or c["location"]
            if not rec.get("description"):
                rec["reason"] = "no-description"
                filtered.append(rec)
                seen[c["job_id"]] = {"day": day, "status": "filtered", "reason": "no-description",
                                     "company": rec["company"], "title": rec["title"],
                                     "location": rec.get("location", "")}
                continue
            reason = detail_filter(rec, cfg)
            if reason:
                rec["reason"] = reason
                filtered.append(rec)
                rule_filtered.append(rec)
                seen[c["job_id"]] = {"day": day, "status": "filtered", "reason": reason,
                                     "company": rec["company"], "title": rec["title"],
                                     "location": rec.get("location", "")}
            else:
                cands.append(rec)
                seen[c["job_id"]] = {"day": day, "status": "candidate", "company": rec["company"],
                                     "title": rec["title"], "category": rec.get("category")}
        pending = sum(1 for v in seen.values() if v.get("status") == "pending")
        log(f"  {fetched} fetched · {plural(len(cands), 'candidate')} · {len(filtered)} filtered in total"
            + (f" (including {plural(len(dups), 'duplicate')})" if dups else "") + f" · {pending} queued for next run")
        d = write_hunt_files(day, cands)
        for c in cands:
            wr(os.path.join(d, f"{c['job_id']}.json"), json.dumps(c, ensure_ascii=False))
        # postings a rule filter dropped are kept too, so that --dry-run can measure a loosened rule
        for r in rule_filtered:
            wr(os.path.join(d, "filtered", f"{r['job_id']}.json"), json.dumps(r, ensure_ascii=False))
        save_seen(seen)

    verdicts, cost = {}, 0.0
    if do_screen and cands:
        verdicts, cost = screen(cands, cfg)
        for c in cands:
            v = verdicts.get(c["job_id"])
            if v and v["verdict"] != "unscreened":
                seen[c["job_id"]].update({"status": "screened", "verdict": v["verdict"], "line": v["line"]})
        save_seen(seen)
    elif cands:
        for c in cands:
            verdicts[c["job_id"]] = {"verdict": "unscreened", "flags": [],
                                     "line": "not screened (run with --screen, or set screen_enabled in the config)"}

    note = None
    if do_screen:
        # what a failed model call or the cap left behind in this run
        left = sum(1 for c in cands if verdicts.get(c["job_id"], {}).get("verdict", "unscreened") == "unscreened")
        if left:
            backlog = len(unscreened_backlog(seen))
            what = f"{plural(left, 'posting')} of this run {pick(left, 'was', 'were')} left unscreened"
            log(f"  {what} ({backlog} saved and unscreened in the last {SCREEN_ONLY_DAYS} days): "
                f"run --screen-only to screen {pick(backlog, 'it', 'them')}")
            note = (f"_{what} ({backlog} saved and unscreened in the last {SCREEN_ONLY_DAYS} days). "
                    f"Run `python -X utf8 scraper/job_hunter.py --screen-only` to screen {pick(backlog, 'it', 'them')}._")

    if cands or filtered:
        tag = run_tag + (" (screen-only)" if args.screen_only else "")
        path, strong, look, skip = write_digest(day, tag, cands, verdicts, filtered, stats, cost,
                                                screened=do_screen, note=note)
        if do_screen:
            append_screening_log(day, run_tag, cands, verdicts, strong, look, skip, cfg["hours"],
                                 screen_only=args.screen_only)
            queued = append_queue(day, strong, look, verdicts, cfg)
            log(f"  {os.path.basename(queue_path(cfg))}: {plural(queued, 'row')} queued")
        log(f"  digest: {path} · strong {len(strong)} · look {len(look)} · skip {len(skip)}")
    else:
        log("  nothing new today")
    log("=== done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
