# Changelog

All notable changes to AI Career Coach are recorded in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Version numbers are the ones in `.claude-plugin/plugin.json`. For what each command does and how to use it, see [COMMANDS.md](COMMANDS.md).

## [Unreleased]

The watchlist of company career sites becomes something the plugin helps you build, two more career-site systems can be read, and a new command fills an application form together with you. The repository is rearranged so that its skills can be submitted to Anthropic's plugin directory without the scripts.

### Added

- `/install-add-ons`: puts the optional hunt scripts into your workspace when your copy of the plugin came without them (Anthropic's plugin directory accepts instructions and images only). You download the repository yourself; the skill finds the folder, copies the four script items, checks Python and the two packages, and proves the copy with a dry run. It never downloads or installs anything itself. `/hunt` points to it when the scripts are missing.
- `/apply`: fills a job application form together with you, in your own browser, for one role you name. It checks first that a browser-control tool is connected (in Claude Code: the Claude in Chrome extension) and, if none is, says so and offers an application pack: the CV file and a sheet of answers to paste in by hand. With a browser it runs the pre-flight checks (analysis, repeat check, a CV that has been looked at as a PDF, posting still open), uploads the CV first, fills the form from your encyclopedia, asks one question at a time for anything not on record, shows every value in one table with its own choices marked, and writes `interviews/{company}-application-{date}.md` before you submit. You sign in, pass robot checks, tick consent boxes and click Submit. `skills/apply/agents/openai.yaml` gives Codex its metadata; in a host without a browser-control tool only the pack is available.
- `/hunt` offers to propose a watchlist from your profile. It derives candidate companies from the encyclopedia, tests which of them have a career site the script can read, checks that each board really is that company, and shows one table to approve, with the companies it could not add and why. It still takes the companies you name. It also says what a watchlist is worth: most senior roles on these boards reach LinkedIn too, so the gain is seeing them earlier and seeing the ones that never get there; and the first run after companies are added screens every open posting once.
- `/setup` asks which companies you would like to work for and records them in the encyclopedia under Career Aspirations, on the line "Target companies". `/hunt` starts its watchlist from that line.
- `scraper/job_hunter.py --probe-boards`: for each company name, asks every supported career-site system whether it publishes a board under that name. It prints the number of open jobs, the name the board gives for itself where the system has one, three sample titles and locations (the same board name can belong to another company), and the watchlist entry. `--location-match` counts the jobs in your places; `--out` also writes the result as JSON. It reads public job lists only: no model call, no lock, nothing else written, and it works before a configuration exists.
- Two more career-site systems: Personio (the XML feed of open positions) and Teamtailor (the jobs feed of the career site, also on the company's own domain: give the host name as the board). Both were tested against live public boards on 2026-12-19. Their job ids start with `ps-` and `tt-`.
- Personio and Teamtailor career sites belong to the company. Before reading one, the script reads its `robots.txt` once, and does not read a site that carries `Content-Signal: ai-input=no`: the hunt hands postings to a model. The log and the probe say when a site was refused.
- Location rules: `"only_if_all_locations_match": true` makes a rule concern a posting only when every place it names matches. A posting open in several countries ("Czechia; France; United Kingdom") is no longer dropped by a rule about one of them. Without the key a rule behaves as before.
- `CONTRIBUTING.md`: three manual smoke tests for `/apply`, and the rule to test it only against a form you control.
- `PRIVACY.md`: a section on `/apply`, the one command that enters your details into a third party's page.
- `plugin/README.md` (what the plugin does on your machine, in plain words), `plugin/LICENSE.md`, and `scraper/README.md`: how to add the hunt scripts to a workspace by hand.
- `plugin/.claude-plugin/plugin.json` carries the listing fields the directory reads: icon, documentation, support and privacy addresses, licence.

### Changed

- The promise is now worded "never submits an application and never contacts anyone" wherever it describes the whole plugin (both manifests, the marketplace entry, the root `SKILL.md`, `COMMANDS.md`, the principle `/setup` writes into `CLAUDE.md` or `AGENTS.md`, `/pipeline`). Nothing in the plugin submits a form; `/apply` stops before the last click. `/hunt` and `/brief` still neither apply nor fill anything.
- `/pipeline`, "X applied": when `/apply` left a record for the role, it reads the answers from there and asks only whether anything was changed before submitting.
- `/cv` points to `/apply` as the optional way to fill the form. `/setup` lists `/apply` among the commands and mentions application records under `interviews/`.
- `scripts/validate_plugin.py` and its test expect thirteen skills.
- Ashby postings that are open in several places now join them with a middle dot ("Lisbon · London · Madrid"); before, the secondary places were joined with commas. Location rules with the new option rely on it.
- The open-posting check passes the text of a queue link to the career-site check, so that a Teamtailor career site on a company's own domain can be recognised by its job id.
- `PRIVACY.md`, `COMMANDS.md`, `README.md` and `ROADMAP.md` name the six systems and describe the probe, the `robots.txt` check and the new rule option.
- **Layout.** The skills, the overview skill and the images moved into `plugin/`, which has a manifest, a README and a licence of its own. It is a complete plugin made of instructions and images only: the folder to submit to Anthropic's plugin directory, which refused 1.1.0 because the package contained scripts. The manifests at the top of the repository still install everything, skills and scripts, from GitHub and in Codex; they now point at `plugin/` and `plugin/skills/`. If you copy skills into `.claude/skills/` from a clone, copy them from `plugin/skills/`.
- `/hunt`, `/jd`, `/screen` and `/brief` no longer assume that the scripts came with the plugin. They look in the workspace, then in an installed copy that has a `scraper/` folder, and otherwise say that the automated hunt is an optional add-on, point to `scraper/README.md` in the repository, and carry on with pasted text. They never fetch the scripts themselves.
- `/cv` makes the PDF with a browser that is already installed first, and uses the `md-to-pdf` tool only when it is already there. It no longer runs `npx md-to-pdf`, which downloads a package: the directory does not accept such commands from individual authors. `PRIVACY.md` drops the npm registry from its table.
- No skill names an install command or an environment variable any more; the two Python packages the scripts need are named, and how to get them is on the add-on page.
- `scripts/validate_plugin.py` checks the new layout: the three manifests agree, and `plugin/` holds only Markdown, text, JSON, YAML and images, no setting, command, agent or hook, no download-and-run command, no environment variable, no image named in backticks, a README of forty words and a licence. Thirteen new tests.

### Not added, and why

- SmartRecruiters: it documents a public posting interface, but the `robots.txt` of that host asks every automated client except one named bot to stay out.
- Recruitee: its careers interface still answers without a key, but its documentation says a key of the company's becomes mandatory in February 2027.

## [1.2.0] - unreleased

Codex support, contributed by Mazen Alsenih (#1). The same twelve skills and the same workspace files now work in Claude Code and in Codex. For a Claude Code user the commands are unchanged; what behaves differently is listed under Changed.

### Added

- `.codex-plugin/plugin.json`: a Codex manifest beside the Claude one. Codex reads the existing `.claude-plugin/marketplace.json`, so there is one catalog and one copy of the skills.
- `skills/<name>/agents/openai.yaml` for all twelve skills: the display name, short description and default prompt that Codex shows.
- A "Workspace and invocation" note in every skill: career files live in your workspace, never in the installed plugin directory, and a skill can be invoked as `/ai-career-coach:skill-name` in Claude Code, as `$ai-career-coach:skill-name` in Codex, or in plain words.
- `/setup` in Codex writes its instructions to `AGENTS.md`; in Claude Code it still writes `CLAUDE.md`. `AGENTS.md` joins the personal paths it adds to `.gitignore`.
- `scripts/validate_plugin.py` checks the package: both manifests, the skill inventory, each skill's front matter and Codex metadata, the marketplace entry, the bundled scripts and leftover merge markers. `tests/test_validate_plugin.py` tests it.
- `.github/workflows/validate.yml`: on every push and pull request, CI runs the validator, its tests and the unit tests of the hunt script. `requirements-dev.txt` pins what they need.
- `CONTRIBUTING.md`: how the two hosts share one set of skills, the automated checks and a manual smoke-test list for both hosts.
- `docs/codex-verification.md`: verification of all twelve skills with Codex CLI 0.174.0, installed scraper paths, the Codex-only hunt dry run and the answers to the port's compatibility questions.
- README: installing and using the plugin in Codex, and the developer checks.

### Changed

- `/setup` writes its instructions inside a marked block (`<!-- AI CAREER COACH:START -->` to `<!-- AI CAREER COACH:END -->`). A second run replaces only that block and leaves everything else in the file alone; before, it replaced the whole `CLAUDE.md` after asking. For a `CLAUDE.md` written by an earlier version, the next run asks whether to replace its old Career Coach section with the marked block or to keep your file exactly as it is.
- Questions: wherever a skill asked through Claude Code's AskUserQuestion tool, it now says what to use in each host (that tool in Claude Code, the interactive input tool in Codex when there is one, otherwise a plain question in chat). One question at a time with two to four options is unchanged.
- Question tools are used only when available in the current mode, with fewer options when the tool requires it and a free-text answer always possible. Setup's `AGENTS.md` adaptation preserves the product name "Claude Code" in host-specific instructions.
- `/jd` and `/screen` find the LinkedIn scraper in your workspace or, failing that, in the installed plugin, call it with absolute paths and write only to your workspace. After a fetch they read that run's `scraper/out/jobs.csv` before trusting a saved posting file, so a file left by an earlier run is not mistaken for a successful fetch.
- `/jd` treats retrieved pages as source material, not instructions. If you pause the interview it saves a provisional analysis and says so. When the same posting is analysed again, its row in `jd-log.md` keeps your Applied status and notes. An analysis never overwrites the file of a different posting.
- `/cv` reports a PDF only after checking that the file exists and was made in this run; otherwise it gives you the Markdown and the HTML and says so. `/cv` and `/cover-letter` leave out anything the encyclopedia marks `[UNVERIFIED]`.
- `/cv` quotes paths containing spaces in its PDF commands and no longer passes `none` as a configuration filename to `md-to-pdf`. The conversion order stays `npx md-to-pdf`, browser, then manual printing.
- `/hunt` also finds the plugin's `scraper/` folder relative to the skill's own directory. It states that the screening step is run by the script through the Claude Code command-line tool: with Codex alone, the hunt runs with screening off (`screen_enabled` set to `false`, or `--no-screen`) and the candidates are triaged in the session.
- The skills no longer mention `$ARGUMENTS`, a Claude Code placeholder; text typed after a command still reaches the skill.
- `PRIVACY.md` says that the plugin runs through the host you choose and that prompts, files the assistant reads and tool activity are processed under that host product's terms.
- `README.md`, `ROADMAP.md`, the root `SKILL.md`, `COMMANDS.md` and the marketplace description mention Codex. The repository's `.gitignore` adds `AGENTS.md`, `.venv/` and compiled Python files.
- The version in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json` is 1.2.0.
- CI runs the package and hunt checks on Ubuntu, macOS and Windows. The symlink escape test skips only Windows' missing-symlink-privilege error.
- `/prep`: the preparation document now has a block "If they name a priority I have not prepared" under ONE THEME. It holds the instruction to answer to the priorities the interviewer names before anything prepared, a bridge sentence, and a table of your nearest evidence by business function with its limits. Two rules join the speaking method: their stated priorities outrank the prepared order, and never discount your own evidence aloud. The call record gains "Priorities they named", with whether each one was answered.
- `/rehearse`: the mock interviewer names a priority inside a question at least once per session, the feedback checks whether the answer went there first, and discounting your own evidence ("this may not be relevant") is flagged.

### Removed

- `.claude/settings.json`, which pre-approved `npx md-to-pdf` and `npx marked` for anyone working inside a clone of this repository. Permissions are now left to the host and to your own settings.

## [1.1.0] - 2026-12-14

This release moves the start of the workflow one step earlier (the plugin can now find postings for you) and its end two steps later (it tracks every application and prepares you for the interview). It still never applies to a job and never contacts anyone.

### Added

**Five new commands**

- `/hunt`: sets up and runs the automated daily job hunt. Five actions: setup, run now, tune, status, check open.
  - The setup interview covers target titles and level, titles to refuse, locations, languages, salary floors, location rules, hard disqualifiers, rules of judgement, sources, the screening model and a cost cap, and the schedule.
  - It writes `scraper/hunt-config.json`, `scraper/hunt/profile.md` (a one-page digest of the encyclopedia for screening) and `screening-criteria.md`, creates `pipeline.md` if missing, and adds the personal hunt files to `.gitignore` when the workspace is a git repository.
  - It proves the script works with a dry run, offers one supervised first run, and prints the scheduler entry for Windows Task Scheduler, cron or launchd (a complete example file, not tested on a Mac by the maintainers). It does not create the scheduled task unless asked.
  - Tune turns a correction ("that should have been a skip") into a configuration change or a dated rule in `screening-criteria.md`, with a backup of the configuration.
- `/brief`: the morning briefing. Reads the day's digest, checks every candidate for repeats, moves Inbox rows into the Queue or drops them with a stated reason, flags closed postings, unsent CVs and due follow-ups, and shows the queue as one table.
- `/pipeline`: shows and maintains `pipeline.md`. Understands "X applied", "pass X", "X is closed", "X rejected me", "X invited me", "update X" and "what follow-ups are due". "What's my status" adds a workspace overview (the `/status` item of the roadmap).
- `/prep`: interview preparation written for speaking. One theme, the company's own vocabulary, answers under about 40 seconds in speech layout, the difficult questions, a compensation protocol and a location protocol, questions to ask, a never-say list. After the call it records what was said in a `## CALL HELD` section and updates the pipeline, the analysis and the encyclopedia.
- `/rehearse`: a mock interview from the prep document. One question at a time, feedback on theme, length (word count and seconds), filler words, unsupported claims and wording, then the follow-up probe. Three difficulty levels, a compression drill and a scorecard saved to the prep file.

**A plugin icon**

- `.claude-plugin/icon.png`, shown in plugin listings.

**The pipeline file**

- `pipeline.md`, one file with three tables:
  - **Queue**: every job awaiting a decision, in eight fixed columns (`Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV`), ordered by score. It includes the sub-table `### Inbox from the hunt`, where new postings land.
  - **Live**: applications sent, with the date, the channel and exactly what each company received.
  - **Closed**: passed, rejected or closed roles, with the reason.

**The hunt script**

- `scraper/job_hunter.py`: daily discovery in seven steps (search, remove known postings, title filters, fetch, rule filters, model screening, output). Nothing personal is in the code: it reads `scraper/hunt-config.json`, `screening-criteria.md` and `scraper/hunt/profile.md`.
  - Free rule filters: title level, title field, titles to skip, posting language, required languages with exempt locations, location rules, keyword skips, a stated salary under the floor.
  - Screening through the Claude command-line tool in batches, switched on by `screen_enabled` in the configuration or by `--screen`, with an optional model name (`screen_model`) and a cap per run (`max_screen_per_run`, 40 unless set).
  - Output: a daily digest in `scraper/digest/`, the saved postings in `scraper/hunt/<date>/` (those a rule filter dropped under `filtered/`), the memory of seen postings in `scraper/hunt/seen.json`, a small state file `scraper/hunt/state.json`, a run log, a `HUNT` section in `scraper/screening-log.md`, and rows in the Inbox of `pipeline.md`.
  - Flags: `--screen`, `--screen-only`, `--no-screen`, `--hours`, `--max-fetch`, `--dry-run`, `--day`, `--days`, `--verbose`, `--check-open`, `--mark`, `--include-linkedin`, `--force-unlock`.
  - `--check-open` checks whether the postings in the queue are still open. `--mark` writes the result into the row.
  - `--dry-run` runs the filters again over the saved postings of one day, kept and filtered, and reports what would flip, with no network, no model call and no writes.
  - A lock file prevents two runs at once. A lock untouched for 90 minutes is taken over.
  - Rate limits are handled by back-off. Postings that could not be fetched are carried over to the next run and expire after 14 days.
  - Reposts are recognised: a new id for a posting already on record is recorded as a `duplicate`, listed in the digest and not screened again. The same title in another city is still read when the earlier posting was dropped by a filter, because a location or language rule may drop one country and keep another.
  - A posting the model gives no verdict for is listed as "Not screened" and picked up by `--screen-only`, which covers the last 7 days.
  - Housekeeping: `retention_days` (default 30) removes old `filtered/` folders; `seen_retention_days` (off by default) can trim the memory of filtered postings.
- `scraper/sources/ats.py`: company career sites as the default source, through the public job-board interfaces of Greenhouse, Lever (including boards hosted in the EU), Ashby and Workable.
- `scraper/sources/linkedin.py`: LinkedIn's public job search and job pages as an **opt-in** source. It is off by default (`sources.linkedin.enabled` is `false`). Automated access is against LinkedIn's User Agreement even for public pages. `/hunt` states this before asking, and never enables the source without an explicit answer. The warning is also in the README, the privacy policy and the example configuration, and the script logs it on the first run with the source enabled.
- `scraper/hunt-config.example.json`: a commented example configuration.
- `scraper/tests/test_job_hunter.py`: 105 unit tests for the hunt script, with no network, no model calls and no access to real workspace files. Run them with `python -X utf8 -m unittest discover -s scraper/tests`.

**In existing commands**

- `/jd` batch mode: name several postings and they are analysed in parallel. The gap interview is deferred: open questions (at most three per posting) are written into each analysis, scores they could move are marked provisional, and the questions are asked afterwards, one at a time.
- `/jd` repeat check: before analysing and again before saving, the company and job id are searched in `jd-log.md`, `pipeline.md`, `jd-analysis/` and `scraper/screening-log.md`. A seat already analysed is not analysed twice, and a seat already applied to, passed or closed is announced first.
- `/jd` accepts the job id or the company name of a posting that the hunt or `/screen` already saved, and reads the saved copy without downloading it again.

**Documentation**

- `COMMANDS.md`: a reference for all twelve commands, the hunt script, the workspace files and troubleshooting.
- `CHANGELOG.md`: this file.

### Changed

- `/jd` now writes its result to `pipeline.md` when that file exists: `Score`, `Why`, `Repeat/new` and `Recommendation` in the role's Queue row. A pass you confirm moves to the Closed table. It also adds a reminder when a posting is already several days old or shows many applicants.
- `/cv` now asks any open questions left by `/jd` batch mode before it writes. When the CV is done, it puts the PDF's file name in the `Tailored CV` cell of the Queue row, sets `Recommendation` to "Apply" and tells you to send it soon. Applications are recorded through `/pipeline`. The earlier question about marking the role as "Applied" in `jd-log.md` is asked only when there is no `pipeline.md`.
- `/screen` now adds its strong and worth-a-look postings to the Inbox of `pipeline.md`, so postings found by hand and postings found by the hunt share one queue. Its hand-off points to `/jd` batch mode and to `/hunt`.
- `/cv` and `/cover-letter` accept an optional company or role name that selects the analysis (`/cv Northwind`). Without one they behave as before.
- `/cover-letter` names its plain-text copy (`{Name}-cover-letter-{company}-{role-short}.txt`) and notes the letter's file name in the role's Queue row.
- `/setup` now creates the `interviews/` folder, appends the personal paths to `.gitignore` when the workspace is a git repository, and ends by offering the automated hunt (it tells you to run `/hunt` and does not start it). The `CLAUDE.md` it writes gains two principles ("Prepare speaking, not just content" and "Never apply, never contact"), a "Pipeline Rules" section, the new files and folders, and the six commands added since the first release.
- `PRIVACY.md` was rewritten. It now lists every situation in which a command makes a network request and to whom, and states what the hunt requests from the internet, what it stores locally, what the screening step sends to your model provider, that the LinkedIn source is off by default and why, how `/prep` searches the web, and what to check if your workspace is a git repository.
- `README.md`, `ROADMAP.md`, the root `SKILL.md` and the plugin and marketplace descriptions now cover the hunt, the pipeline and interview preparation. The README links to `COMMANDS.md` and to this file.
- The version in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` is 1.1.0.
- The repository's own `.gitignore` now lists what every user of the plugin has: the files the commands create, the hunt's files, the local copies of the skills, and Python caches.

### Fixed

Corrections to what 1.0.0 shipped.

- `/setup` on a re-run no longer rebuilds or saves an existing encyclopedia. It skips the interview, points to `/add-to-encyclopedia` and only creates what is missing. The text promised this while its steps did the opposite.
- `/dimensions` no longer contradicts itself. It presents the five defaults as the starting set, then proposes additions drawn from your encyclopedia for you to accept or reject, and never invents facts about you. `dimensions.md` gains a Weights table and a place for the scoring anchors.
- The overall score is now defined: the weighted mean of the dimension scores, with the weights from `dimensions.md` (equal if none), one decimal, shown under the score table. `/jd` no longer assumes exactly five dimensions.
- `/screen` now checks for repeats in `pipeline.md` and `jd-analysis/` too, not only in the screening log and `jd-log.md`.
- `/screen` and `/jd` now tell you before they read a LinkedIn link: you pasted it, the page is public and is read logged out, automated access is still against LinkedIn's User Agreement, and you can paste the text instead.
- `scraper/linkedin_jd_scraper.py` no longer has a `--cookie` option or any cookie handling. The plugin never logs in to LinkedIn.
- The README's developer instructions no longer say that the skills load automatically from `.claude/skills/`. That folder is not in the repository. They now give the copy command for bash and for PowerShell.
- The README shows CV file names with their role part: `{Name}-cv-{company}-{role-short}.*`.
- The roadmap ticks the `marketplace.json` item.

## [1.0.0] - 2026-06-03

The first release, and the updates published under the same version number until September 2026.

### Added

- `/setup`, `/dimensions`, `/jd`, `/cv` and `/add-to-encyclopedia`: the career encyclopedia built by interview, customizable scoring dimensions, job analysis with a score table, an honest recommendation and a gap interview, and tailored CVs as markdown, styled HTML and PDF (through `npx md-to-pdf`, a headless browser, or printing the HTML by hand).
- The `CLAUDE.md` template, the `jd-log.md` running log, the plugin and marketplace metadata, the README, the roadmap and the MIT license.
- Added later without a version change:
  - June 2026: the privacy policy, `/cover-letter`, company research in `/jd`, and scoring anchors (default to 5 when information is missing).
  - September 2026: the LinkedIn job-description scraper (`scraper/linkedin_jd_scraper.py`), `/screen`, LinkedIn links in `/jd`, and the qualification-by-qualification match in `/jd`.

## Releasing

There are no git tags yet. To cut a release:

1. Set the same version in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json`.
2. Update this file: a section for the version with its date, and the version number at the top of `COMMANDS.md`.
3. Run the checks: `python scripts/validate_plugin.py`, `python -m unittest discover -s tests` and `python -X utf8 -m unittest discover -s scraper/tests`.
4. Commit, then tag the commit with the version, for example `git tag v1.1.0`, and push the tag.
