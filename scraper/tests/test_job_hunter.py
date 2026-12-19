"""Unit tests for the hunt script. No network, no model calls, no real workspace files.

Run from the workspace root:
    python -X utf8 -m unittest discover -s scraper/tests -v

The tests are hermetic. Every test gets its own temporary workspace (jh.set_workspace points all
paths of the script at it) with synthetic fixtures. An audit hook watches the whole run: if a test
opens, lists, creates, changes or deletes anything inside the real workspace other than the code
under test, this folder and scraper/hunt-config.example.json, or starts a process or a network
connection, the run fails in tearDownModule. Set HUNT_TEST_AUDIT=1 to print what was touched.
"""
import contextlib
import inspect
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRAPER = os.path.dirname(HERE)
REPO = os.path.dirname(SCRAPER)
sys.path.insert(0, SCRAPER)

import job_hunter as jh  # noqa: E402
import linkedin_jd_scraper as lj  # noqa: E402
from sources import ats, linkedin  # noqa: E402

# --------------------------------------------------------------------------- #
# hermetic guard
# --------------------------------------------------------------------------- #
_REPO_N = os.path.normcase(os.path.abspath(REPO))
_AUDIT = {"on": False, "violations": [], "touched": set()}
_PATH_EVENTS = {"open", "os.listdir", "os.scandir", "os.mkdir", "os.remove", "os.rename", "os.rmdir",
                "os.utime", "os.truncate", "os.chmod", "shutil.copyfile", "shutil.copytree",
                "shutil.rmtree", "shutil.move", "glob.glob"}
_FORBIDDEN_EVENTS = {"subprocess.Popen", "os.system", "socket.connect", "socket.getaddrinfo"}


def _allowed_in_repo(rel):
    """What a test may touch inside the real workspace: the code under test, this folder,
    Python's byte-code caches and the tracked example config."""
    return (rel == "scraper/tests" or rel.startswith("scraper/tests/")
            or "/__pycache__" in "/" + rel
            or rel == "scraper/hunt-config.example.json"
            or (rel.startswith("scraper/") and rel.endswith((".py", ".pyc"))))


def _audit(event, args):
    if not _AUDIT["on"]:
        return
    try:
        if event in _FORBIDDEN_EVENTS:
            _AUDIT["violations"].append((event, repr(args)[:100]))
            return
        if event not in _PATH_EVENTS:
            return
        for a in args[:1 if event == "open" else 2]:  # open(path, mode, flags): the mode is not a path
            if isinstance(a, bytes):
                a = os.fsdecode(a)
            if not isinstance(a, (str, os.PathLike)):
                continue
            p = os.path.normcase(os.path.abspath(os.fspath(a)))
            if p == _REPO_N or p.startswith(_REPO_N + os.sep):
                rel = os.path.relpath(p, _REPO_N).replace("\\", "/")
                _AUDIT["touched"].add(rel)
                if not _allowed_in_repo(rel):
                    _AUDIT["violations"].append((event, rel))
    except Exception:  # noqa: BLE001  (an audit hook must never break the code it watches)
        pass


sys.addaudithook(_audit)


_CWD = {}


def setUpModule():
    # Run from an empty temporary directory. On Linux and macOS shutil.rmtree and tempfile clean up
    # with names relative to a directory handle ("hunt", "2026-12-14.md"); the audit hook can only
    # resolve such a name against the current directory, and from the repository root it would
    # mistake a temporary file for a workspace file.
    _CWD["old"] = os.getcwd()
    _CWD["tmp"] = tempfile.mkdtemp(prefix="hunt-tests-cwd-")
    os.chdir(_CWD["tmp"])
    _AUDIT["on"] = True


def tearDownModule():
    _AUDIT["on"] = False
    os.chdir(_CWD["old"])
    shutil.rmtree(_CWD["tmp"], ignore_errors=True)
    jh.set_workspace(SCRAPER, REPO)
    if os.environ.get("HUNT_TEST_AUDIT"):
        print("\nhermetic audit · touched inside the workspace:", sorted(_AUDIT["touched"]) or "nothing",
              "· violations:", len(_AUDIT["violations"]))
    if _AUDIT["violations"]:
        raise AssertionError("tests touched real workspace files, a process or the network: "
                             + "; ".join(sorted({f"{e} {p}" for e, p in _AUDIT["violations"]}))[:2000])


# --------------------------------------------------------------------------- #
# fixtures (all invented)
# --------------------------------------------------------------------------- #
GERMAN = ("Wir suchen eine erfahrene Führungskraft für unser Team in der Softwareentwicklung. "
          "Sie übernehmen die Verantwortung für die Plattform und arbeiten eng mit den Fachbereichen zusammen. "
          "Zu Ihren Aufgaben gehören die Weiterentwicklung der Architektur, die Führung der Mitarbeitenden "
          "sowie die Steuerung der externen Partner. Sie bringen mehrjährige Erfahrung in der Leitung von Teams mit "
          "und haben sehr gute Kenntnisse im Bereich Cloud und Integration. Wir bieten ein modernes Umfeld, "
          "flexible Arbeitszeiten und die Möglichkeit, bei einem wachsenden Unternehmen etwas aufzubauen. "
          "Wenn Sie sich angesprochen fühlen, freuen wir uns auf Ihre Bewerbung über unser Portal.")
ENGLISH = ("We are looking for an experienced leader for our software engineering team. You will own the platform "
           "and work closely with the business. Your responsibilities include the evolution of the architecture, "
           "leading the team and managing external partners. You bring several years of experience in leading teams "
           "and you have very good knowledge of cloud and integration. We offer a modern environment, flexible "
           "working hours and the chance to build something at a growing company. If this sounds like you, we look "
           "forward to your application through our portal. This role is based in our main office with hybrid work.")
ITALIAN = ("Cerchiamo una persona con esperienza nella gestione di team di sviluppo software. Il ruolo prevede la "
           "responsabilità della piattaforma e la collaborazione con le funzioni aziendali. Tra le attività ci sono "
           "l'evoluzione dell'architettura, la guida delle persone del gruppo e la gestione dei fornitori esterni. "
           "Sono richiesti diversi anni di esperienza nella conduzione di gruppi di lavoro e una buona conoscenza del "
           "cloud e dell'integrazione. Offriamo un ambiente moderno, orari flessibili e la possibilità di costruire "
           "qualcosa in una società che cresce. Se ti riconosci nel profilo, invia la tua candidatura dal nostro portale. "
           "La sede di lavoro è nella nostra sede principale con una modalità di lavoro ibrida per tutti i colleghi.")

CARDS_HTML = """
<ul>
  <li>
    <div class="base-card" data-entity-urn="urn:li:jobPosting:4000000001">
      <h3 class="base-search-card__title"> Director of Engineering </h3>
      <h4 class="base-search-card__subtitle"><a>Example Software</a></h4>
      <span class="job-search-card__location">Lisbon, Portugal</span>
      <time datetime="2026-01-15">2 days ago</time>
    </div>
  </li>
  <li>
    <div class="base-card" data-entity-urn="urn:li:jobPosting:4000000002">
      <h3 class="base-search-card__title">Head of Platform</h3>
      <h4 class="base-search-card__subtitle">Another Company</h4>
      <span class="job-search-card__location">Remote</span>
    </div>
  </li>
  <li><div data-entity-urn="urn:li:other:abc">not a job</div></li>
  <li>no entity here</li>
</ul>
"""


def slurp(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def spit(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def cfg(**over):
    c = jh.apply_defaults({})
    c.update(over)
    return c


def day_ago(n=0):
    return f"{jh.dt.date.today() - jh.dt.timedelta(days=n):%Y-%m-%d}"


def tree(folder):
    """Every file under `folder` with its size and modification time."""
    out = {}
    for base, _, files in os.walk(folder):
        for fn in files:
            p = os.path.join(base, fn)
            out[os.path.relpath(p, folder)] = (os.path.getsize(p), os.path.getmtime(p))
    return out


class Hermetic(unittest.TestCase):
    """Base class: a fresh temporary workspace per test, with a synthetic profile and criteria."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="hunt-test-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        jh.set_workspace(os.path.join(self.dir, "scraper"), self.dir)
        self.addCleanup(jh.release_lock)
        spit(jh.PROFILE_PATH, "Synthetic profile. Sam Example, operations manager, invented for the tests.\n")
        spit(jh.CRITERIA_PATH, "Synthetic criteria. Head of Operations roles only.\n")
        self.queue = os.path.join(self.dir, "pipeline.md")
        self.logged = []
        self.patch(jh, "log", lambda msg: (self.logged.append(msg), jh.touch_lock()))
        self.patch(jh.time, "sleep", lambda seconds: None)

    def patch(self, obj, name, value):
        old = getattr(obj, name)
        setattr(obj, name, value)
        self.addCleanup(setattr, obj, name, old)

    def log_text(self):
        return "\n".join(self.logged)

    def fake_model(self, verdict="look"):
        """Replace the model call: every posting in the prompt gets `verdict`. Returns the list of
        id lists, one per call."""
        calls = []

        def run_claude(prompt, cfg):
            ids = re.findall(r"(?m)^id: (\S+)$", prompt)
            calls.append(ids)
            return [{"id": i, "verdict": verdict, "line": "ok", "flags": []} for i in ids], 0.0
        self.patch(jh, "run_claude", run_claude)
        return calls


class Sandbox(Hermetic):
    def test_every_path_points_into_the_temporary_workspace(self):
        for name in ("ROOT", "CONFIG_PATH", "HUNT_DIR", "DIGEST_DIR", "SEEN_PATH", "LOG_PATH", "LOCK_PATH",
                     "STATE_PATH", "PROFILE_PATH", "CRITERIA_PATH", "SCREENING_LOG", "JD_LOG", "JOBS_CSV",
                     "JOBS_DIR"):
            self.assertTrue(getattr(jh, name).startswith(self.dir), name)
        self.assertTrue(jh.queue_path(cfg()).startswith(self.dir))
        self.assertFalse(os.path.normcase(self.dir).startswith(_REPO_N), "the temp folder is outside the workspace")

    def test_the_guard_knows_what_is_private(self):
        for rel in ("scraper/hunt/seen.json", "scraper/hunt/profile.md", "screening-criteria.md", "pipeline.md",
                    "scraper/hunt-config.json", "scraper/out/jobs.csv", "scraper/out/jobs", "jd-log.md",
                    "scraper/screening-log.md", "scraper/digest/2026-01-15.md"):
            self.assertFalse(_allowed_in_repo(rel), rel)
        for rel in ("scraper/job_hunter.py", "scraper/sources/ats.py", "scraper/tests/test_job_hunter.py",
                    "scraper/hunt-config.example.json", "scraper/__pycache__/job_hunter.cpython-312.pyc"):
            self.assertTrue(_allowed_in_repo(rel), rel)


class CardParser(Hermetic):
    def test_parse_cards(self):
        cards = linkedin.parse_cards(CARDS_HTML)
        self.assertEqual([c["job_id"] for c in cards], ["4000000001", "4000000002"])
        first = cards[0]
        self.assertEqual(first["title"], "Director of Engineering")
        self.assertEqual(first["company"], "Example Software")
        self.assertEqual(first["location"], "Lisbon, Portugal")
        self.assertEqual(first["date"], "2026-01-15")
        self.assertEqual(first["url"], "https://www.linkedin.com/jobs/view/4000000001/")
        self.assertEqual(cards[1]["date"], "")


class TitleFilter(Hermetic):
    def test_title_rules(self):
        c = cfg(title_require="director|head|chief", title_domain_require="engineer|platform|technolog",
                title_skip=[r"\b(sales|marketing)\s+director\b"])
        self.assertIsNone(jh.title_filter({"title": "Director of Engineering"}, c))
        self.assertEqual(jh.title_filter({"title": "Software Engineer"}, c), "title-level")
        self.assertEqual(jh.title_filter({"title": "Head of Finance"}, c), "title-field")
        self.assertTrue(jh.title_filter({"title": "Sales Director, Platform"}, c).startswith("title-skip:"))

    def test_reason_names_fit_any_profession(self):
        c = cfg(title_require="head|lead|chief", title_domain_require="nurs|clinical")
        self.assertEqual(jh.title_filter({"title": "Staff Nurse"}, c), "title-level")
        self.assertEqual(jh.title_filter({"title": "Head of Accounting"}, c), "title-field")
        self.assertIsNone(jh.title_filter({"title": "Head of Nursing"}, c))

    def test_old_reason_names_are_still_understood(self):
        self.assertEqual(jh.canonical_reason("title-not-leadership"), "title-level")
        self.assertEqual(jh.canonical_reason("title-not-tech"), "title-field")
        self.assertEqual(jh.canonical_reason("title-level"), "title-level")
        self.assertEqual(jh.canonical_reason("salary-below-floor:80000"), "salary-below-floor:80000")
        self.assertEqual(jh.canonical_reason(None), "")

    def test_no_rules_keeps_everything(self):
        self.assertIsNone(jh.title_filter({"title": "Anything"}, cfg()))


class Languages(Hermetic):
    def test_posting_language(self):
        self.assertTrue(jh.posting_in_language(GERMAN, "de"))
        self.assertFalse(jh.posting_in_language(ENGLISH, "de"))
        self.assertTrue(jh.posting_in_language(ITALIAN, "it"))
        self.assertFalse(jh.posting_in_language(ITALIAN, "fr"), "an Italian posting must not be taken for French")
        self.assertFalse(jh.posting_in_language(GERMAN, "nl"))
        self.assertFalse(jh.posting_in_language("zu kurz und knapp", "de"), "short texts are never classified")

    def test_skip_postings_in(self):
        c = cfg(languages={"skip_postings_in": ["de"]})
        self.assertEqual(jh.detail_filter({"description": GERMAN, "location": "Hamburg"}, c), "german-language-posting")
        self.assertIsNone(jh.detail_filter({"description": ENGLISH, "location": "Hamburg"}, c))
        self.assertIsNone(jh.detail_filter({"description": ITALIAN, "location": "Turin"}, c))
        by_name = cfg(languages={"skip_postings_in": ["German"]})
        self.assertEqual(jh.detail_filter({"description": GERMAN, "location": "Hamburg"}, by_name),
                         "german-language-posting")

    def test_required_language(self):
        rx = jh.required_language_re("German")
        for text in ("Fluent German and English", "native German speaker", "German (C1) is expected",
                     "German language required", "sehr gute Deutschkenntnisse", "business fluent in spoken German"):
            self.assertTrue(rx.search(text), text)
        for text in ("Good German is a plus", "German is an advantage", "fluent English; German nice to have",
                     "our German office", "strong German would be beneficial"):
            self.assertFalse(rx.search(text), text)
        self.assertTrue(jh.required_language_re("French").search("Fluent French is mandatory"))
        self.assertFalse(jh.required_language_re("French").search("Fluent German is mandatory"))

    def test_required_and_exempt_location(self):
        c = cfg(languages={"skip_when_required": ["German"], "exempt_locations": ["hometown"]})
        text = ENGLISH + " Fluent German is required."
        self.assertEqual(jh.detail_filter({"description": text, "location": "Munich"}, c), "german-required")
        self.assertIsNone(jh.detail_filter({"description": text, "location": "Hometown, Region"}, c))
        self.assertIsNone(jh.detail_filter({"description": ENGLISH + " German is a plus.", "location": "Munich"}, c))

    def test_required_phrases(self):
        text = ENGLISH + " Nederlands vereist voor deze functie."
        plain = cfg(languages={"skip_when_required": ["Dutch"]})
        self.assertIsNone(jh.detail_filter({"description": text, "location": "Utrecht"}, plain))
        extra = cfg(languages={"skip_when_required": ["Dutch"], "required_phrases": {"Dutch": ["nederlands vereist"]}})
        self.assertEqual(jh.detail_filter({"description": text, "location": "Utrecht"}, extra), "dutch-required")
        empty = cfg(languages={"skip_when_required": ["Dutch"], "required_phrases": {}})
        self.assertIsNone(jh.detail_filter({"description": text, "location": "Utrecht"}, empty))


class LocationRule(Hermetic):
    RULE = {"match": r"united states|\busa\b|new york", "require_salary_min": 200000, "currency": "USD",
            "require_phrase": "sponsor", "reason": "country-needs-salary-and-sponsorship"}

    def test_rule(self):
        c = cfg(location_rules=[self.RULE])
        self.assertEqual(jh.detail_filter({"description": ENGLISH, "location": "New York, United States"}, c),
                         "country-needs-salary-and-sponsorship")
        self.assertEqual(jh.detail_filter({"description": ENGLISH + " Up to $220k.", "location": "New York"}, c),
                         "country-needs-salary-and-sponsorship", "salary without the phrase is not enough")
        self.assertEqual(jh.detail_filter(
            {"description": ENGLISH + " $120,000 and visa sponsorship available.", "location": "New York"}, c),
            "country-needs-salary-and-sponsorship")
        for money in ("$220k", "$200,000", "USD 250.000", "210k usd"):
            rec = {"description": ENGLISH + f" Base {money}; visa sponsorship available.", "location": "New York"}
            self.assertIsNone(jh.detail_filter(rec, c), money)
        self.assertIsNone(jh.detail_filter({"description": ENGLISH, "location": "Lisbon"}, c))

    def test_phrase_only_and_other_currency(self):
        c = cfg(location_rules=[{"match": "london", "require_phrase": "relocation", "reason": "needs-relocation"}])
        self.assertEqual(jh.detail_filter({"description": ENGLISH, "location": "London"}, c), "needs-relocation")
        self.assertIsNone(jh.detail_filter({"description": ENGLISH + " Relocation support.", "location": "London"}, c))
        self.assertEqual(jh.stated_amounts("up to £95,000 or £110k", "GBP", need_salary_word=False), [95000, 110000])


class SalaryFloor(Hermetic):
    def test_amount_parsing(self):
        self.assertEqual(jh.stated_max("Salary: €90,000 per year"), 90000)
        self.assertEqual(jh.stated_max("compensation 120k EUR plus bonus"), 120000)
        self.assertEqual(jh.stated_max("annual salary between 95.000 € and 130.000 €"), 130000)
        self.assertEqual(jh.stated_max("base pay of EUR 140"), 140000)
        self.assertIsNone(jh.stated_max("we raised €120 million in funding from investors last spring, and we are now"
                                        " growing the team across three offices in two countries with a new product line"
                                        " that serves thousands of customers every single day of the week all year"))
        self.assertIsNone(jh.stated_max("no figures here"))
        self.assertEqual(jh.stated_max("salary $180,000", "USD"), 180000)
        self.assertEqual(jh.stated_max("salary CHF 200'000".replace("'", ","), "CHF"), 200000)

    def test_floor_and_country(self):
        c = cfg(salary_floor={"default": 100000, "currency": "EUR", "by_country": {r"\bportugal\b": 70000}})
        low = {"description": "Salary €80,000.", "location": "Vienna, Austria"}
        self.assertEqual(jh.detail_filter(low, c), "salary-below-floor:80000")
        self.assertIsNone(jh.detail_filter(dict(low, location="Lisbon, Portugal"), c))
        self.assertIsNone(jh.detail_filter({"description": "Salary €120,000.", "location": "Vienna"}, c))
        self.assertIsNone(jh.detail_filter({"description": "Great role, salary not stated.", "location": "Vienna"}, c))


class KeywordSkip(Hermetic):
    def test_keyword(self):
        c = cfg(keyword_skips=[{"pattern": "examplecrm", "in_title": True, "min_hits_in_text": 3,
                                "reason": "examplecrm-centred"}])
        self.assertEqual(jh.detail_filter({"title": "Head of ExampleCRM", "description": "x"}, c), "examplecrm-centred")
        self.assertEqual(jh.detail_filter(
            {"title": "Head of Platforms", "description": "ExampleCRM here, examplecrm there, EXAMPLECRM again"}, c),
            "examplecrm-centred")
        self.assertIsNone(jh.detail_filter({"title": "Head of Platforms", "description": "one ExampleCRM mention"}, c))


class Queue(Hermetic):
    def setUp(self):
        super().setUp()
        self.path = self.queue
        self.strong = [{"job_id": "4000000001", "company": "A | Co", "title": "Director", "location": "X",
                        "url": "https://www.linkedin.com/jobs/view/4000000001/"}]
        self.look = [{"job_id": "gh-example-22", "company": "B", "title": "Head", "location": "Y",
                      "url": "https://boards.greenhouse.io/example/jobs/22"}]
        self.verdicts = {"4000000001": {"line": "why one"}, "gh-example-22": {"line": "why\ntwo"}}

    def read(self):
        return slurp(self.path)

    def test_creates_skeleton_and_is_idempotent(self):
        c = cfg()
        self.assertEqual(jh.append_queue("2026-01-15", self.strong, self.look, self.verdicts, c, self.path), 2)
        text = self.read()
        for part in ("## Queue", "### Inbox from the hunt", "## Live", "## Closed"):
            self.assertIn(part, text)
        self.assertLess(text.index("4000000001"), text.index("## Live"), "rows go into the Inbox, before Live")
        self.assertIn("| **A / Co** | Director · X | | why one | new · hunt 2026-01-15 | 🟢 /jd |", text)
        self.assertIn("why two", text)
        self.assertEqual(jh.append_queue("2026-01-16", self.strong, self.look, self.verdicts, c, self.path), 0)
        self.assertEqual(self.read(), text, "a second run with the same ids must not touch the file")

    def test_recommendation_vocabulary(self):
        jh.append_queue("2026-01-15", self.strong, self.look, self.verdicts, cfg(), self.path)
        rows = [ln for ln in self.read().split("\n") if "new · hunt" in ln]
        recs = [ln.split("|")[6].strip() for ln in rows]
        self.assertEqual(recs, ["🟢 /jd", "🟡 triage: /jd or pass"])
        self.assertNotIn("run /jd", self.read())

    def test_row_names_the_day_the_posting_was_saved(self):
        late = [dict(self.look[0], hunt_day="2026-01-12")]
        jh.append_queue("2026-01-15", [], late, self.verdicts, cfg(), self.path)
        self.assertIn("new · hunt 2026-01-12", self.read())

    def test_inserts_after_last_inbox_row_when_inbox_is_not_last(self):
        c = cfg()
        jh.append_queue("2026-01-15", self.strong, [], self.verdicts, c, self.path)
        jh.append_queue("2026-01-16", [], self.look, self.verdicts, c, self.path)
        text = self.read()
        self.assertLess(text.index("4000000001"), text.index("gh-example-22"))
        self.assertLess(text.index("gh-example-22"), text.index("## Live"))
        self.assertEqual(text.count(jh.QUEUE_COLUMNS), 2, "no second Inbox header is added")

    def test_custom_heading_at_end_of_file_and_crlf(self):
        heading = "## Inbox (triage)"
        seed = "# My queue\r\n\r\n" + jh.QUEUE_COLUMNS + "\r\n" + jh.QUEUE_RULE + "\r\n\r\n" + heading + "\r\n\r\n" \
               + jh.QUEUE_COLUMNS + "\r\n" + jh.QUEUE_RULE + "\r\n"
        spit(self.path, seed)
        c = cfg(queue_inbox_heading=heading)
        self.assertEqual(jh.append_queue("2026-01-15", self.strong, self.look, self.verdicts, c, self.path), 2)
        text = self.read()
        self.assertTrue(text.startswith(seed), "existing content is untouched; rows are added after it")
        self.assertNotIn("\n", text.replace("\r\n", ""), "CRLF line endings are preserved")
        self.assertTrue(text.rstrip().endswith("| |"))

    def test_heading_missing_goes_before_live(self):
        spit(self.path, "# Pipeline\n\n## Queue\n\n" + jh.QUEUE_COLUMNS + "\n" + jh.QUEUE_RULE + "\n\n## Live\n\n| a |\n")
        jh.append_queue("2026-01-15", self.strong, [], self.verdicts, cfg(), self.path)
        text = self.read()
        self.assertLess(text.index("### Inbox from the hunt"), text.index("## Live"))
        self.assertLess(text.index("4000000001"), text.index("## Live"))


class CheckOpen(Hermetic):
    TABLE = "\n".join([
        "# Pipeline", "",
        jh.QUEUE_COLUMNS, jh.QUEUE_RULE,
        "| **A** | Director · X | 6.4 | why | new | /cv | [4000000001](https://www.linkedin.com/jobs/view/4000000001/) | |",
        "| **B** | Head · Y | | why | new | /jd | [gh-example-22](https://boards.greenhouse.io/example/jobs/22) | |",
        "| **C** | VP · Z | | why | new | /jd | [careers](https://careers.example.com/jobs/9) | |",
        "| **D** | CTO · W | | no link here | new | /jd | | |",
        "not a table row [x](https://www.linkedin.com/jobs/view/4000000009/)",
    ])

    def test_queue_links(self):
        links = jh.queue_links(self.TABLE)
        self.assertEqual([(lbl, kind) for _, lbl, _, kind in links],
                         [("4000000001", "linkedin"), ("gh-example-22", "greenhouse"), ("careers", "other")])

    def test_url_parsing(self):
        self.assertEqual(linkedin.id_from_url("https://www.linkedin.com/jobs/view/4000000001/?x=1"), "4000000001")
        self.assertEqual(linkedin.id_from_url("https://de.linkedin.com/jobs/view/director-at-example-4000000002"),
                         "4000000002")
        self.assertIsNone(linkedin.id_from_url("https://example.com/jobs/view/1"))
        self.assertEqual(ats.parse_url("https://job-boards.greenhouse.io/example/jobs/7340032"),
                         ("greenhouse", "example", "7340032"))
        self.assertEqual(ats.parse_url("https://jobs.lever.co/example/6ed76ce8-4156-4b60-b120-403538bd66cd/apply"),
                         ("lever", "example", "6ed76ce8-4156-4b60-b120-403538bd66cd"))
        self.assertEqual(ats.parse_url("https://jobs.ashbyhq.com/Example/7458d4e9-da2e-47bd-98cb-adfda43d42b2"),
                         ("ashby", "Example", "7458d4e9-da2e-47bd-98cb-adfda43d42b2"))
        self.assertEqual(ats.parse_url("https://apply.workable.com/example-1/j/81C7EB38FE/"),
                         ("workable", "example-1", "81C7EB38FE"))
        self.assertIsNone(ats.parse_url("https://careers.example.com/jobs/9"))

    def test_closed_page(self):
        self.assertTrue(linkedin.is_closed_page("<figcaption>No longer accepting applications</figcaption>"))
        self.assertFalse(linkedin.is_closed_page("<button>Apply</button>"))

    def test_mark_closed(self):
        idx = self.TABLE.split("\n").index(next(l for l in self.TABLE.split("\n") if "4000000001" in l))
        text, done = jh.mark_closed(self.TABLE, idx, "2026-01-20")
        self.assertTrue(done)
        row = text.split("\n")[idx]
        self.assertIn("| /cv ⚠ closed 2026-01-20 |", row)
        self.assertEqual(len(row.split("|")), 10)
        again, done2 = jh.mark_closed(text, idx, "2026-01-21")
        self.assertFalse(done2)
        self.assertEqual(again, text)
        other, done3 = jh.mark_closed("| a | b | c |", 0, "2026-01-20")
        self.assertFalse(done3)

    def run_check(self, linkedin_enabled, **kw):
        """check_open over TABLE with both sources faked. Returns (printed text, LinkedIn ids requested)."""
        asked = []
        self.patch(jh.li_src, "check_open", lambda job_id, session: (asked.append(job_id), "closed")[1])
        self.patch(jh.ats_src, "check_open", lambda url, session=None, label=None: "open")
        if not os.path.exists(self.queue):
            spit(self.queue, self.TABLE + "\n")
        c = cfg(sources={"linkedin": {"enabled": linkedin_enabled}, "ats": {"companies": []}})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(jh.check_open(c, path=self.queue, delay=0, **kw), 0)
        return out.getvalue(), asked

    def test_linkedin_links_are_not_requested_when_the_source_is_off(self):
        before = slurp(self.queue) if os.path.exists(self.queue) else None
        text, asked = self.run_check(False, mark=True)
        self.assertEqual(asked, [], "no LinkedIn request with the source off")
        self.assertIn("| not checked (LinkedIn source is off) | [4000000001]", text)
        self.assertIn("| open | [gh-example-22]", text)
        self.assertIn("| unknown | [careers]", text)
        self.assertIn("0 closed of 3", text)
        self.assertIn("--include-linkedin", text)
        self.assertIsNone(before)
        self.assertEqual(slurp(self.queue), self.TABLE + "\n", "a link that was not checked is never marked")

    def test_include_linkedin_overrides_the_switch(self):
        text, asked = self.run_check(False, include_linkedin=True)
        self.assertEqual(asked, ["4000000001"])
        self.assertIn("| closed | [4000000001]", text)
        self.assertIn("1 closed of 3", text)
        self.assertNotIn("not checked", text)

    def test_linkedin_links_are_requested_when_the_source_is_on_and_marked(self):
        text, asked = self.run_check(True, mark=True)
        self.assertEqual(asked, ["4000000001"])
        self.assertIn("| closed (marked) | [4000000001]", text)
        self.assertIn("/cv ⚠ closed " + day_ago(0), slurp(self.queue))

    def test_last_check_is_recorded_and_printed(self):
        first, _ = self.run_check(False)
        self.assertIn("Last check: none recorded", first)
        stamp = jh.load_state()["last_check_open"]
        self.assertRegex(stamp, r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")
        self.assertTrue(stamp.startswith(day_ago(0)))
        second, _ = self.run_check(False)
        self.assertIn("Last check: " + stamp, second)
        self.assertTrue(os.path.exists(os.path.join(jh.HUNT_DIR, "state.json")))


class CheckOpenLock(Hermetic):
    """--check-open --mark writes the queue file, and every check writes hunt/state.json: both under
    the hunt lock."""
    TABLE = CheckOpen.TABLE

    def hunt_is_running(self):
        """A fresh lock that is not ours, as a hunt in another process leaves it."""
        spit(jh.LOCK_PATH, "pid 1 started 2026-01-15 06:40:00 (hunt)\n")
        self.assertTrue(jh.lock_is_busy())
        return slurp(jh.LOCK_PATH)

    def check(self, **kw):
        asked = []
        self.patch(jh.li_src, "check_open", lambda job_id, session: (asked.append(job_id), "closed")[1])
        self.patch(jh.ats_src, "check_open", lambda url, session=None, label=None: (asked.append(url), "open")[1])
        spit(self.queue, self.TABLE + "\n")
        c = cfg(sources={"linkedin": {"enabled": True}, "ats": {"companies": []}})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = jh.check_open(c, path=self.queue, delay=0, **kw)
        return code, out.getvalue(), asked

    def test_mark_refuses_to_start_while_a_hunt_is_running(self):
        lock = self.hunt_is_running()
        code, text, asked = self.check(mark=True)
        self.assertEqual(code, 2)
        self.assertIn("A hunt is running", text)
        self.assertIn("without --mark", text)
        self.assertEqual(asked, [], "it fails fast: nothing is requested")
        self.assertEqual(slurp(self.queue), self.TABLE + "\n", "the queue file is not touched")
        self.assertFalse(os.path.exists(jh.STATE_PATH))
        self.assertEqual(slurp(jh.LOCK_PATH), lock, "the hunt's lock is left alone")

    def test_plain_check_runs_beside_a_hunt_but_does_not_write_state(self):
        lock = self.hunt_is_running()
        code, text, asked = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(len(asked), 2, "the check itself runs: it only reads")
        self.assertIn("| closed | [4000000001]", text)
        self.assertIn("1 closed of 3", text)
        self.assertIn("The time of this check was not recorded: a hunt is running", text)
        self.assertFalse(os.path.exists(jh.STATE_PATH), "no state write while a hunt holds the lock")
        self.assertEqual(slurp(self.queue), self.TABLE + "\n")
        self.assertEqual(slurp(jh.LOCK_PATH), lock)

    def test_mark_holds_the_lock_for_the_whole_check(self):
        during = []
        self.patch(jh.requests, "Session", lambda: during.append((os.path.exists(jh.LOCK_PATH), jh.acquire_lock())))
        code, text, _ = self.check(mark=True)
        self.assertEqual(code, 0)
        self.assertEqual(during, [(True, False)], "the lock is held before the first request, and a hunt is refused")
        self.assertIn("| closed (marked) | [4000000001]", text)
        self.assertFalse(os.path.exists(jh.LOCK_PATH), "and is released at the end")
        self.assertNotIn("not recorded", text)
        self.assertTrue(jh.load_state()["last_check_open"].startswith(day_ago(0)))

    def test_plain_check_takes_the_lock_only_to_write_state(self):
        during, at_write = [], []
        self.patch(jh.requests, "Session", lambda: during.append(os.path.exists(jh.LOCK_PATH)))
        real = jh.update_state
        self.patch(jh, "update_state", lambda **kw: (at_write.append(os.path.exists(jh.LOCK_PATH)), real(**kw))[1])
        code, text, _ = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(during, [False], "reading needs no lock")
        self.assertEqual(at_write, [True], "the state file is written under the lock")
        self.assertFalse(os.path.exists(jh.LOCK_PATH))
        self.assertIn("last_check_open", jh.load_state())

    def test_stale_lock_of_a_crashed_run_is_taken_over(self):
        self.hunt_is_running()
        old = jh.time.time() - (jh.LOCK_STALE_MINUTES + 5) * 60
        os.utime(jh.LOCK_PATH, (old, old))
        self.assertFalse(jh.lock_is_busy())
        code, text, _ = self.check(mark=True)
        self.assertEqual(code, 0)
        self.assertIn("(marked)", text)
        self.assertFalse(os.path.exists(jh.LOCK_PATH))

    def test_missing_queue_file_releases_the_lock(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = jh.check_open(cfg(), mark=True, path=os.path.join(self.dir, "no-such-queue.md"))
        self.assertEqual(code, 1)
        self.assertIn("No queue file", out.getvalue())
        self.assertFalse(os.path.exists(jh.LOCK_PATH))

    def test_lock_file_names_its_holder(self):
        self.assertTrue(jh.acquire_lock(what="check-open --mark"))
        self.assertIn("(check-open --mark)", slurp(jh.LOCK_PATH))
        self.assertFalse(jh.lock_is_busy(), "our own lock is not 'busy'")
        jh.release_lock()
        self.assertTrue(jh.acquire_lock())
        self.assertIn("(hunt)", slurp(jh.LOCK_PATH))


class Wording(Hermetic):
    def test_plural(self):
        self.assertEqual(jh.plural(1, "posting"), "1 posting")
        self.assertEqual(jh.plural(0, "posting"), "0 postings")
        self.assertEqual(jh.plural(2, "posting"), "2 postings")
        self.assertEqual(jh.plural(1, "entry", "entries"), "1 entry")
        self.assertEqual(jh.plural(3, "entry", "entries"), "3 entries")
        self.assertEqual(jh.plural(1, "batch", "batches"), "1 batch")
        self.assertEqual(jh.pick(1, "was", "were"), "was")
        self.assertEqual(jh.pick(0, "was", "were"), "were")
        self.assertEqual(jh.pick(5, "it", "them"), "them")


class Retention(Hermetic):
    def test_only_old_filtered_folders_are_removed(self):
        old, edge, recent = day_ago(31), day_ago(30), day_ago(10)
        for d in (old, edge, recent):
            spit(os.path.join(jh.HUNT_DIR, d, "filtered", "f.json"), "{}")
            spit(os.path.join(jh.HUNT_DIR, d, "kept.json"), "{}")
            spit(os.path.join(jh.HUNT_DIR, d, "kept.md"), "text")
        spit(os.path.join(jh.HUNT_DIR, "notes", "filtered", "mine.json"), "{}")
        spit(os.path.join(jh.HUNT_DIR, "filtered", "stray.json"), "{}")
        self.assertEqual(jh.prune_filtered_folders(cfg()), 1)
        left = sorted(tree(jh.HUNT_DIR))
        self.assertNotIn(os.path.join(old, "filtered", "f.json"), left)
        for keep in (os.path.join(old, "kept.json"), os.path.join(old, "kept.md"),
                     os.path.join(edge, "filtered", "f.json"), os.path.join(recent, "filtered", "f.json"),
                     os.path.join("notes", "filtered", "mine.json"), os.path.join("filtered", "stray.json")):
            self.assertIn(keep, left)
        self.assertEqual(jh.prune_filtered_folders(cfg()), 0, "nothing left to remove")

    def test_null_or_zero_keeps_every_filtered_folder(self):
        spit(os.path.join(jh.HUNT_DIR, day_ago(400), "filtered", "f.json"), "{}")
        for value in (None, 0, "soon", -3):
            self.assertEqual(jh.prune_filtered_folders(cfg(retention_days=value)), 0, value)
        self.assertEqual(jh.prune_filtered_folders(cfg(retention_days=365)), 1)

    def seen(self):
        old, recent = day_ago(100), day_ago(5)
        return {
            "f-old": {"day": old, "status": "filtered", "reason": "title-level"},
            "d-old": {"day": old, "status": "duplicate", "duplicate_of": "x"},
            "e-old": {"day": old, "status": "expired"},
            "c-old": {"day": old, "status": "candidate"},
            "s-old": {"day": old, "status": "screened", "verdict": "skip"},
            "p-old": {"day": old, "status": "pending"},
            "m-old": {"day": old, "status": "manual"},
            "f-new": {"day": recent, "status": "filtered", "reason": "title-level"},
            "f-undated": {"status": "filtered", "reason": "title-level"},
        }

    def test_seen_is_kept_whole_by_default(self):
        seen = self.seen()
        self.assertIsNone(cfg()["seen_retention_days"])
        for value in (None, 0, "x"):
            self.assertEqual(jh.prune_seen(seen, cfg(seen_retention_days=value)), 0)
        self.assertEqual(seen, self.seen())

    def test_seen_retention_never_touches_candidates_screened_or_pending(self):
        seen = self.seen()
        self.assertEqual(jh.prune_seen(seen, cfg(seen_retention_days=60)), 3)
        self.assertEqual(sorted(seen), ["c-old", "f-new", "f-undated", "m-old", "p-old", "s-old"])
        self.assertEqual(jh.prune_seen(seen, cfg(seen_retention_days=60)), 0)
        self.assertEqual(jh.prune_seen(self.seen(), cfg(seen_retention_days=365)), 0, "nothing is that old")


class LinkedInOpenCheck(Hermetic):
    """A public (logged-out) page never prints "Not currently accepting applications".
    A paused posting only loses its apply button."""
    FILLER = "<div class='description'>" + "text " * 600 + "</div>"

    def status(self, page=None, error=None):
        def fetch(job_id, session, retries=4):
            if error:
                raise RuntimeError(error)
            return page
        self.patch(linkedin.lj, "fetch", fetch)
        return linkedin.check_open("4000000001", None)

    def test_page_with_an_apply_button_is_open(self):
        for cls in ("top-card-layout__cta--primary", "apply-link-offsite", "apply-link-onsite"):
            self.assertEqual(self.status(f"<a class='{cls}'>Apply</a>" + self.FILLER), "open", cls)

    def test_page_without_an_apply_button_is_closed(self):
        self.assertEqual(self.status("<h1>Head of Platform</h1>" + self.FILLER), "closed")

    def test_explicit_closed_text_wins(self):
        page = "<a class='apply-link-offsite'>Apply</a><figcaption>No longer accepting applications</figcaption>"
        self.assertEqual(self.status(page + self.FILLER), "closed")

    def test_short_page_and_errors(self):
        self.assertEqual(self.status("<html>blocked</html>"), "unknown", "a stub page proves nothing")
        self.assertEqual(self.status(error="HTTP 404"), "closed")
        self.assertEqual(self.status(error="HTTP 429"), "unknown")


class JdScraper(Hermetic):
    def test_no_cookie_is_ever_sent(self):
        self.assertNotIn("cookie", inspect.signature(lj.fetch).parameters)
        sent = {}

        class Reply:
            status_code = 200
            text = "<html>posting</html>"

        class Session:
            def get(self, url, headers=None, timeout=None):
                sent.update(url=url, headers=dict(headers or {}))
                return Reply()
        self.assertEqual(lj.fetch("4000000001", Session()), "<html>posting</html>")
        self.assertTrue(sent["url"].endswith("/jobPosting/4000000001"))
        self.assertNotIn("cookie", {k.lower() for k in sent["headers"]})

    def test_cookie_option_is_gone(self):
        self.patch(sys, "argv", ["linkedin_jd_scraper.py", "--cookie", "x", "--url",
                                 "https://www.linkedin.com/jobs/view/4000000001/"])
        with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as stop:
            lj.main()
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("unrecognized arguments: --cookie", err.getvalue())


class AtsHelpers(Hermetic):
    def test_html_to_text(self):
        raw = "&lt;p&gt;Lead the &lt;strong&gt;platform&lt;/strong&gt; team&lt;/p&gt;&lt;ul&gt;&lt;li&gt;Build&lt;/li&gt;&lt;li&gt;Run&lt;/li&gt;&lt;/ul&gt;"
        self.assertEqual(ats.html_to_text(raw), "Lead the platform team\n\n- Build\n- Run")
        self.assertEqual(ats.html_to_text(""), "")

    def test_ids(self):
        self.assertEqual(ats.make_id("greenhouse", "Example", 22), "gh-example-22")
        self.assertTrue(ats.needs_detail({"source": "workable", "description": ""}))
        self.assertFalse(ats.needs_detail({"source": "greenhouse", "description": ""}))
        with self.assertRaises(ValueError):
            ats.list_jobs({"ats": "unknown", "board": "x"})


class LeverRegions(Hermetic):
    JOB = "6ed76ce8-4156-4b60-b120-403538bd66cd"

    def fake_get(self):
        asked = []

        def _get(url, session=None):
            asked.append(url)
            return [{"id": self.JOB, "text": "Head of Operations", "categories": {"location": "Lyon"},
                     "hostedUrl": f"https://jobs.eu.lever.co/example/{self.JOB}", "descriptionPlain": "Build the team."}]
        self.patch(ats, "_get", _get)
        return asked

    def test_api_url(self):
        self.assertEqual(ats.lever_api_url("example"), "https://api.lever.co/v0/postings/example?mode=json")
        self.assertEqual(ats.lever_api_url("example", None), "https://api.lever.co/v0/postings/example?mode=json")
        self.assertEqual(ats.lever_api_url("example", "eu"), "https://api.eu.lever.co/v0/postings/example?mode=json")
        self.assertEqual(ats.lever_api_url("example", " EU "), "https://api.eu.lever.co/v0/postings/example?mode=json")
        self.assertEqual(ats.lever_api_url("example", "global"), "https://api.lever.co/v0/postings/example?mode=json")

    def test_region_of_a_link(self):
        self.assertEqual(ats.url_region(f"https://jobs.eu.lever.co/example/{self.JOB}"), "eu")
        self.assertIsNone(ats.url_region(f"https://jobs.lever.co/example/{self.JOB}"))
        self.assertIsNone(ats.url_region(""))
        self.assertEqual(ats.parse_url(f"https://jobs.eu.lever.co/example/{self.JOB}/apply"),
                         ("lever", "example", self.JOB))

    def test_watchlist_entry_with_region(self):
        asked = self.fake_get()
        jobs = ats.list_jobs({"ats": "lever", "board": "example", "region": "eu", "name": "Example"})
        self.assertEqual(asked, ["https://api.eu.lever.co/v0/postings/example?mode=json"])
        self.assertEqual(jobs[0]["job_id"], "lv-example-" + self.JOB)
        self.assertEqual(jobs[0]["company"], "Example")
        ats.list_jobs({"ats": "lever", "board": "example"})
        self.assertEqual(asked[-1], "https://api.lever.co/v0/postings/example?mode=json")

    def test_open_check_follows_the_link_region(self):
        asked = self.fake_get()
        cache = {}
        self.assertEqual(ats.check_open(f"https://jobs.eu.lever.co/example/{self.JOB}", None, cache), "open")
        self.assertEqual(ats.check_open("https://jobs.eu.lever.co/example/00000000-0000-0000-0000-000000000000",
                                        None, cache), "closed")
        self.assertEqual(asked, ["https://api.eu.lever.co/v0/postings/example?mode=json"], "one request per board")
        self.assertEqual(ats.check_open(f"https://jobs.lever.co/example/{self.JOB}", None, cache), "open")
        self.assertEqual(asked[-1], "https://api.lever.co/v0/postings/example?mode=json")


class Config(Hermetic):
    def example(self):
        with open(os.path.join(SCRAPER, "hunt-config.example.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_comments_and_defaults(self):
        c = jh.apply_defaults({"_comment": "x", "keywords": {"_comment": "y", "A": ["CTO"]},
                               "sources": {"ats": {"companies": [{"ats": "lever", "board": "example"}]}}})
        self.assertNotIn("_comment", c)
        self.assertEqual(c["keywords"], {"A": ["CTO"]})
        self.assertFalse(c["sources"]["linkedin"]["enabled"], "LinkedIn is opt-in")
        self.assertEqual(c["queue_file"], "pipeline.md")
        self.assertEqual(len(c["sources"]["ats"]["companies"]), 1)

    def test_code_defaults(self):
        c = cfg()
        self.assertEqual(c["max_detail_fetches"], 150)
        self.assertEqual(c["max_screen_per_run"], 40)
        self.assertFalse(c["screen_enabled"])
        self.assertEqual(c["screen_model"], "")
        self.assertEqual(c["claude_path"], "")
        self.assertEqual(c["hours_once"], 0)

    def test_screen_cap(self):
        self.assertEqual(jh.screen_cap(jh.apply_defaults({})), 40, "key absent: 40")
        self.assertIsNone(jh.screen_cap(jh.apply_defaults({"max_screen_per_run": None})), "null: no cap")
        self.assertIsNone(jh.screen_cap(jh.apply_defaults({"max_screen_per_run": 0})), "0: no cap")
        self.assertEqual(jh.screen_cap(jh.apply_defaults({"max_screen_per_run": 20})), 20)
        self.assertIsNone(jh.screen_cap(jh.apply_defaults({"max_screen_per_run": "many"})))

    def test_example_config_is_valid(self):
        c = jh.apply_defaults(self.example())
        self.assertFalse(c["sources"]["linkedin"]["enabled"])
        for key in ("title_require", "title_domain_require"):
            re.compile(c[key])
        for pat in c["title_skip"]:
            re.compile(pat)
        for rule in c["location_rules"]:
            re.compile(rule["match"])
        for rule in c["keyword_skips"]:
            re.compile(rule["pattern"])
        for pat in (c["salary_floor"].get("by_country") or {}):
            re.compile(pat)
        self.assertIsNone(jh.detail_filter({"title": "Director of Engineering", "description": ENGLISH,
                                            "location": "Lisbon, Portugal"}, c))
        self.assertIsNone(jh.title_filter({"title": "Director of Engineering"}, c))

    def test_example_config_and_code_defaults_agree(self):
        raw = jh._strip_comments(self.example())
        self.assertEqual(sorted(k for k in raw if k not in jh.DEFAULTS), [], "a key the script does not know")
        self.assertEqual(sorted(k for k in jh.DEFAULTS if k not in raw), [], "a key the example does not show")
        for key in ("hours", "hours_once", "max_detail_fetches", "detail_delay", "max_pages_per_search",
                    "search_delay", "screen_enabled", "screen_batch_size", "max_screen_per_run", "screen_model",
                    "claude_path", "queue_file", "queue_inbox_heading", "retention_days", "seen_retention_days"):
            self.assertEqual(raw[key], jh.DEFAULTS[key], key)
        self.assertEqual(raw["retention_days"], 30)
        self.assertIsNone(raw["seen_retention_days"], "the example keeps every entry of seen.json")
        self.assertEqual(raw["languages"]["required_phrases"], {})
        self.assertFalse(raw["sources"]["linkedin"]["enabled"])
        self.assertTrue(any(co.get("region") == "eu" for co in raw["sources"]["ats"]["companies"]),
                        "the example shows an EU-hosted Lever board")
        self.assertEqual(sorted({co["ats"] for co in raw["sources"]["ats"]["companies"]}), sorted(ats.ADAPTERS),
                         "the example shows one entry for every supported system")
        self.assertTrue(any("." in co["board"] for co in raw["sources"]["ats"]["companies"] if co["ats"] == "teamtailor"),
                        "and a Teamtailor career site on the company's own domain")
        for co in raw["sources"]["ats"]["companies"]:
            if co["ats"] == "personio":
                ats.personio_base(co["board"])
            if co["ats"] == "teamtailor":
                ats.teamtailor_base(co["board"])
        self.assertTrue(raw["location_rules"][0]["only_if_all_locations_match"], "the example shows the option")
        c = jh.apply_defaults(self.example())
        self.assertIsNone(jh.detail_filter({"description": ENGLISH, "location": "Portugal; Spain; United States"}, c))
        self.assertEqual(jh.detail_filter({"description": ENGLISH, "location": "Austin, Texas, United States"}, c),
                         "us-without-salary-and-sponsorship")

    def test_prompt_is_generic_and_carries_the_criteria(self):
        prompt = jh.build_prompt([{"job_id": "1", "url": "u", "title": "T", "description": "D"}], cfg())
        self.assertIn("# CANDIDATE PROFILE", prompt)
        self.assertIn("# SCREENING CRITERIA", prompt)
        self.assertIn('"verdict": "strong|look|skip"', prompt)
        self.assertIn("Synthetic profile. Sam Example", prompt)
        self.assertIn("Synthetic criteria. Head of Operations roles only.", prompt)


class ScreenSwitch(Hermetic):
    class Args:
        def __init__(self, screen=False, screen_only=False, no_screen=False):
            self.screen, self.screen_only, self.no_screen = screen, screen_only, no_screen

    def test_flag_or_config_turns_it_on(self):
        on, off = cfg(screen_enabled=True), cfg()
        self.assertFalse(jh.want_screen(self.Args(), off), "default: off")
        self.assertTrue(jh.want_screen(self.Args(screen=True), off), "--screen")
        self.assertTrue(jh.want_screen(self.Args(), on), "screen_enabled in the config, no flag")
        self.assertTrue(jh.want_screen(self.Args(screen_only=True), off))

    def test_no_screen_always_wins(self):
        on = cfg(screen_enabled=True)
        self.assertFalse(jh.want_screen(self.Args(no_screen=True), on))
        self.assertFalse(jh.want_screen(self.Args(screen=True, no_screen=True), on))


class HoursOnce(Hermetic):
    def write_config(self, **keys):
        spit(jh.CONFIG_PATH, json.dumps(dict({"hours": 48}, **keys), indent=2))
        return slurp(jh.CONFIG_PATH)

    def bump_config_mtime(self):
        later = os.path.getmtime(jh.CONFIG_PATH) + 60
        os.utime(jh.CONFIG_PATH, (later, later))

    def test_used_once_and_the_config_is_never_written(self):
        before = self.write_config(hours_once=96)
        stamp = os.path.getmtime(jh.CONFIG_PATH)
        raw = jh.load_raw_config()
        self.assertEqual(jh.take_hours_once(raw), 96)
        self.assertIsNone(jh.take_hours_once(raw), "the same saved config does not trigger it twice")
        self.assertEqual(slurp(jh.CONFIG_PATH), before)
        self.assertEqual(os.path.getmtime(jh.CONFIG_PATH), stamp)
        used = jh.load_state()["hours_once_used"]
        self.assertEqual(used["value"], 96)
        self.assertTrue(used["used"].startswith(day_ago(0)))

    def test_saving_the_config_again_arms_it_again(self):
        self.write_config(hours_once=96)
        self.assertEqual(jh.take_hours_once(jh.load_raw_config()), 96)
        self.bump_config_mtime()
        self.assertEqual(jh.take_hours_once(jh.load_raw_config()), 96)
        self.assertIsNone(jh.take_hours_once(jh.load_raw_config()))

    def test_absent_zero_or_nonsense_means_off(self):
        self.write_config()
        for raw in ({}, {"hours_once": 0}, {"hours_once": None}, {"hours_once": "soon"}, {"hours_once": -5}):
            self.assertIsNone(jh.take_hours_once(raw), raw)
        self.assertFalse(os.path.exists(jh.STATE_PATH), "nothing to remember, nothing written")

    def test_state_file_keeps_other_keys_and_survives_garbage(self):
        jh.update_state(last_check_open="2026-01-15 07:00")
        self.write_config(hours_once=72)
        jh.take_hours_once(jh.load_raw_config())
        state = jh.load_state()
        self.assertEqual(state["last_check_open"], "2026-01-15 07:00")
        self.assertEqual(state["hours_once_used"]["value"], 72)
        self.assertEqual([f for f in os.listdir(jh.HUNT_DIR) if f.endswith(".tmp")], [], "no temp file left behind")
        spit(jh.STATE_PATH, "not json")
        self.assertEqual(jh.load_state(), {})

    def run_main(self, *argv):
        seen = {}

        def fake_run(args, cfg, do_screen):
            seen.update(hours=cfg["hours"], do_screen=do_screen, locked=os.path.exists(jh.LOCK_PATH))
            return 0
        self.patch(jh, "run", fake_run)
        self.patch(sys, "argv", ["job_hunter.py", *argv])
        self.assertEqual(jh.main(), 0)
        self.assertTrue(seen["locked"], "the run holds the lock")
        self.assertFalse(os.path.exists(jh.LOCK_PATH), "and releases it")
        return seen

    def test_main_uses_the_wide_window_for_one_run(self):
        before = self.write_config(hours_once=96)
        self.assertEqual(self.run_main()["hours"], 96)
        self.assertEqual(self.run_main()["hours"], 48)
        self.assertEqual(slurp(jh.CONFIG_PATH), before, "main() never rewrites the config")
        self.assertIn("hours_once", self.log_text())

    def test_main_hours_flag_wins_and_does_not_use_it_up(self):
        self.write_config(hours_once=96)
        self.assertEqual(self.run_main("--hours", "24")["hours"], 24)
        self.assertEqual(self.run_main()["hours"], 96)

    def test_main_screen_only_does_not_use_it_up(self):
        self.write_config(hours_once=96)
        self.run_main("--screen-only")
        self.assertEqual(self.run_main()["hours"], 96)

    def test_main_screening_switch(self):
        self.write_config()
        self.assertFalse(self.run_main()["do_screen"])
        self.assertTrue(self.run_main("--screen")["do_screen"])
        self.write_config(screen_enabled=True)
        self.assertTrue(self.run_main()["do_screen"], "screen_enabled in the config, no flag")
        self.assertFalse(self.run_main("--no-screen")["do_screen"])
        self.assertFalse(self.run_main("--screen", "--no-screen")["do_screen"])

    def test_main_refuses_screen_only_with_no_screen(self):
        self.write_config()
        self.patch(sys, "argv", ["job_hunter.py", "--screen-only", "--no-screen"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
            jh.main()
        self.assertEqual(stop.exception.code, 2)


class EndToEnd(Hermetic):
    """The whole run with the network and the model replaced by fakes, in a temp workspace."""

    class Args:
        screen_only = False

    class ScreenOnly:
        screen_only = True

    def setUp(self):
        super().setUp()

        def card(i, title):
            return {"job_id": str(i), "title": title, "company": f"Co {i}", "location": "Lisbon",
                    "date": "2026-01-15", "url": f"https://www.linkedin.com/jobs/view/{i}/", "source": "linkedin",
                    "category": "A", "hits": ["A:kw@loc"]}
        self.card = card
        self.cards = {str(i): card(i, t) for i, t in ((4000000001, "Director of Engineering"),
                                                      (4000000002, "Head of Platform"),
                                                      (4000000003, "Junior Engineer"),
                                                      (4000000004, "Director of Engineering, Data"))}
        self.patch(jh.li_src, "search",
                   lambda cfg, session, log: (dict(self.cards), [("A", "kw", "loc", len(self.cards))]))

        def detail(job_id, session):
            rec = {k: "" for k in jh.lj.CSV_FIELDS}
            rec["description"] = GERMAN if job_id == "4000000004" else ENGLISH
            return rec
        self.patch(jh.li_src, "fetch_detail", detail)
        self.patch(jh, "collect_ats", lambda cfg, session: ({"gh-example-7": {
            "job_id": "gh-example-7", "source": "greenhouse", "board": "example", "ext_id": "7",
            "title": "VP Engineering", "company": "Example", "location": "Remote, Europe",
            "url": "https://boards.greenhouse.io/example/jobs/7", "date": "2026-01-14",
            "description": ENGLISH, "category": "W_watchlist", "hits": ["W_watchlist:greenhouse:example"]}},
            [("W_watchlist", "Example", "greenhouse", 1)]))
        self.prompts = []

        def model(prompt, cfg):
            self.prompts.append(prompt)
            return [{"id": "4000000001", "verdict": "strong", "line": "fits", "flags": ["a"]},
                    {"id": "gh-example-7", "verdict": "look", "line": "maybe", "flags": []},
                    {"id": "4000000002", "verdict": "skip", "line": "no", "flags": []}], 0.01
        self.patch(jh, "run_claude", model)
        self.cfg = cfg(title_require="director|head|vp", languages={"skip_postings_in": ["de"]},
                       detail_delay=0, search_delay=0, queue_file=self.queue,
                       sources={"linkedin": {"enabled": True},
                                "ats": {"companies": [{"ats": "greenhouse", "board": "example"}]}})
        self.day = day_ago(0)

    def seen(self):
        return json.loads(slurp(jh.SEEN_PATH))

    def digest(self):
        return slurp(os.path.join(jh.DIGEST_DIR, f"{self.day}.md"))

    def go(self, args=None, screen=True, config=None):
        self.assertTrue(jh.acquire_lock())
        try:
            self.assertEqual(jh.run(args or self.Args, config or self.cfg, screen), 0)
        finally:
            jh.release_lock()

    def test_full_run(self):
        self.assertTrue(jh.acquire_lock())
        self.assertFalse(jh.acquire_lock(), "a second instance must be refused while the lock is fresh")
        self.assertEqual(jh.run(self.Args, self.cfg, True), 0)
        jh.release_lock()
        self.assertFalse(os.path.exists(jh.LOCK_PATH))
        seen = self.seen()
        self.assertEqual(seen["4000000003"]["reason"], "title-level")
        self.assertEqual(seen["4000000004"]["reason"], "german-language-posting")
        self.assertEqual(seen["4000000001"]["verdict"], "strong")
        self.assertEqual(seen["gh-example-7"]["verdict"], "look")
        digest = self.digest()
        self.assertIn("3 screened · **1 strong · 1 worth a look**", digest)
        self.assertIn("german-language-posting", digest)
        self.assertIn("**title-level** (1)", digest)
        self.assertNotIn("--screen-only", digest, "nothing was left unscreened, so no reminder")
        self.assertTrue(os.path.exists(os.path.join(jh.HUNT_DIR, self.day, "gh-example-7.json")))
        queue = slurp(self.queue)
        self.assertIn("[4000000001]", queue)
        self.assertIn("[gh-example-7](https://boards.greenhouse.io/example/jobs/7)", queue)
        self.assertNotIn("4000000002", queue, "skips never enter the queue")
        self.assertIn("HUNT " + self.day, slurp(jh.SCREENING_LOG))
        self.assertFalse(os.path.exists(jh.CONFIG_PATH), "a run never creates or writes the config")
        # second run: everything is known, nothing new, the queue is untouched
        self.go()
        self.assertEqual(slurp(self.queue), queue)

    def test_rule_filtered_postings_are_saved_for_the_dry_run(self):
        self.go()
        folder = os.path.join(jh.HUNT_DIR, self.day, "filtered")
        self.assertEqual(os.listdir(folder), ["4000000004.json"], "only postings dropped by a rule filter")
        rec = json.loads(slurp(os.path.join(folder, "4000000004.json")))
        self.assertEqual(rec["reason"], "german-language-posting")
        self.assertEqual(rec["description"], GERMAN)
        kept = json.loads(slurp(os.path.join(jh.HUNT_DIR, self.day, "4000000001.json")))
        self.assertEqual(sorted(k for k in rec if k != "reason"), sorted(kept), "same record shape plus the reason")
        ids, _ = jh.known_ids_and_keys(self.seen())
        self.assertNotIn("filtered", ids)

    def test_second_seat_with_a_known_company_and_title_is_recorded_as_a_duplicate(self):
        self.go()
        queue = slurp(self.queue)
        calls = len(self.prompts)
        self.cards["4000000009"] = dict(self.card(4000000009, "Director of Engineering"), company="Co 4000000001")
        self.go()
        entry = self.seen()["4000000009"]
        self.assertEqual(entry["status"], "duplicate")
        self.assertEqual(entry["duplicate_of"], "4000000001")
        self.assertEqual(len(self.prompts), calls, "a duplicate is never screened")
        self.assertEqual(slurp(self.queue), queue)
        self.assertIn("**duplicate** (1): Director of Engineering — Co 4000000001 (4000000009)", self.digest())
        self.assertIn("1 new · 1 filtered", self.digest())
        self.assertIn("1 duplicate of a known company and title recorded", self.log_text())
        self.assertIn("(including 1 duplicate)", self.log_text())
        self.assertFalse(os.path.exists(os.path.join(jh.HUNT_DIR, self.day, "4000000009.json")))
        # third run: the id is known now, it is not counted again
        logged = len(self.logged)
        self.go()
        self.assertNotIn("duplicate", "\n".join(self.logged[logged:]))

    def test_duplicate_of_a_role_in_the_jd_log(self):
        spit(jh.JD_LOG, "# JD Analysis Log\n\n| Date | Company | Role | Recommendation | Applied? | Notes |\n"
                        "|---|---|---|---|---|---|\n| 2026-01-02 | Example | VP Engineering | Pass | — | |\n")
        self.go()
        entry = self.seen()["gh-example-7"]
        self.assertEqual((entry["status"], entry["duplicate_of"]), ("duplicate", "jd-log.md"))
        self.assertNotIn("gh-example-7", slurp(self.queue))

    def test_known_ids_come_from_the_sandbox_records(self):
        spit(os.path.join(jh.JOBS_DIR, "4000000002.md"), "# saved by /screen\n")
        spit(jh.JOBS_CSV, "job_id,company,title\n4000000050,Co 4000000001,Director of Engineering\n")
        spit(jh.SCREENING_LOG, "| 1 | X | Y (4000000004) | Z | skip | no |\n")
        ids, keys = jh.known_ids_and_keys({})
        self.assertEqual(ids, {"4000000002", "4000000050", "4000000004"})
        self.assertEqual(keys, {("co 4000000001", "director of engineering"): "4000000050"})

    def test_run_without_screening_says_so_in_the_digest(self):
        self.go(screen=False)
        digest = self.digest()
        heading = next(ln for ln in digest.split("\n") if ln.startswith("## Run"))
        self.assertTrue(heading.endswith("5 new · 2 filtered · 3 candidates (not screened)"), heading)
        self.assertNotIn("screened ·", heading)
        self.assertNotIn("strong", heading)
        self.assertIn("Not screened — read by hand", digest)
        self.assertEqual(self.prompts, [], "no model call")
        self.assertFalse(os.path.exists(self.queue), "nothing is queued without a verdict")
        self.assertEqual(self.seen()["4000000001"]["status"], "candidate")

    def test_screen_only_picks_up_what_an_earlier_run_left(self):
        self.go(screen=False)
        self.go(self.ScreenOnly)
        seen = self.seen()
        self.assertEqual(seen["4000000001"]["verdict"], "strong")
        self.assertEqual(seen["4000000002"]["status"], "screened")
        self.assertIn(f"(screen-only) · 0 cards · 3 new · 0 filtered · 3 screened", self.digest())
        self.assertIn("new · hunt " + self.day, slurp(self.queue))
        self.assertIn("--screen-only", slurp(jh.SCREENING_LOG))
        self.assertIn("3 unscreened candidates saved in the last 7 days", self.log_text())
        calls = len(self.prompts)
        self.go(self.ScreenOnly)
        self.assertEqual(len(self.prompts), calls, "nothing is screened twice")

    def test_screen_only_covers_seven_days_newest_first_and_honours_the_cap(self):
        recent, old = day_ago(3), day_ago(9)
        seen = {}
        for jid, d, date in (("r1", recent, "2026-01-10"), ("r2", recent, "2026-01-12"),
                             ("t1", self.day, "2026-01-01"), ("o1", old, "2026-01-14")):
            rec = dict(self.card(1, "Head of Platform"), job_id=jid, date=date, description=ENGLISH, company=jid)
            spit(os.path.join(jh.HUNT_DIR, d, f"{jid}.json"), json.dumps(rec))
            seen[jid] = {"day": d, "status": "candidate", "company": jid, "title": "Head of Platform"}
        seen["gone"] = {"day": recent, "status": "candidate", "company": "gone", "title": "No saved file"}
        seen["done"] = {"day": recent, "status": "screened", "verdict": "skip", "company": "d", "title": "t"}
        jh.save_seen(seen)
        self.assertEqual([jid for _, jid, _ in jh.unscreened_backlog(seen)], ["t1", "r2", "r1"])
        calls = self.fake_model("look")
        self.go(self.ScreenOnly, config=dict(self.cfg, max_screen_per_run=2))
        self.assertEqual(calls, [["t1", "r2"]], "today first, then the newer posting of the older day")
        after = self.seen()
        self.assertEqual(after["t1"]["status"], "screened")
        self.assertEqual(after["r2"]["status"], "screened")
        self.assertEqual(after["r1"]["status"], "candidate", "over the cap: stays for the next --screen-only")
        self.assertEqual(after["o1"]["status"], "candidate", "older than seven days: left alone")
        self.assertIn("new · hunt " + recent, slurp(self.queue))
        self.go(self.ScreenOnly, config=dict(self.cfg, max_screen_per_run=2))
        self.assertEqual(calls[-1], ["r1"])

    def test_normal_run_reports_what_it_left_unscreened(self):
        calls = self.fake_model("look")
        self.go(config=dict(self.cfg, max_screen_per_run=1))
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(calls[0]), 1)
        note = "2 postings of this run were left unscreened (2 saved and unscreened in the last 7 days)"
        self.assertIn(note, self.log_text())
        self.assertIn("run --screen-only", self.log_text())
        self.assertIn(note, self.digest())
        self.assertIn("job_hunter.py --screen-only", self.digest())
        self.assertIn("· 2 unscreened", self.digest())

    def test_failed_model_call_is_reported_and_recoverable(self):
        def broken(prompt, cfg):
            raise RuntimeError("claude exit 1")
        self.patch(jh, "run_claude", broken)
        self.go()
        self.assertIn("SCREEN FAILED", self.log_text())
        self.assertIn("3 postings of this run were left unscreened", self.digest())
        calls = self.fake_model("strong")
        self.go(self.ScreenOnly)
        self.assertEqual(sorted(calls[0]), ["4000000001", "4000000002", "gh-example-7"])
        self.assertEqual(self.seen()["4000000002"]["verdict"], "strong")

    def test_stale_lock_is_taken_over(self):
        os.makedirs(jh.HUNT_DIR, exist_ok=True)
        with open(jh.LOCK_PATH, "w") as fh:
            fh.write("pid 1")
        old = jh.time.time() - (jh.LOCK_STALE_MINUTES + 5) * 60
        os.utime(jh.LOCK_PATH, (old, old))
        self.assertTrue(jh.acquire_lock())

    def test_screen_cap(self):
        calls = self.fake_model("look")
        cands = [{"job_id": "1", "url": "u"}, {"job_id": "2", "url": "u"}]
        verdicts, _ = jh.screen(cands, dict(self.cfg, max_screen_per_run=1))
        self.assertEqual(calls, [["1"]])
        self.assertEqual(verdicts["1"]["verdict"], "look")
        self.assertEqual(verdicts["2"]["verdict"], "unscreened")
        self.assertIn("over the cap of 1 screened posting per run", verdicts["2"]["line"])
        self.assertIn("--screen-only", verdicts["2"]["line"])
        calls.clear()
        many = [{"job_id": str(i), "url": "u"} for i in range(45)]
        verdicts, _ = jh.screen(many, cfg(screen_batch_size=50))
        self.assertEqual(sum(v["verdict"] == "unscreened" for v in verdicts.values()), 5, "key absent: cap of 40")
        verdicts, _ = jh.screen(many, cfg(screen_batch_size=50, max_screen_per_run=None))
        self.assertEqual(sum(v["verdict"] == "look" for v in verdicts.values()), 45,
                         "null: no cap, every posting goes to the model")
        self.assertEqual([len(c) for c in calls], [40, 45])

    # -- defect: a posting the model leaves out of its answer must never vanish --------------------
    def test_posting_the_model_leaves_out_is_never_lost(self):
        def forgetful(prompt, cfg):
            return [{"id": "4000000001", "verdict": "strong", "line": "fits", "flags": []},
                    {"id": "4000000002", "verdict": "skip", "line": "no", "flags": []}], 0.01
        self.patch(jh, "run_claude", forgetful)
        self.go()
        self.assertEqual(self.seen()["gh-example-7"]["status"], "candidate", "still eligible for --screen-only")
        self.assertNotIn("verdict", self.seen()["gh-example-7"])
        digest = self.digest()
        self.assertIn("3 screened · **1 strong · 0 worth a look** · 1 skipped · 1 unscreened", digest)
        block = digest[digest.index("### ⚪ Not screened — read by hand"):]
        self.assertIn("**VP Engineering** — Example", block)
        self.assertIn("the model returned no verdict for this posting", block)
        self.assertIn("1 posting of this run was left unscreened (1 saved and unscreened in the last 7 days)", digest)
        self.assertIn("--screen-only` to screen it.", digest)
        log_rows = [ln for ln in slurp(jh.SCREENING_LOG).split("\n") if "gh-example-7" in ln]
        self.assertEqual(len(log_rows), 1)
        self.assertIn("| ⚪ unscreened | the model returned no verdict for this posting", log_rows[0])
        self.assertNotIn("None", slurp(jh.SCREENING_LOG))
        self.assertNotIn("gh-example-7", slurp(self.queue), "no verdict, no queue row")
        self.assertIn("batch 1: no usable verdict for 1 posting; it stays unscreened", self.log_text())
        calls = self.fake_model("look")
        self.go(self.ScreenOnly)
        self.assertEqual(calls, [["gh-example-7"]])
        self.assertEqual(self.seen()["gh-example-7"]["verdict"], "look")
        self.assertIn("gh-example-7", slurp(self.queue))

    def test_a_word_that_is_not_a_verdict_counts_as_unscreened(self):
        self.patch(jh, "run_claude", lambda prompt, cfg: ([
            {"id": "1", "verdict": "maybe", "line": "hm"}, {"id": 2, "line": "no verdict key means look"},
            {"id": "99", "verdict": "strong", "line": "an id that was never sent"}], 0))
        verdicts, _ = jh.screen([{"job_id": "1", "url": "u"}, {"job_id": "2", "url": "u"}, {"job_id": "3", "url": "u"}],
                                cfg(max_screen_per_run=None))
        self.assertEqual({k: v["verdict"] for k, v in verdicts.items()},
                         {"1": "unscreened", "2": "look", "3": "unscreened"})
        self.assertIn("'maybe', which is not a verdict", verdicts["1"]["line"])
        self.assertIn("no usable verdict for 2 postings; they stay unscreened", self.log_text())

    def test_screening_log_never_prints_none(self):
        cands = [{"job_id": "1", "url": "u", "company": "A", "title": "T", "location": "L"},
                 {"job_id": "2", "url": "u", "company": "B", "title": "T", "location": "L"}]
        jh.append_screening_log("2026-01-15", "06:40", cands, {"1": {"verdict": None, "line": None}}, [], [], [], 48)
        text = slurp(jh.SCREENING_LOG)
        self.assertNotIn("None", text)
        self.assertEqual(text.count("| ⚪ unscreened | no verdict recorded |"), 2)

    # -- defect: the same company and title twice inside one run -----------------------------------
    def test_same_company_and_title_twice_in_one_run_is_a_duplicate(self):
        self.cards["4000000009"] = dict(self.card(4000000009, "Director of Engineering"), company="Co 4000000001")
        self.cards["4000000010"] = dict(self.card(4000000010, "Director of Engineering"), company="Co 4000000001",
                                        location="Porto")
        self.cards["4000000020"] = dict(self.card(4000000020, ""), company="")
        self.cards["4000000021"] = dict(self.card(4000000021, ""), company="")
        self.go()
        seen = self.seen()
        self.assertEqual(seen["4000000001"]["verdict"], "strong", "the first one is kept and screened")
        self.assertEqual((seen["4000000009"]["status"], seen["4000000009"]["duplicate_of"]), ("duplicate", "4000000001"))
        self.assertNotIn("id: 4000000009", "".join(self.prompts))
        self.assertNotIn("4000000009", slurp(self.queue))
        self.assertIn("**duplicate** (1): Director of Engineering — Co 4000000001 (4000000009)", self.digest())
        self.assertIn("1 duplicate of a known company and title recorded", self.log_text())
        self.assertNotEqual(seen["4000000010"]["status"], "duplicate",
                            "the same title in another city is read too: the rules may keep one and drop the other")
        self.assertIn("id: 4000000010", "".join(self.prompts))
        for jid in ("4000000020", "4000000021"):
            self.assertEqual((seen[jid]["status"], seen[jid]["reason"]), ("filtered", "title-level"),
                             "cards without a company and a title are never matched with each other")

    def test_a_filtered_posting_only_hides_reposts_in_the_same_location(self):
        # day 1: the German-language posting 4000000004 (Lisbon) is dropped by the language rule
        self.go()
        self.assertEqual(self.seen()["4000000004"]["status"], "filtered")
        self.assertEqual(self.seen()["4000000004"]["location"], "Lisbon")
        calls = len(self.prompts)
        # day 2: the same company and title again, once in Lisbon (a repost) and once in Porto
        same = dict(self.card(4000000011, "Director of Engineering, Data"), company="Co 4000000004")
        other = dict(self.card(4000000012, "Director of Engineering, Data"), company="Co 4000000004", location="Porto")
        self.cards["4000000011"], self.cards["4000000012"] = same, other
        self.go()
        seen = self.seen()
        self.assertEqual((seen["4000000011"]["status"], seen["4000000011"]["duplicate_of"]), ("duplicate", "4000000004"))
        self.assertNotEqual(seen["4000000012"]["status"], "duplicate", "another city is evaluated on its own")
        self.assertEqual(len(self.prompts), calls + 1, "the Porto posting reached the screen")
        self.assertIn("id: 4000000012", self.prompts[-1])

    def test_a_filtered_entry_without_a_location_keeps_blocking_on_company_and_title(self):
        seen = {"1": {"day": "2026-01-01", "status": "filtered", "reason": "title-level", "company": "Co", "title": "T"},
                "2": {"day": "2026-01-01", "status": "filtered", "reason": "title-level", "company": "Co", "title": "U",
                      "location": "Lisbon"}}
        _, keys = jh.known_ids_and_keys(seen)
        self.assertIn(("co", "t"), keys)
        self.assertNotIn(("co", "u"), keys)
        self.assertEqual(jh.filtered_location_keys(seen), {("co", "u", "lisbon"): "2"})

    # -- defect: retention -------------------------------------------------------------------------
    def test_run_removes_old_filtered_folders_and_keeps_seen_by_default(self):
        old_day = day_ago(45)
        spit(os.path.join(jh.HUNT_DIR, old_day, "filtered", "x.json"), "{}")
        spit(os.path.join(jh.HUNT_DIR, old_day, "kept.json"), "{}")
        jh.save_seen({"old-filtered": {"day": day_ago(400), "status": "filtered", "reason": "title-level",
                                       "company": "Old Co", "title": "Old Title"}})
        self.go()
        self.assertFalse(os.path.exists(os.path.join(jh.HUNT_DIR, old_day, "filtered")))
        self.assertTrue(os.path.exists(os.path.join(jh.HUNT_DIR, old_day, "kept.json")))
        self.assertIn("removed 1 filtered/ folder older than 30 days (retention_days)", self.log_text())
        self.assertIn("old-filtered", self.seen(), "seen.json is never pruned unless seen_retention_days is set")
        self.assertNotIn("from seen.json", self.log_text())

    def test_run_prunes_seen_only_when_asked(self):
        jh.save_seen({"old-filtered": {"day": day_ago(400), "status": "filtered", "reason": "title-level",
                                       "company": "Old Co", "title": "Old Title"},
                      "old-screened": {"day": day_ago(400), "status": "screened", "verdict": "skip",
                                       "company": "Old Co", "title": "Other Title"}})
        self.go(config=dict(self.cfg, seen_retention_days=60))
        seen = self.seen()
        self.assertNotIn("old-filtered", seen)
        self.assertIn("old-screened", seen)
        self.assertIn("removed 1 entry older than 60 days from seen.json (seen_retention_days)", self.log_text())

    # -- defect: singular and plural ---------------------------------------------------------------
    def test_counts_of_one_read_correctly(self):
        self.cards = {"4000000001": self.card(4000000001, "Director of Engineering")}
        self.patch(jh, "collect_ats", lambda cfg, session: ({}, []))
        self.fake_model("strong")
        self.go()
        text = self.log_text() + "\n" + self.digest() + "\n" + slurp(jh.SCREENING_LOG)
        self.assertIn("1 distinct posting from 1 card", text)
        self.assertIn("1 fetched · 1 candidate · 0 filtered in total", text)
        self.assertIn("pipeline.md: 1 row queued", text)
        self.assertIn("· 1 card · 1 new · 0 filtered · 1 screened ·", text)
        self.assertNotRegex(text, r"\b1 (postings|cards|candidates|duplicates|rows|entries|days|batches|links|folders|jobs)\b")
        self.go(screen=False)
        self.cards["4000000002"] = self.card(4000000002, "Head of Platform")
        self.go(screen=False)
        self.assertIn("1 new · 0 filtered · 1 candidate (not screened)", self.digest())


class DryRun(Hermetic):
    DAY = "2026-01-15"

    def setUp(self):
        super().setUp()
        base = {"url": "u", "location": "Vienna, Austria", "company": "Example"}
        self.kept = [dict(base, job_id="k1", title="Director of Engineering", description=ENGLISH),
                     dict(base, job_id="k2", title="Head of Platform", description=ENGLISH + " Salary €80,000.")]
        self.dropped = [dict(base, job_id="f1", title="Head of Data", description=ENGLISH + " Salary €85,000.",
                             reason="salary-below-floor:85000"),
                        dict(base, job_id="f2", title="Head of Platform", description=GERMAN,
                             reason="german-language-posting")]

    def save(self, with_filtered=True, day=None, prefix=""):
        day = day or self.DAY
        for r in self.kept:
            spit(os.path.join(jh.HUNT_DIR, day, prefix + r["job_id"] + ".json"),
                 json.dumps(dict(r, job_id=prefix + r["job_id"])))
        for r in self.dropped if with_filtered else []:
            spit(os.path.join(jh.HUNT_DIR, day, "filtered", prefix + r["job_id"] + ".json"),
                 json.dumps(dict(r, job_id=prefix + r["job_id"])))

    def report(self, config, day=None, **kw):
        before = tree(self.dir)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(jh.dry_run(config, day, **kw), 0)
        self.assertEqual(tree(self.dir), before, "a dry run writes nothing")
        return out.getvalue()

    def test_days_covers_a_window_of_saved_days(self):
        self.save()                                            # 2026-01-15
        self.save(day="2026-01-12", prefix="b-")               # inside a 7-day window
        self.save(day="2026-01-10", prefix="c-", with_filtered=False)
        self.save(day="2026-01-01", prefix="z-")               # outside
        tight = cfg(languages={"skip_postings_in": ["de"]}, salary_floor={"default": 100000})
        text = self.report(tight, days=7)
        self.assertIn("window: 2026-01-09 to 2026-01-15 · 3 saved days", text)
        for d in ("2026-01-10", "2026-01-12", "2026-01-15"):
            self.assertIn(f"  {d}: 2 saved postings · 1 passes the title and rule filters", text)
        self.assertNotIn("2026-01-01", text)
        self.assertIn("flips with the current config: 3 kept -> filtered · 0 filtered -> kept (over 3 saved days)", text)
        self.assertIn("kept -> filtered: c-k2, b-k2, k2", text)
        self.assertIn("  2026-01-10: no filtered postings saved for this day.", text)
        self.assertIn("1 day without saved filtered postings", text)
        loose = self.report(cfg(languages={"skip_postings_in": ["de"]}), days=7)
        self.assertIn("0 kept -> filtered · 2 filtered -> kept (over 3 saved days)", loose)
        self.assertIn("filtered -> kept: b-f1, f1", loose)
        one = self.report(tight)
        self.assertNotIn("window:", one)
        self.assertNotIn("2026-01-12", one)
        self.assertIn("flips with the current config: 1 kept -> filtered · 0 filtered -> kept\n", one)
        month = self.report(tight, days=30)
        self.assertIn("window: 2025-12-17 to 2026-01-15 · 4 saved days", month)
        self.assertIn("window: 2025-12-17 to 2026-01-15", self.report(tight, days=999), "never more than 30 days")
        earlier = self.report(tight, "2026-01-12", days=3)
        self.assertIn("window: 2026-01-10 to 2026-01-12 · 2 saved days", earlier)
        self.assertNotIn("2026-01-15:", earlier)

    def seen_with_titles(self):
        day, old = self.DAY, "2025-11-20"
        return {
            "a": {"day": day, "status": "filtered", "reason": "title-not-leadership", "company": "A",
                  "title": "Engineering Manager"},                     # an old reason name
            "b": {"day": day, "status": "screened", "verdict": "look", "company": "B", "title": "Head of Platform"},
            "c": {"day": day, "status": "filtered", "reason": "salary-below-floor:80000", "company": "C",
                  "title": "Director of Data"},                        # passed the title rules, dropped later
            "f": {"day": day, "status": "filtered", "reason": "title-skip:\\bsales\\b", "company": "F",
                  "title": "Sales Director"},
            "g": {"day": old, "status": "filtered", "reason": "title-level", "company": "G",
                  "title": "Engineering Manager II"},                  # the new reason name
            "d": {"day": day, "status": "duplicate", "duplicate_of": "b", "company": "B", "title": "Staff Nurse"},
            "m": {"day": day, "status": "manual", "company": "M", "title": "Receptionist"},
            "n": {"day": day, "status": "filtered", "reason": "title-level", "company": "N"},   # no title
        }

    def test_title_rules_are_measured_over_seen_json(self):
        self.save()
        jh.save_seen(self.seen_with_titles())
        skip = [r"\bsales\b"]
        same = self.report(cfg(title_require="director|head", title_skip=skip))
        self.assertIn("title rules over seen.json (entries that carry a title; counts only, --verbose lists them):", same)
        self.assertIn("2026-01-15 to 2026-01-15: 4 entries · 0 kept -> filtered · 0 filtered -> kept", same)
        self.assertIn("all of seen.json: 5 entries · 0 kept -> filtered · 0 filtered -> kept", same)
        loose = self.report(cfg(title_require="director|head|manager", title_skip=skip))
        self.assertIn("2026-01-15 to 2026-01-15: 4 entries · 0 kept -> filtered · 1 filtered -> kept", loose)
        self.assertIn("all of seen.json: 5 entries · 0 kept -> filtered · 2 filtered -> kept", loose)
        tight = self.report(cfg(title_require="head", title_skip=skip))
        self.assertIn("all of seen.json: 5 entries · 1 kept -> filtered · 0 filtered -> kept", tight)
        no_skip = self.report(cfg(title_require="director|head"))
        self.assertIn("all of seen.json: 5 entries · 0 kept -> filtered · 1 filtered -> kept", no_skip)
        for text in (same, loose, tight, no_skip):
            for title in ("Engineering Manager", "Sales Director", "Director of Data", "Staff Nurse", "Receptionist"):
                self.assertNotIn(title, text, "titles are only printed with --verbose")
            self.assertIn("not measured by a dry run:", text)
            self.assertIn("a posting dropped on its title was never downloaded", text)
            self.assertIn("nothing is screened again", text)

    def test_verbose_lists_the_titles(self):
        self.save()
        jh.save_seen(self.seen_with_titles())
        text = self.report(cfg(title_require="director|head|manager", title_skip=[r"\bsales\b"],
                               salary_floor={"default": 100000}), verbose=True)
        self.assertIn("filtered -> kept: a · Engineering Manager — A", text)
        self.assertIn("filtered -> kept: g · Engineering Manager II — G", text)
        self.assertIn("k2 · Head of Platform — Example", text, "posting flips carry their title too")
        self.assertNotIn("Staff Nurse", text)
        self.assertNotIn("counts only", text)

    def test_title_section_works_without_saved_days(self):
        jh.save_seen(self.seen_with_titles())
        text = self.report(cfg(title_require="director|head|manager"))
        self.assertIn("no saved postings", text)
        self.assertIn("all of seen.json: 5 entries", text)
        self.assertNotIn(" to ", text.split("title rules over seen.json")[1].split("all of seen.json")[0])

    def test_title_flips_helper(self):
        seen = self.seen_with_titles()
        checked, dropped, kept = jh.title_flips(seen, cfg(title_require="head|manager"))
        self.assertEqual(checked, 5)
        self.assertEqual([j for j, _ in dropped], ["c"])
        self.assertEqual(sorted(j for j, _ in kept), ["a", "g"])
        checked, _, kept = jh.title_flips(seen, cfg(title_require="head|manager"), since="2026-01-01")
        self.assertEqual((checked, sorted(j for j, _ in kept)), (4, ["a"]))

    def test_days_flag_is_validated_and_main_runs_the_dry_run(self):
        self.save()
        spit(jh.CONFIG_PATH, json.dumps({"title_require": "director|head"}))
        for bad in ("0", "31", "-2"):
            self.patch(sys, "argv", ["job_hunter.py", "--dry-run", "--days", bad])
            with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as stop:
                jh.main()
            self.assertEqual(stop.exception.code, 2)
            self.assertIn("--days must be between 1 and 30", err.getvalue())
        self.patch(sys, "argv", ["job_hunter.py", "--dry-run", "--days", "7", "--verbose", "--day", self.DAY])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(jh.main(), 0)
        self.assertIn("window: 2026-01-09 to 2026-01-15 · 1 saved day\n", out.getvalue())
        self.assertFalse(os.path.exists(jh.LOCK_PATH), "a dry run takes no lock")
        self.assertFalse(os.path.exists(jh.SEEN_PATH), "and writes nothing")

    def test_bad_day_is_reported(self):
        self.save()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(jh.dry_run(cfg(), "yesterday"), 1)
        self.assertIn("is not a date", out.getvalue())

    def test_tightened_rule_is_measured_on_kept_postings(self):
        self.save()
        text = self.report(cfg(languages={"skip_postings_in": ["de"]}, salary_floor={"default": 100000}))
        self.assertIn("2026-01-15: 2 saved postings · 1 passes the title and rule filters · filtered now: "
                      "salary-below-floor 1", text)
        self.assertIn("2 postings saved as filtered · 0 would pass now", text)
        self.assertIn("flips with the current config: 1 kept -> filtered · 0 filtered -> kept", text)
        self.assertIn("kept -> filtered: k2", text)
        self.assertIn("profile: ok · criteria: ok", text)

    def test_loosened_rule_is_measured_on_filtered_postings(self):
        self.save()
        text = self.report(cfg(languages={"skip_postings_in": ["de"]}))
        self.assertIn("2 postings saved as filtered · 1 would pass now", text)
        self.assertIn("flips with the current config: 0 kept -> filtered · 1 filtered -> kept", text)
        self.assertIn("filtered -> kept: f1", text)
        both = self.report(cfg())
        self.assertIn("0 kept -> filtered · 2 filtered -> kept", both)

    def test_day_without_saved_filtered_postings_says_so(self):
        self.save(with_filtered=False)
        text = self.report(cfg(), self.DAY)
        self.assertIn("no filtered postings saved for this day", text)
        self.assertIn("0 kept -> filtered · 0 filtered -> kept", text)

    def test_empty_workspace(self):
        text = self.report(cfg())
        self.assertIn("no saved postings", text)
        self.assertIn("cap: 40", text)
        self.assertIn("cap: none", self.report(cfg(max_screen_per_run=None)))

    def test_reports_the_unscreened_backlog(self):
        self.save()
        today = day_ago(0)
        spit(os.path.join(jh.HUNT_DIR, today, "b1.json"), json.dumps(dict(self.kept[0], job_id="b1")))
        jh.save_seen({"b1": {"day": today, "status": "candidate", "company": "Example", "title": "T"}})
        self.assertIn("1 saved posting of the last 7 days has no verdict yet (--screen-only screens it)",
                      self.report(cfg(), self.DAY))

# --------------------------------------------------------------------------- #
# Personio and Teamtailor career sites, the board probe, rules about every place
# --------------------------------------------------------------------------- #
PERSONIO_XML = """<?xml version="1.0" encoding="UTF-8"?>
<workzag-jobs>
<position>
    <id>1001</id>
    <subcompany>Example Company GmbH</subcompany>
    <office>Lyon</office>
    <additionalOffices><office>Porto</office><office>Lyon</office></additionalOffices>
    <department>Operations</department>
    <name>Head of Operations</name>
    <jobDescriptions>
        <jobDescription><name>Your role</name><value><![CDATA[<p>Build the <strong>team</strong>.</p><ul><li>Hire</li><li>Plan</li></ul>]]></value></jobDescription>
        <jobDescription><name>What you bring</name><value><![CDATA[<p>Ten years of practice. Café culture welcome.</p>]]></value></jobDescription>
    </jobDescriptions>
    <createdAt>2026-01-15T09:30:00+00:00</createdAt>
</position>
<position><id></id><name>No id, ignored</name></position>
<position><id>1002</id><office>Porto</office><name>Operations Analyst</name></position>
</workzag-jobs>
""".encode("utf-8")


def tt_item(n, title="Head of Operations", city="Lyon", country="France", mode="hybrid", host="careers.example.com"):
    return (f"<item><title>{title}</title><description>&lt;p&gt;Build the &lt;strong&gt;team&lt;/strong&gt;.&lt;/p&gt;</description>"
            f"<pubDate>Thu, 15 Jan 2026 09:13:51 +0100</pubDate><link>https://{host}/jobs/{n}-head-of-operations</link>"
            f"<remoteStatus>{mode}</remoteStatus><guid>g-{n}</guid><tt:locations><tt:location><tt:name>{city}</tt:name>"
            f"<tt:city>{city}</tt:city><tt:country>{country}</tt:country></tt:location></tt:locations></item>")


def tt_feed(items, title="Example Company"):
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:tt="https://teamtailor.com/locations">'
            f"<channel><title>{title}</title><link>https://careers.example.com/jobs</link>{''.join(items)}</channel></rss>"
            ).encode("utf-8")


class CareerSiteFeeds(Hermetic):
    """The two systems whose board is the company's own career site."""

    def serve(self, feeds, robots=""):
        """Replace the network: `feeds` maps a URL to its body (bytes), or is called with the URL."""
        asked = []

        def _get_bytes(url, session=None):
            asked.append(url)
            body = feeds(url) if callable(feeds) else feeds.get(url)
            if body is None:
                raise AssertionError("unexpected request " + url)
            return body
        self.patch(ats, "_get_bytes", _get_bytes)
        self.patch(ats, "_get_robots", lambda base, session=None: robots)
        return asked

    def test_personio_feed(self):
        asked = self.serve({"https://example.jobs.personio.de/xml?language=en": PERSONIO_XML})
        jobs = ats.list_jobs({"ats": "personio", "board": "Example"})
        self.assertEqual(asked, ["https://example.jobs.personio.de/xml?language=en"], "one request, texts included")
        self.assertEqual([j["job_id"] for j in jobs], ["ps-example-1001", "ps-example-1002"])
        first = jobs[0]
        self.assertEqual((first["title"], first["location"], first["company"], first["date"]),
                         ("Head of Operations", "Lyon · Porto", "Example Company GmbH", "2026-01-15"))
        self.assertEqual(first["url"], "https://example.jobs.personio.de/job/1001?language=en")
        self.assertEqual(first["description"],
                         "Your role\nBuild the team.\n\n- Hire\n- Plan\n\nWhat you bring\nTen years of practice. Café culture welcome.")
        self.assertFalse(ats.needs_detail(first))
        self.assertEqual(jobs[1]["company"], "example", "no name in the feed: the board name stands in")

    def test_personio_language_and_display_name(self):
        asked = self.serve({"https://example.jobs.personio.de/xml?language=de": PERSONIO_XML})
        jobs = ats.list_jobs({"ats": "personio", "board": "example", "language": "DE", "name": "Example"})
        self.assertEqual(asked, ["https://example.jobs.personio.de/xml?language=de"])
        self.assertEqual(jobs[0]["company"], "Example")
        self.assertTrue(jobs[0]["url"].endswith("/job/1001?language=de"))

    def test_bad_board_names_never_reach_the_network(self):
        asked = self.serve({})
        for entry in ({"ats": "personio", "board": "example.com/x"}, {"ats": "personio", "board": ""},
                      {"ats": "personio", "board": "example", "language": "en&x=1"},
                      {"ats": "teamtailor", "board": "careers.example.com/jobs"}, {"ats": "teamtailor", "board": "a b"}):
            with self.assertRaises(ValueError, msg=str(entry)):
                ats.list_jobs(entry)
        self.assertEqual(asked, [])

    def test_a_feed_with_a_document_type_is_refused(self):
        evil = b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]><workzag-jobs><position><id>1</id></position></workzag-jobs>'
        self.serve({"https://example.jobs.personio.de/xml?language=en": evil})
        with self.assertRaises(ValueError):
            ats.list_jobs({"ats": "personio", "board": "example"})

    def test_teamtailor_feed_on_the_vendor_address(self):
        url = "https://example.teamtailor.com/jobs.rss?per_page=100&offset=0"
        asked = self.serve({url: tt_feed([tt_item(7001, host="example.teamtailor.com"),
                                          tt_item(7002, "Operations Analyst", "Porto", "Portugal", "fully",
                                                  host="example.teamtailor.com"),
                                          tt_item(7001, host="example.teamtailor.com")])})
        jobs = ats.list_jobs({"ats": "teamtailor", "board": "Example"})
        self.assertEqual(asked, [url], "a small board costs one request")
        self.assertEqual([j["job_id"] for j in jobs], ["tt-example-7001", "tt-example-7002"], "a repeated item counts once")
        self.assertEqual((jobs[0]["title"], jobs[0]["location"], jobs[0]["company"], jobs[0]["date"]),
                         ("Head of Operations", "Lyon, France (hybrid)", "Example Company", "2026-01-15"))
        self.assertEqual(jobs[1]["location"], "Porto, Portugal (remote)")
        self.assertEqual(jobs[0]["description"], "Build the team.")
        self.assertEqual(jobs[0]["url"], "https://example.teamtailor.com/jobs/7001-head-of-operations")

    def test_teamtailor_feed_on_the_companys_own_host_and_pages(self):
        base = "https://careers.example.com/jobs.rss?per_page=100&offset="
        pages = {base + "0": tt_feed([tt_item(n) for n in range(1, 101)]),
                 base + "100": tt_feed([tt_item(n) for n in range(101, 131)])}
        asked = self.serve(pages)
        jobs = ats.list_jobs({"ats": "teamtailor", "board": "careers.example.com", "name": "Example"})
        self.assertEqual(asked, [base + "0", base + "100"], "a full page means there may be another")
        self.assertEqual(len(jobs), 130)
        self.assertEqual(jobs[0]["job_id"], "tt-careers.example.com-1")
        self.assertEqual(jobs[0]["company"], "Example")

    def test_a_feed_that_repeats_itself_does_not_loop(self):
        asked = self.serve(lambda url: tt_feed([tt_item(n) for n in range(1, 101)]))
        self.assertEqual(len(ats.list_jobs({"ats": "teamtailor", "board": "example"})), 100)
        self.assertEqual(len(asked), 2, "the second page brought nothing new, so reading stops")

    def test_a_site_that_refuses_ai_input_is_not_read(self):
        asked = self.serve({}, robots="User-Agent: *\nDisallow: /app/\nContent-Signal: search=yes, ai-train=no, ai-input=no\n")
        for entry in ({"ats": "teamtailor", "board": "example"}, {"ats": "personio", "board": "example"}):
            with self.assertRaises(ats.BoardRefused) as stop:
                ats.list_jobs(entry)
            self.assertIn("ai-input=no", str(stop.exception))
        self.assertEqual(asked, [], "the feed is not requested")

    def test_reading_the_content_signal(self):
        self.assertTrue(ats.ai_input_refused("content-signal: ai-input = NO"))
        self.assertFalse(ats.ai_input_refused("Content-Signal: search=yes, ai-train=no, ai-input=yes"))
        self.assertFalse(ats.ai_input_refused("Content-Signal: ai-train=no"), "training is another matter")
        self.assertFalse(ats.ai_input_refused("# ai-input=no\nUser-Agent: *\nAllow: /"), "only the Content-Signal line counts")
        self.assertFalse(ats.ai_input_refused(""))
        self.assertFalse(ats.ai_input_refused(None))

    def test_a_refused_board_is_logged_and_the_run_goes_on(self):
        self.serve({"https://fine.jobs.personio.de/xml?language=en": PERSONIO_XML})
        self.patch(ats, "_get_robots",
                   lambda base, session=None: "Content-Signal: ai-input=no" if "refusing" in base else "")
        c = cfg(sources={"linkedin": {"enabled": False}, "ats": {"companies": [
            {"ats": "teamtailor", "board": "refusing", "name": "Refusing Example"},
            {"ats": "personio", "board": "fine", "name": "Fine Example"}]}})
        cards, stats = jh.collect_ats(c, None)
        self.assertEqual(sorted(cards), ["ps-fine-1001", "ps-fine-1002"])
        self.assertIn("'Refusing Example': FAILED", self.log_text())
        self.assertIn("ai-input=no", self.log_text())
        self.assertEqual([s[3] for s in stats], [0, 2])

    def test_links_and_the_open_check(self):
        self.assertEqual(ats.parse_url("https://example.jobs.personio.de/job/1001?language=en"), ("personio", "example", "1001"))
        self.assertEqual(ats.parse_url("https://example.jobs.personio.com/job/1001"), ("personio", "example", "1001"))
        self.assertEqual(ats.parse_url("https://example.teamtailor.com/jobs/7001-head-of-operations"),
                         ("teamtailor", "example", "7001"))
        own = "https://careers.example.com/jobs/7001-head-of-operations"
        self.assertIsNone(ats.parse_url(own), "the link of a company's own host names no vendor")
        self.assertEqual(ats.parse_url(own, "tt-careers.example.com-7001"), ("teamtailor", "careers.example.com", "7001"))
        self.assertIsNone(ats.parse_url("https://careers.example.com/jobs/70019-x", "tt-careers.example.com-7001"),
                          "the label must be the label of this link")
        self.assertIsNone(ats.parse_url("https://other.example.org/jobs/7001-x", "tt-careers.example.com-7001"))
        base = "https://careers.example.com/jobs.rss?per_page=100&offset=0"
        asked = self.serve({base: tt_feed([tt_item(7001)]), "https://example.jobs.personio.de/xml?language=en": PERSONIO_XML})
        cache = {}
        self.assertEqual(ats.check_open(own, None, cache, label="tt-careers.example.com-7001"), "open")
        self.assertEqual(ats.check_open("https://careers.example.com/jobs/7999-gone", None, cache,
                                        label="tt-careers.example.com-7999"), "closed")
        self.assertEqual(ats.check_open(own, None, cache), "unknown", "without its label the link cannot be placed")
        self.assertEqual(ats.check_open("https://example.jobs.personio.de/job/1001?language=en", None, cache), "open")
        self.assertEqual(ats.check_open("https://example.jobs.personio.de/job/9", None, cache), "closed")
        self.assertEqual(asked, [base, "https://example.jobs.personio.de/xml?language=en"], "one request per board")

    def test_queue_rows_of_an_own_host_board_are_checked(self):
        row = ("| **Example** | Head · Lyon | | why | new | /jd | "
               "[tt-careers.example.com-7001](https://careers.example.com/jobs/7001-head-of-operations) | |")
        self.assertEqual([(lbl, kind) for _, lbl, _, kind in jh.queue_links(row)],
                         [("tt-careers.example.com-7001", "teamtailor")])

    def test_ashby_places_are_separated_one_way(self):
        self.patch(ats, "_get", lambda url, session=None: {"jobs": [
            {"id": "7458d4e9-da2e-47bd-98cb-adfda43d42b2", "title": "Head of Operations", "location": "Lisbon",
             "secondaryLocations": [{"location": "London"}, {"location": "Madrid"}], "descriptionPlain": "Build."},
            {"id": "8458d4e9-da2e-47bd-98cb-adfda43d42b2", "title": "Analyst", "location": "Lyon", "descriptionPlain": "Do."}]})
        jobs = ats.list_jobs({"ats": "ashby", "board": "Example"})
        self.assertEqual([j["location"] for j in jobs], ["Lisbon · London · Madrid", "Lyon"])


class EveryPlaceRule(Hermetic):
    """A location rule with only_if_all_locations_match fires only when the posting is open nowhere else."""
    RULE = {"match": r"united kingdom|\buk\b|england|scotland|wales|london|manchester|reading|belfast",
            "require_phrase": "sponsor", "reason": "uk-without-sponsorship"}
    STRICT = dict(RULE, only_if_all_locations_match=True)

    def verdict(self, rule, location):
        return jh.detail_filter({"description": ENGLISH, "location": location}, cfg(location_rules=[rule]))

    def test_a_posting_also_open_elsewhere_is_kept(self):
        for location in ("Czechia; France; Germany; United Kingdom; United States", "Lisbon · London · Madrid",
                         "Spain, Ireland, United Kingdom", "Remote - UK, Germany, France", "Berlin / London",
                         "Remote Europe; United Kingdom", "Germany | United Kingdom"):
            self.assertIsNone(self.verdict(self.STRICT, location), location)

    def test_a_posting_only_in_the_rules_country_is_still_dropped(self):
        for location in ("London, England, United Kingdom", "Reading, Berkshire, United Kingdom", "Remote - UK",
                         "Belfast, Northern Ireland, United Kingdom", "London (Hybrid)", "London / Remote",
                         "Manchester; London", "Remote, United Kingdom", "United Kingdom"):
            self.assertEqual(self.verdict(self.STRICT, location), "uk-without-sponsorship", location)

    def test_without_the_option_nothing_changes(self):
        for location in ("Czechia; France; Germany; United Kingdom; United States", "London, England, United Kingdom"):
            self.assertEqual(self.verdict(self.RULE, location), "uk-without-sponsorship", location)
            self.assertEqual(self.verdict(dict(self.RULE, only_if_all_locations_match=False), location),
                             "uk-without-sponsorship", location)
        self.assertIsNone(self.verdict(self.RULE, "Lisbon, Portugal"))
        self.assertIsNone(self.verdict(self.STRICT, "Lisbon, Portugal"))

    def test_the_rest_of_the_rule_still_decides(self):
        rec = {"description": ENGLISH + " Visa sponsorship available.", "location": "London, England, United Kingdom"}
        self.assertIsNone(jh.detail_filter(rec, cfg(location_rules=[self.STRICT])))

    def test_places(self):
        self.assertEqual(jh.location_places("lyon, auvergne-rhône-alpes, france"), ["lyon, auvergne-rhône-alpes, france"])
        self.assertEqual(jh.location_places("spain, ireland, united kingdom"), ["spain", "ireland", "united kingdom"])
        self.assertEqual(jh.location_places("lisbon; berlin · madrid | porto / lyon\nrome"),
                         ["lisbon", "berlin", "madrid", "porto", "lyon", "rome"])
        self.assertEqual(jh.location_places("remote; hybrid; (remote)"), [], "words about how the work is done name no place")
        self.assertEqual(jh.location_places("remote, germany"), ["remote, germany"])
        self.assertEqual(jh.location_places("atlanta, georgia, united states"), ["atlanta, georgia, united states"],
                         "a region that shares its name with a country does not split an address")
        self.assertEqual(jh.location_places(""), [])
        self.assertEqual(jh.location_places(None), [])

    def test_a_list_of_cities_in_one_field_is_a_known_limit(self):
        # "London, New York" cannot be told from "city, region" without a gazetteer: it stays one place.
        self.assertEqual(self.verdict(self.STRICT, "London, New York"), "uk-without-sponsorship")

    def test_the_dry_run_measures_the_option(self):
        self.assertTrue(jh.location_rule_applies(self.RULE, "germany; united kingdom"))
        self.assertFalse(jh.location_rule_applies(self.STRICT, "germany; united kingdom"))
        self.assertFalse(jh.location_rule_applies(self.STRICT, "germany"))
        self.assertTrue(jh.location_rule_applies(self.STRICT, "remote / hybrid / london"))


class BoardProbe(Hermetic):
    JOB = {"job_id": "x", "title": "Head of Operations", "location": "Lyon, France", "company": "Example Company"}

    def boards(self, known, refused=(), broken=()):
        """Replace the career sites: `known` maps (system, board name, region) to a list of jobs."""
        asked = []

        class NotFound(Exception):
            response = type("R", (), {"status_code": 404})()

        def list_jobs(entry, session=None):
            key = (entry["ats"], entry["board"], entry.get("region"))
            asked.append(key)
            if key in refused:
                raise ats.BoardRefused("the career site asks not to be used (Content-Signal: ai-input=no)")
            if key in broken:
                raise TimeoutError("timed out")
            if key not in known:
                raise NotFound()
            return list(known[key])
        self.patch(ats, "list_jobs", list_jobs)
        self.patch(ats, "board_name", lambda system, board, session=None: "Example Company" if system == "greenhouse" else None)
        return asked

    def test_guesses(self):
        self.assertEqual(ats.slug_guesses("Example Company"), ["examplecompany", "example-company"])
        self.assertEqual(ats.slug_guesses("Example"), ["example"])
        self.assertEqual(ats.slug_guesses("Société Exemple & Fils"), ["societeexemplefils", "societe-exemple-fils"])
        self.assertEqual(ats.slug_guesses("careers.example.com"), ["careers.example.com"])
        self.assertEqual(ats.slug_guesses("  "), [])

    def test_one_board_name_on_every_system(self):
        asked = self.boards({("lever", "example", "eu"): [self.JOB], ("greenhouse", "example", None): []},
                            refused={("teamtailor", "example", None)}, broken={("workable", "example", None)})
        pauses = []
        res = ats.probe("example", None, pause=lambda: pauses.append(1))
        self.assertEqual([a[0] for a in asked], ["greenhouse", "lever", "lever", "ashby", "workable", "personio", "teamtailor"])
        self.assertEqual(len(pauses), len(asked), "a pause before every request")
        by = {r["ats"]: r for r in res}
        self.assertEqual(sorted(by), ["greenhouse", "lever", "teamtailor", "workable"], "a plain 'no such board' is left out")
        self.assertEqual(by["lever"]["entry"], {"ats": "lever", "board": "example", "region": "eu"})
        self.assertEqual(by["greenhouse"]["board_name"], "Example Company")
        self.assertEqual(by["greenhouse"]["jobs"], [])
        self.assertIn("ai-input=no", by["teamtailor"]["refused"])
        self.assertIn("TimeoutError", by["workable"]["error"])

    def test_a_host_name_is_only_tried_as_a_career_site(self):
        asked = self.boards({("teamtailor", "careers.example.com", None): [self.JOB]})
        res = ats.probe("careers.example.com")
        self.assertEqual(asked, [("teamtailor", "careers.example.com", None)])
        self.assertEqual(res[0]["entry"], {"ats": "teamtailor", "board": "careers.example.com"})
        self.assertEqual(ats.probe("not a board!"), [], "nothing is requested for a name no system could hold")

    def test_spec(self):
        self.assertEqual(jh.parse_probe_spec("Example Company, Other: other-co otherco|other ,, "),
                         [("Example Company", ["examplecompany", "example-company"]),
                          ("Other", ["other-co", "otherco", "other"])],
                         "in a list, a comma starts the next company; board names are separated by a space or |")
        path = os.path.join(self.dir, "companies.txt")
        spit(path, "# my list\r\nExample Company\r\n\r\nOther: careers.other.example, other-co\r\nThird, Inc.\r\n")
        self.assertEqual(jh.parse_probe_spec(path),
                         [("Example Company", ["examplecompany", "example-company"]),
                          ("Other", ["careers.other.example", "other-co"]), ("Third, Inc.", ["thirdinc", "third-inc"])],
                         "in a file, one line is one company, so a comma may sit in its name or between board names")

    def run_probe(self, *args, **kw):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = jh.probe_boards(*args, **kw)
        return code, out.getvalue()

    def test_report(self):
        other = dict(self.JOB, title="Analyst", location="Austin, United States")
        asked = self.boards({("greenhouse", "examplecompany", None): [self.JOB, other],
                             ("workable", "examplecompany", None): [],
                             ("ashby", "lookalike", None): [dict(self.JOB, title="Dental Nurse", location="Leeds")]},
                            refused={("teamtailor", "shy", None)})
        before = tree(self.dir)
        code, out = self.run_probe("Example Company, Lookalike, Shy, Nobody Home", location_match="france|portugal")
        self.assertEqual(code, 0)
        self.assertEqual(tree(self.dir), before, "nothing is written")
        self.assertFalse(os.path.exists(jh.LOCK_PATH))
        self.assertIn('greenhouse · examplecompany · 2 open jobs · 1 in your locations · the board calls itself "Example Company"', out)
        self.assertIn('entry: {"ats": "greenhouse", "board": "examplecompany", "name": "Example Company"}', out)
        self.assertIn("e.g. Head of Operations · Lyon, France", out)
        self.assertNotIn(("greenhouse", "example-company", None), asked, "a spelling that answered ends the search for that company")
        self.assertIn("empty boards, not offered", out)
        self.assertNotIn('"ats": "workable"', out, "an empty board without a name is no evidence")
        self.assertIn("ashby · lookalike · 1 open job · 0 in your locations · the board gives no company name", out)
        self.assertIn("e.g. Dental Nurse · Leeds", out, "the samples are how a look-alike is caught")
        self.assertIn("teamtailor · shy · REFUSED", out)
        self.assertIn("No readable board: Shy, Nobody Home.", out)
        self.assertIn("2 boards answered for 2 of 4 companies.", out)
        self.assertIn("Nothing was added to the watchlist.", out)

    def test_out_file_and_location_filter_from_the_config(self):
        self.boards({("greenhouse", "examplecompany", None): [self.JOB]})
        spit(jh.CONFIG_PATH, json.dumps({"sources": {"ats": {"location_match": "france", "companies": []}}}))
        config_before = slurp(jh.CONFIG_PATH)
        target = os.path.join(self.dir, "probe.json")
        code, out = self.run_probe("Example Company, Nobody Home", out_path=target)
        self.assertEqual(code, 0)
        self.assertIn("location filter: france", out)
        saved = json.loads(slurp(target))
        self.assertEqual(saved["location_match"], "france")
        self.assertEqual(saved["no_board"], ["Nobody Home"])
        self.assertEqual(saved["found"][0]["entry"], {"ats": "greenhouse", "board": "examplecompany", "name": "Example Company"})
        self.assertEqual((saved["found"][0]["open_jobs"], saved["found"][0]["in_your_locations"]), (1, 1))
        self.assertEqual(slurp(jh.CONFIG_PATH), config_before, "the watchlist is never changed by the probe")

    def test_works_before_any_config_exists(self):
        self.boards({})
        self.assertFalse(os.path.exists(jh.CONFIG_PATH))
        code, out = self.run_probe("Example Company")
        self.assertEqual(code, 0)
        self.assertIn("location filter: none", out)
        self.assertEqual(self.run_probe(" , ")[0], 1)

    def test_main(self):
        got = {}
        self.patch(jh, "probe_boards", lambda spec, loc=None, out=None: got.update(spec=spec, loc=loc, out=out) or 0)
        self.patch(sys, "argv", ["job_hunter.py", "--probe-boards", "Example Company", "--location-match", "fr.nce", "--out", "x.json"])
        self.assertEqual(jh.main(), 0)
        self.assertEqual(got, {"spec": "Example Company", "loc": "fr.nce", "out": "x.json"})
        self.assertFalse(os.path.exists(jh.LOCK_PATH), "a probe takes no lock")
        for argv, said in ((["--probe-boards", "Example", "--location-match", "("], "not a valid regular expression"),
                           (["--out", "x.json"], "only go with --probe-boards"),
                           (["--dry-run", "--location-match", "x"], "only go with --probe-boards")):
            self.patch(sys, "argv", ["job_hunter.py", *argv])
            with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as stop:
                jh.main()
            self.assertEqual(stop.exception.code, 2)
            self.assertIn(said, err.getvalue())


if __name__ == "__main__":
    unittest.main()
