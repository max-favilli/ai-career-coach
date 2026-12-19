---
name: hunt
description: "Set up and run the automated job hunt: a scheduled script that finds new postings on company career sites (and, opt-in, LinkedIn), filters them with your rules, screens the survivors against your profile, and queues the good ones in your pipeline. Use when: user says 'hunt', 'find jobs for me', 'set up the job search', 'automate job discovery', 'run the hunt now', 'the hunt missed/kept the wrong job', 'hunt status', 'are these postings still open'."
---

# Hunt — Automated Job Discovery

Until now the plugin started when the user pasted a job description. `/hunt` moves the start one step earlier: a script runs every day, finds new postings, removes what was already seen, applies cheap rule filters, lets Claude screen the survivors against the user's own criteria, and appends the ones worth a decision to the Inbox of `pipeline.md`.

**Two rules that never bend:**
- **Never auto-apply. Never contact anyone.** The hunt ends at a table. Submitting an application is always the user's own act: `/apply` fills a form only when the user asks for one named role, never from the hunt or on a schedule.
- **The script is generic; everything personal lives in files it only reads**: `scraper/hunt-config.json` (searches, filters, floors), `screening-criteria.md` (rules of judgement) and `scraper/hunt/profile.md` (a digest of the encyclopedia). This skill creates and maintains those three files. The script never writes them. The two things it has to remember between runs (a used `hours_once`, the time of the last open-posting check) go to `scraper/hunt/state.json`.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

**Screening needs the Claude Code CLI, also under Codex.** The screening step does not run inside the assistant's session: the script itself starts the Claude Code command-line program (`claude -p`, found on `PATH` or at `claude_path`). On a machine without it (a Codex-only setup; `--dry-run` prints `claude: NOT FOUND`), run the hunt with screening off: `screen_enabled` set to `false` in the config, or `--no-screen` for a single run. The rule filters still work and the digest lists the survivors as candidates that were not screened; nothing is added to the pipeline. `/brief` reports them, and they can be triaged in the session instead: read the saved postings against `screening-criteria.md`, as `/screen` does for a batch of links, and send the ones worth it to `/jd`. With the Claude Code CLI installed, screening works as described below, whichever host runs `/hunt`.

## Which action?

Read what the user asked and pick one:

| The user says | Action |
|---|---|
| "set up the hunt", first use, or no `scraper/hunt-config.json` exists | **Setup** (below) |
| "run the hunt now" | **Run now** |
| "that should have been a skip", "why did it miss X", "stop showing me Y" | **Tune** |
| "hunt status", "did it run?" | **Status** |
| "are these still open?" | **Check open** |

**Where the scripts come from.** The scripts are an optional add-on. They ship with the plugin when it was installed from its GitHub repository, in a `scraper/` folder at the top of the installed copy (three levels above this skill's directory: `../../../scraper/`); a copy installed from Anthropic's plugin directory holds the skills only.

1. If `scraper/job_hunter.py` is already in the workspace, use it.
2. Otherwise look for the `scraper/` folder of the installed plugin: at `../../../scraper/` relative to this skill's directory, or with an available file-search tool, such as Glob or `rg --files`, for `job_hunter.py` inside the installed plugin. If it is there, copy `job_hunter.py`, `linkedin_jd_scraper.py`, the `sources/` folder and `hunt-config.example.json` into the workspace's `scraper/` folder first.
3. If it is nowhere, say so in these words and stop before any setup question: "The automated hunt needs a small set of scripts that this copy of the plugin does not include. They are an optional add-on kept in the plugin's GitHub repository. The page https://github.com/max-favilli/ai-career-coach/blob/main/scraper/README.md explains how to put them into your workspace, and what they need (Python 3.9 or newer and two common Python packages). If you download and unpack the repository yourself, tell me where the folder is and I copy the scripts into place for you. Everything else works without them: give me a job posting as text and I analyse it with `/jd`, write the CV with `/cv`, prepare the interview with `/prep`." Never fetch or download the scripts yourself. If the user says they have downloaded and unpacked the repository, or cloned it, and tells you where it is, offer to do the copying: check that the folder really is this plugin's repository (it holds `scraper/job_hunter.py` and `scraper/sources/`), copy `job_hunter.py`, `linkedin_jd_scraper.py`, the `sources/` folder and `hunt-config.example.json` from its `scraper/` folder into the workspace's `scraper/` folder, copy nothing else, touch no other file in the workspace, and say what you copied. Otherwise the user copies them in. When the scripts are in place, check for `scraper/job_hunter.py` and continue.

The scripts need Python 3.9 or newer and the two packages named on that page. If one is missing the script says which; never install a package without the user's agreement.

---

## Setup

### Step 1: Load context

1. Read `encyclopedia/career-encyclopedia.md`. If it is missing, tell the user to run `/setup` first and stop: the hunt screens against the encyclopedia.
2. Read `dimensions.md` and `screening-criteria.md` if they exist.
3. Read `scraper/hunt-config.example.json` (the key reference) and `scraper/hunt-config.json` if one already exists; in that case this is a re-configuration: show the current values as the default option in every question.

### Step 2: Interview, one question at a time

Ask through the host's question tool: in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat. ONE question at a time, 2–4 pre-baked options derived from the encyclopedia (fewer if the host's input tool requires it), never a batch. Propose, let the user correct.

1. **Target titles and level.** Derive 6–12 search titles from the encyclopedia's career aspirations and recent roles, grouped into one to three categories (for example "A: the role you want", "B: an acceptable bridge"). Show them and ask: "These are the titles I would search for. Right?" (Options: "Yes" / "Add or remove some" / "Start over"). The level words become `title_require`; the field words become `title_domain_require`.
2. **Titles to refuse.** Offer the usual look-alikes for this profile (junior and intern titles, the same level in another function such as sales or finance, anything the encyclopedia records as unwanted). These become `title_skip`.
3. **Locations.** Where should it search, and is there anywhere with different terms? Derive options from the encyclopedia's location preferences.
4. **Languages.** "Should postings written in a language you do not work in be dropped?" and "Should postings that *require* a language you do not speak be dropped?" Offer the languages implied by the search locations. Ask whether any location is exempt (for instance the user's home town, where a local-language posting is still worth reading). These become `languages.skip_postings_in`, `languages.skip_when_required`, `languages.exempt_locations`. If the user knows a local phrase that means "required" and the script misses it, add it to `languages.required_phrases` (keyed by the language name exactly as written in `skip_when_required`); otherwise leave that key as `{}`.
5. **Salary floors.** "A posting that *states* a salary under your floor is dropped; an unstated salary is neutral. What is your floor, and does any country have a different one?" Take the default from the encyclopedia's salary minimum. → `salary_floor`.
6. **Location rules** (only if relevant). Some countries only work on certain terms, such as a minimum salary plus visa sponsorship. Ask only when the encyclopedia or the user's answers suggest one. → `location_rules`. Give such a rule `"only_if_all_locations_match": true` unless the user says otherwise: the rule then concerns a posting only when every place it names matches, so a posting open in several countries ("Portugal; Spain; United Kingdom") is not dropped because one of them is the country the rule is about. Without the key, one matching place is enough.
7. **Hard disqualifiers.** Anything that should drop a posting before the model reads it: a vendor ecosystem the user does not work in, a clearance they cannot get. → `keyword_skips` for the mechanical ones; everything that needs judgement goes into `screening-criteria.md` instead.
8. **Company-size floor and other judgement rules.** Too small, too early, industries to avoid, the shape of role that is a trap for this user. These are rules of judgement: write them to `screening-criteria.md`, not to the config.
9. **Sources.** Explain the two kinds plainly:
   - **Company career sites (default).** The script reads the job lists that six systems publish for a company's open jobs: Greenhouse, Lever (also boards hosted in the EU), Ashby, Workable, Personio and Teamtailor. Build the watchlist in this order:
     1. **Collect the starting list.** Read `Target companies` under Career Aspirations in the encyclopedia (`/setup` records them there). Then ask: "Which companies would you like to work for? I can also propose a list from your profile." (Options: "I will name them" / "Propose a list for me" / "Both").
     2. **Propose, if the user wants it.** Derive 30 to 60 candidate companies from the encyclopedia: the industries and business models the user knows, the places they can work, the company size and stage that fits their level, the kind of seat they want. Say in one line how the list was made (from general knowledge, or from a web search if you ran one), so the user knows how complete it can be. Leave out every company the encyclopedia or `screening-criteria.md` excludes.
     3. **Test before you promise.** Write the named and the proposed companies to a file in the session's temporary folder, one per line, and run `python -X utf8 scraper/job_hunter.py --probe-boards <that file>` (add `--location-match "<regex>"` to count the jobs in the user's places). It asks each of the six systems whether it publishes a board under the company's name. It reads public job lists only, calls no model and writes nothing. For a company it does not find, open the careers page (web search or fetch), read the board name from its address and test again with `Name: boardname`. A Teamtailor career site on the company's own domain is tested by its host name (`Name: careers.example.com`).
     4. **Check that each hit is the right company.** The same board name can belong to another firm. The probe prints the name the board gives for itself where the system has one, and three sample titles and locations: compare them with what the company does. Drop a hit you cannot confirm. An empty board without a name is never offered.
     5. **Show one table for approval**: `Company | Where | What it does | System`, grouped when it is long. Under it, name the companies that could not be read and why: another system, no board under any name tried, or a career site that asks in its `robots.txt` not to be used as input for AI models (the script refuses those, and so do you). Add nothing without the user's yes; let them strike and add names.
     6. **Say what to expect.** In these terms: most leadership roles on these boards also reach LinkedIn; the gain of a watchlist is seeing a role days earlier and seeing the roles that never get there. A career site always lists every open job, so the first run after companies are added screens every posting that passes the title filters once. Say roughly how many that is (the probe's counts help) and what it costs with the chosen model; later runs only see new postings.

     → `sources.ats.companies`: one entry per approved company, as the probe printed it (a Lever board at `jobs.eu.lever.co` keeps `"region": "eu"`; a Personio entry may carry `"language"`), plus a `sources.ats.location_match` regex so a global board does not flood the queue.
   - **LinkedIn (opt-in).** Say this in these words before asking: "LinkedIn search finds far more postings, but automated access is against LinkedIn's User Agreement even though the pages are public and no login is used. If you turn it on, it is for personal, low-volume use and at your own risk. The script keeps long delays and never runs twice at once." (Options: "Career sites only" / "Turn LinkedIn on, I understand the risk"). Never enable it without that explicit answer. → `sources.linkedin.enabled`.
10. **Screening and cost.** Explain: "After the rule filters, the survivors are read by Claude against your profile. That runs on your own Claude account each time the hunt runs. As a guide, a run that screens 20 to 60 postings has cost roughly 1.50 to 3 US dollars with a large model; a small model costs a fraction of that and is usually enough for a first screen." Then ask three things, one at a time:
    - Screening on or off? (Off = a free digest of everything that passed the rule filters, to read by hand.) → `screen_enabled`: `true` or `false`. If the Claude Code CLI is not installed on this machine, say so and write `false` (see the note on screening above). This key is how the scheduled run knows; the scheduler entry carries no screening flag.
    - Which model? (Options: "A small, cheap model" / "My default model" / "Let me name one") → `screen_model`. Only write a model name the user's Claude CLI accepts; if unsure, write `""` and say the default will be used.
    - How many postings may one run screen at most? (Options: 20 / 40 / 80 / "No cap") → `max_screen_per_run`. Write the number, or `null` for "No cap". Never leave the key out: an absent key means 40. State the worst-case cost of the chosen cap in plain numbers. Postings over the cap are not lost: `--screen-only` screens them later.
11. **Schedule.** Daily, at what time? Early morning is best: the briefing is ready with the first coffee.

### Step 3: Write the files

Write through a temp file and move it into place; never edit a config half-way.

1. **`scraper/hunt-config.json`**: start from the example's structure, fill in the answers, drop the `_comment` keys. Validate every regex compiles. Keep `queue_file` as `pipeline.md` and the Inbox heading as `### Inbox from the hunt` unless the workspace's `CLAUDE.md` (`AGENTS.md` in Codex) says the queue lives elsewhere. Leave `hours_once` at `0` and `claude_path` at `""` unless there is a reason (see Step 5 and Run now). Leave `retention_days` at `30` and `seen_retention_days` at `null`: the first clears old folders of rule-filtered postings, the second keeps the script's whole memory of seen postings, which is what you want unless `seen.json` has grown too large.
2. **`scraper/hunt/profile.md`**: a ONE-PAGE digest of the encyclopedia for the screener: who the user is in three lines; the differentiators a good posting lights up (five to eight bullets with real numbers); what they have never done and must not be matched on; location and language facts; compensation floors. No private notes, no interview history. State at the top that the encyclopedia wins where they disagree.
3. **`screening-criteria.md`**: if missing, derive it now (target roles and level, what would be a step down, geography and language, floors, hard disqualifiers, the traps for this profile, the strongest credentials). If it exists, append the new rules of judgement from questions 7–8 under a dated heading; never rewrite it.
4. **`pipeline.md`**: if missing, create it with the three tables described in the `/pipeline` skill.
5. **`.gitignore`**: if the workspace is a git repository, make sure the hunt's personal files are ignored: `scraper/hunt-config.json`, `scraper/hunt/`, `scraper/digest/`, `scraper/screening-log.md`, `scraper/out/`, `screening-criteria.md`, `pipeline.md`, `interviews/`. Append the missing lines; never remove a line. Say so if you add any. (`/setup` adds these and the rest of the personal paths, such as `encyclopedia/`, `jd-analysis/` and `tailored-cvs/`. If the user set the workspace up before that existed, name the paths that are still not ignored and offer to add them.)

### Step 4: Prove it works before scheduling

1. `python -X utf8 scraper/job_hunter.py --dry-run` must complete and show the sources, the queue file, and "profile: ok · criteria: ok".
2. Offer one supervised first run: `python -X utf8 scraper/job_hunter.py --hours 168` (a week's window; it screens if the user chose screening on; with LinkedIn enabled this can take an hour or more because of the delays; career sites take a minute). Read the digest together and tune (below) before trusting the schedule.

### Step 5: Schedule it

The script must run on the user's own machine: it needs the workspace files, and the user's home connection. Print the exact entry for their system, with the real absolute paths filled in (find Python with `where python` / `which python3`).

The entries carry no screening flag: whether a scheduled run screens is decided by `screen_enabled` in the config (question 10). An entry that already ends in `--screen` keeps working: the flag turns screening on for that run whatever the config says.

**Windows (Task Scheduler)**, one line in a terminal:
```
schtasks /create /tn "CareerCoach-JobHunt" /sc daily /st 06:40 /tr "\"C:\path\to\python.exe\" -X utf8 \"C:\path\to\workspace\scraper\job_hunter.py\""
```

**macOS / Linux (cron)**, via `crontab -e`:
```
40 6 * * * cd /path/to/workspace && /usr/bin/python3 -X utf8 scraper/job_hunter.py >> scraper/hunt/cron.log 2>&1
```

**macOS (launchd).** Not tested on a Mac by the maintainers: the file below follows Apple's documented format, so check the first run in the log. Save it as `~/Library/LaunchAgents/com.careercoach.jobhunt.plist` with the real paths:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.careercoach.jobhunt</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string>-X</string>
    <string>utf8</string>
    <string>/path/to/workspace/scraper/job_hunter.py</string>
  </array>
  <key>WorkingDirectory</key>
  <string>/path/to/workspace</string>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key>
    <integer>6</integer>
    <key>Minute</key>
    <integer>40</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>/path/to/workspace/scraper/hunt/launchd.log</string>
  <key>StandardErrorPath</key>
  <string>/path/to/workspace/scraper/hunt/launchd.log</string>
</dict>
</plist>
```
Then `launchctl load ~/Library/LaunchAgents/com.careercoach.jobhunt.plist`. To remove it: `launchctl unload` with the same path. launchd starts programs with a short `PATH`: if the dry run or the log says the Claude program was not found, set `claude_path` in the config to its full path.

Do not create the scheduled task yourself unless the user asks you to; show the command and let them run it. Tell them: the machine must be on at that time. After a missed day, career-site sources lose nothing, because they always list every open job of a company. LinkedIn is searched by date: its look-back window (`hours`, 48 by default) covers one missed day, and a longer gap needs one run with a wider window (`--hours 96`).

Finish with: "Each morning, run `/brief`. It reads the digest, checks for repeats, triages the Inbox and shows your queue."

---

## Run now

1. Check no run is active: if `scraper/hunt/hunt.lock` exists and was touched in the last 90 minutes, a run is in progress. Do not start a second one (both would write `seen.json`); report the tail of `scraper/hunt/run.log` instead.
2. Run `python -X utf8 scraper/job_hunter.py` in the background (it can take long with LinkedIn enabled). It screens when `screen_enabled` is true in the config. Options:
   - `--screen` screens in this run even if the config says off; `--no-screen` never calls the model in this run, whatever the config says (a free rule-filter-only digest).
   - `--hours N` gives a wider LinkedIn window after a gap. For a scheduled run you cannot start by hand, set `hours_once` in the config instead: the first run after the file is saved uses that window, later runs do not. The script never edits the config (it notes the use in `scraper/hunt/state.json`), so set `hours_once` back to `0` the next time you edit the file: saving the file with the key still set arms it again.
   - `--screen-only` does no search. It screens the saved postings of the last 7 days that have no verdict yet, newest first, up to `max_screen_per_run`. Use it after a failed model step or when a run reached the cap: the run log and the digest say how many postings were left and name this flag.
3. When it finishes, continue with the `/brief` skill.

## Tune

Every correction makes the next run better. This is the same learning loop as the encyclopedia.

1. Find the posting: `scraper/hunt/<day>/<id>.md` for the text, `scraper/hunt/seen.json` for what happened to it (`filtered` with a reason, `duplicate` with the id it duplicates, or `screened` with a verdict and line), the day's digest for context. Title reasons are `title-level` (failed `title_require`) and `title-field` (failed `title_domain_require`); entries written before the rename say `title-not-leadership` and `title-not-tech`, which mean the same.
2. Diagnose where it went wrong:
   - **Never found** → a missing search title or location, or a company not on the watchlist: edit `hunt-config.json`. For a company, test its board first with `--probe-boards "Name"` and add the entry it prints.
   - **Dropped by a title or rule filter** → loosen or tighten the regex or rule in `hunt-config.json`. Test with `--dry-run` before keeping the change, and tell the user the numbers:
     - `python -X utf8 scraper/job_hunter.py --dry-run --days 7` covers the last 7 saved days (1 to 30; add `--day YYYY-MM-DD` to end the window on another day). It re-evaluates the postings that passed and the postings a rule filter dropped (`scraper/hunt/<day>/filtered/`), and prints the flips: "kept -> filtered" measures a tightened rule, "filtered -> kept" a loosened one.
     - For a **title rule**, read the section "title rules over seen.json": it runs the title rules over every title the script remembers and counts the flips, for the window and for the whole file. Add `--verbose` to see the titles; without it only counts and ids are printed.
     - State the limits; the dry run prints them itself. A title that would now pass was never downloaded, so nobody knows yet whether the posting would pass the rule filters and the model: that shows in the next run. Postings a rule filter dropped before this release were not saved, and `filtered/` folders older than `retention_days` (30) are removed, so a loosened rule can only be measured on recent days. Nothing is screened again.
   - **Dropped by a location rule although the posting is also open elsewhere** ("Lisbon; Berlin; London" against a rule about one country) → set `"only_if_all_locations_match": true` on that rule. The dry run measures the change like any other loosened rule.
   - **Recorded as `duplicate`** → the posting was already on record under another id: same company and title as a posting that was kept, or same company, title and location as a posting a filter dropped or another new posting of the run. The same title in another city is read again when the earlier one was filtered. If a duplicate was a real second seat the user wants, give them the link from the digest and run `/jd` on it by hand.
   - **Wrong verdict from the model** → a missing or unclear rule of judgement. Append one dated, concrete rule to `screening-criteria.md` ("A 'Head of X' under a Senior Director is a step down: skip unless…"). Never edit the script's prompt for a personal rule.
3. Tell the user exactly what you changed, in one line. Keep a backup of the config before any edit (`scraper/hunt/hunt-config.backup-<date>.json`).

## Status

Report in a few lines: last run start and end from `scraper/hunt/run.log`; counts from the last digest heading (cards, new, filtered, screened or "candidates (not screened)", strong, worth a look, model cost); how many HTTP 429 back-offs the last run logged (a rising number means: raise `search_delay`); how many postings are queued for the next run (`pending` in `seen.json`); how many saved postings of the last 7 days have no verdict yet (`--dry-run` prints the number; `--screen-only` screens them); when the queue was last checked for closed postings (`last_check_open` in `scraper/hunt/state.json`); Inbox and Queue sizes in `pipeline.md`; whether the scheduled task exists:

- Windows: `schtasks /query /tn CareerCoach-JobHunt`
- cron (macOS, Linux): `crontab -l`
- launchd (macOS): `launchctl list | grep com.careercoach.jobhunt` (a line means it is loaded; not tested on a Mac by the maintainers)

## Check open

Postings close, often within days. Run:

```
python -X utf8 scraper/job_hunter.py --check-open
```

It checks every posting linked from the queue file. Add `--mark` to write "⚠ closed <date>" into the Recommendation cell of closed rows. Report the closed ones and offer to move them to the Closed table (see `/pipeline`).

- **LinkedIn links are only requested when the LinkedIn source is on** (`sources.linkedin.enabled`). With the source off they are reported as "not checked (LinkedIn source is off)". `--include-linkedin` requests them anyway: use it only after telling the user what Setup question 9 says about LinkedIn's User Agreement, and only on their explicit yes. Otherwise ask them to open those links themselves.
- **A LinkedIn page with no apply button counts as closed.** The public, logged-out page never prints "Not currently accepting applications"; a paused posting simply loses its button. So "closed" on a LinkedIn link can also mean "paused".
- **The time of each check is recorded** in `scraper/hunt/state.json` (`last_check_open`), and the script prints the previous one. `/brief` uses it to decide when to check again.
- **`--mark` takes the hunt's lock.** It rewrites the queue file, and a running hunt appends to the same file. While a hunt is running, `--check-open --mark` checks nothing, prints "A hunt is running" and exits with code 2: wait for the hunt to finish, or run the check without `--mark` and mark the rows by hand. A check without `--mark` only reads and can always run; if a hunt is running it says that the time of the check was not recorded. Never use `--force-unlock` to get past a hunt that is alive.
- Remind the user of the limit the script prints itself: **an open LinkedIn card does not prove the employer's own portal still accepts applications.** When a posting redirects to a company portal, the portal is the truth.

---

## Honest limits to state when asked

- The hunt finds what its searches and watchlist cover, nothing else. A weekly manual look at the user's favourite sources is still worth it; anything found by hand goes through `/screen` or `/jd` into the same queue.
- Six career-site systems can be watched. A company on another system (SmartRecruiters, Recruitee, Workday and company-built sites among them) cannot: look at it by hand. A Personio or Teamtailor career site that asks not to be used as input for AI models is not read either.
- A watchlist mostly shows earlier what LinkedIn shows later. Its own finds are the roles a company never posts there.
- Screening is a pre-filter. `/jd` verdicts have overturned screening verdicts in both directions.
- A posting the model gives no verdict for is not lost: it is listed in the digest under "Not screened" and `--screen-only` screens it.
- Rate limits are normal with LinkedIn enabled: the script backs off, queues what it could not fetch, and catches up on the next run. A slow run is not a stuck run.
