# AI Career Coach: command reference

This is the reference for version 1.1.0. The [README](README.md) explains the ideas. This file tells you what to type, what each command asks you, which files it touches and what comes back.

Every example below is invented. The candidate ("Sam Example") and the companies ("Northwind Robotics", "Fabrikam Health", "Contoso Logistics" and so on) do not exist.

Three rules hold for every command:

- **It never submits an application and never contacts anyone.** The plugin finds, analyses, writes and prepares. With `/apply` it can fill an application form with you in your own browser; giving consent, clicking Submit and writing to people are always your own acts.
- **It never invents experience.** Everything it writes about you comes from your career encyclopedia. Work your team did under your leadership is recorded as led, not as done by you.
- **It asks one question at a time**, with two to four ready-made answers. You can always pick "Other" and type your own.

You type commands in Claude Code, inside your workspace folder. Each command also starts when you say what you want in plain words ("analyze this job", "Northwind applied"). The phrases each command listens for are listed in its section.

**In Codex** (from version 1.2.0) the commands are the same skills, and so are the files. Where this reference says `/jd`, type `$ai-career-coach:jd`, pick the skill in the skill picker, or say it in plain words; in Claude Code the namespaced form is `/ai-career-coach:jd`. `/setup` writes its instructions to `AGENTS.md` there instead of `CLAUDE.md`. One difference: the screening step of the hunt is run by the script through the Claude command-line tool, so without that tool the hunt runs with screening off (`screen_enabled` set to `false`, or `--no-screen`), and its digest lists candidates that were not screened. See [/hunt](#hunt).

## Contents

1. [Which command when](#which-command-when)
2. [A week with the plugin](#a-week-with-the-plugin)
3. [The commands](#the-commands)
   - [/setup](#setup)
   - [/dimensions](#dimensions)
   - [/add-to-encyclopedia](#add-to-encyclopedia)
   - [/hunt](#hunt)
   - [/brief](#brief)
   - [/install-add-ons](#install-add-ons)
   - [/screen](#screen)
   - [/jd](#jd)
   - [/cv](#cv)
   - [/cover-letter](#cover-letter)
   - [/apply](#apply)
   - [/pipeline](#pipeline)
   - [/prep](#prep)
   - [/rehearse](#rehearse)
4. [The hunt script reference](#the-hunt-script-reference)
5. [Files in your workspace](#files-in-your-workspace)
6. [Troubleshooting](#troubleshooting)

## Which command when

| Your situation | Command |
|---|---|
| I just installed the plugin | `/setup` |
| I want to change how jobs are scored | `/dimensions` |
| I have a new CV, a LinkedIn export, or I remembered something about my career | `/add-to-encyclopedia` |
| I want it to find postings for me every day | `/hunt` |
| The hunt says its scripts are missing | `/install-add-ons` |
| What should I do today? | `/brief` |
| I have twenty LinkedIn links and want a quick first read | `/screen` |
| I found a posting and want a real answer: apply or pass | `/jd` |
| I want several postings analysed in one go | `/jd` with several names (batch mode) |
| The analysis says apply, and I need a CV | `/cv` |
| The form wants a letter | `/cover-letter` |
| I want help filling in the application form | `/apply` (needs a browser connected; you submit) |
| I applied | `/pipeline` ("Northwind applied") |
| I do not want this one | `/pipeline` ("pass Fabrikam") |
| They rejected me, or the posting closed | `/pipeline` ("Contoso rejected me", "Contoso is closed") |
| What is still open? Which finished CVs have I not sent? | `/pipeline` |
| I got a call | `/prep` |
| The call is tomorrow | `/rehearse` |
| The call is over | `/prep` again, with your notes or the transcript pasted in |
| The hunt showed me the wrong kind of job, or missed a good one | `/hunt` ("that should have been a skip") |
| Are the postings in my queue still open? | `/hunt` ("are these still open?") |

## A week with the plugin

Sam Example is an operations manager looking for a Head of Operations role. This is one invented week, to show the order of the commands and what each one leaves behind.

**Saturday: set up.** Sam creates an empty folder, starts Claude Code in it and types `/setup`. Sam pastes an old CV and answers the clarifying questions, one at a time (team sizes, why each job ended, what kind of role comes next, the salary floor). The result is `encyclopedia/career-encyclopedia.md`. Sam then runs `/dimensions` and keeps the five default dimensions.

Sam runs `/hunt`. It proposes search titles from the encyclopedia, asks about locations, languages and the salary floor, and asks which companies to watch. Sam names four. Northwind Robotics, Fabrikam Health and Contoso Logistics run their careers pages on supported systems and are added. Tailspin Energy uses another system, so `/hunt` says it could not be added. Sam leaves LinkedIn switched off, turns screening on, and chooses a small model and a cap of 20 postings per run. `/hunt` writes the configuration, does a dry run, offers one supervised first run, and prints the scheduler command for Sam to run.

**Monday: the first briefing.** The script ran at 06:40. Sam types `/brief`. Two rows are new: Northwind Robotics and Fabrikam Health. Three others were dropped at triage, each named with a short reason. Sam types `/jd Northwind, Fabrikam`. The two analyses run in parallel and come back as one table: Northwind 7.8, Fabrikam 5.9 and provisional, because one question is open. Sam answers that question, the Fabrikam score drops, and Sam types `pass Fabrikam`. The row moves to the Closed table with Sam's reason.

**Tuesday: the CV.** Sam types `/cv`. It writes three files in `tailored-cvs/` (markdown, HTML, PDF), puts the PDF's name in the Northwind row and says: send it soon. Sam applies on the company's own portal (with a browser connected, `/apply Northwind` would have filled the form with Sam and stopped before Submit) and types `Northwind applied`. `/pipeline` asks which channel, which CV file and what was entered in the salary field, then moves the row to the Live table with a follow-up date.

**Wednesday: three links from a friend.** Sam pastes three LinkedIn job links after `/screen`. It says that it is about to read the three public pages, logged out, and that Sam could paste the text instead. One posting is worth a look and lands in the Inbox. Two are skips, with one line each.

**Thursday: an invitation.** Northwind's recruiter proposes a call. Sam types `Northwind invited me`. `/pipeline` updates the Live row and offers `/prep`. `/prep` asks who the interviewer is, reads the exact CV that was sent, and writes `interviews/northwind-robotics-screen-prep-2027-03-11.md`: one theme, a spoken opening, the hard questions, what to say about salary.

**Friday: rehearsal.** Sam types `/rehearse`, picks "Realistic" and answers aloud with dictation. The first answer runs to 56 seconds. The feedback says what to cut. The session ends with a scorecard, saved at the end of the prep file.

**The following Monday: after the call.** Sam pastes the notes into `/prep`. It adds a "CALL HELD" section to the prep file (what they said, what Sam said, what to correct next time) and updates the Live row with the next step.

## The commands

The sections follow the order of a job search: build your profile, find postings, analyse them, apply, keep track, prepare for the call.

### /setup

#### What it does

One-time onboarding. It creates the workspace folders and a `CLAUDE.md` file with the plugin's working rules, then builds your career encyclopedia through an interview.

#### When to use it

Once, in a new folder, before any other command. Most other commands read the encyclopedia and tell you to run `/setup` first if it is missing.

#### How to call it

```
/setup
```

It also starts when you say "setup", "get started", "initialize" or "onboard".

If `CLAUDE.md` already exists, it warns you that setup has already been run, that a re-run overwrites `CLAUDE.md`, and that it will not touch your encyclopedia or other files. Answer no and it stops.

A re-run keeps that promise: when `encyclopedia/career-encyclopedia.md` already exists and has content, `/setup` skips the interview and does not save the file. It re-creates `CLAUDE.md`, creates whatever folder is missing, checks `.gitignore`, and points you to `/add-to-encyclopedia` for additions.

#### What it asks you

Questions 1 to 3 are skipped when you already have an encyclopedia.

1. "Do you have an existing CV, LinkedIn export, or career summary I can start from?" (paste it now / give a file path / start from scratch).
2. **If you gave it content**, a clarification interview of at least five to eight questions, one at a time. Typical ones: team size at each company, the achievement you are proudest of, why you left, your honest level in each technology (deep hands-on / working knowledge / oversight only / historical, not current), approximate dates, numbers behind an achievement. It always asks about what you want next: the role, what energizes you, what drains you, your minimum compensation, your location preferences.
3. **If you start from scratch**, it interviews you section by section: personal details, education, each role (company, title, dates, location, what you built or led, team size, technologies, why you left), side projects, technology skills, career aspirations.
4. "Would you like to define your scoring dimensions now?" If yes, it tells you to run `/dimensions`.
5. "Would you like me to look for jobs for you every day?" (yes, set it up / later / no, I will bring my own postings). If yes, it tells you to run `/hunt`. It does not start the hunt setup itself.
6. Unless you said no: "Which companies would you like to work for?" (I will name some now / propose a list later, in `/hunt` / skip). The names go into the encyclopedia under Career Aspirations, on the line "Target companies". `/hunt` starts its watchlist from them.

#### What it reads

- `CLAUDE.md`, only to check whether setup has already run.
- `encyclopedia/career-encyclopedia.md`, only to check whether it already exists.
- The CV or text you paste, or the file you point it to.
- `.gitignore`, if the folder is a git repository.

#### What it writes

- The folders `encyclopedia/`, `jd-analysis/`, `tailored-cvs/` and `interviews/`.
- `CLAUDE.md`: the working rules Claude follows in this folder (principles, question style, score tables, the pipeline rules, the list of commands).
- `encyclopedia/career-encyclopedia.md`: your career, in seven sections (Personal Details, Education, Career Timeline, Side Projects & Entrepreneurship, Technology Skills with a "Truth Map" of honest levels, Career Aspirations, Key Stories & Differentiators). Only when the file does not exist yet.
- `.gitignore`, if the folder is a git repository: it appends the personal paths that are missing and tells you which lines it added. The full list: `CLAUDE.md`, `dimensions.md`, `jd-log.md`, `pipeline.md`, `screening-criteria.md`, `encyclopedia/`, `jd-analysis/`, `tailored-cvs/`, `interviews/`, `scraper/hunt-config.json`, `scraper/hunt/`, `scraper/digest/`, `scraper/out/`, `scraper/screening-log.md`. It never removes a line.

It finishes with a summary of what was created, what was left untouched and which commands are available.

#### Example

An invented excerpt of the encyclopedia after setup:

```markdown
# Career Encyclopedia

> Single source of truth for your professional history.
> Last updated: 2027-03-06

## Career Timeline

### Contoso Logistics, Operations Manager (2021 to present, Lyon)
- Built the planning team from 0 to 9 people.
- Cut order-to-ship time from 4 days to 2.
- Team: 34 across two warehouses. Left: still employed.

## Technology Skills (Truth Map)
| Skill | Level | Notes |
|---|---|---|
| Warehouse management systems | Deep | Daily user and process owner |
| SQL | Working | Reports and ad hoc queries |
| Robotics integration | Oversight | Led by my team, not done by me |
```

#### Good to know

- Dates of early roles may be approximate.
- Education is recorded as what you studied and where. Completion status is left out unless you say otherwise.
- The interview is the point. The goal is an encyclopedia that is richer than the CV you pasted, not a reformatted copy.
- `/setup` does not run `/dimensions` or `/hunt` for you. It tells you to run them. `/hunt` needs Python 3.9 or newer.
- Ignoring a file in git does not remove it from a repository it was already committed to. If you pushed the folder anywhere before the lines were added, check what is there.

### /dimensions

#### What it does

Defines the criteria `/jd` uses to score a job against your profile. It starts from five defaults, proposes additions drawn from your own encyclopedia, and lets you set weights, add your own dimensions or remove some.

#### When to use it

After `/setup`, and again whenever the scores stop reflecting what matters to you. If you never run it, `/jd` uses the five defaults and tells you so.

#### How to call it

```
/dimensions
```

It also starts when you say "dimensions", "scoring criteria" or "change how jobs are scored".

#### What it asks you

- If `dimensions.md` exists, it shows your current dimensions and asks: refine these / add a new dimension / start over / they are fine.
- Otherwise it presents the five defaults as the starting set.
- Then up to three proposed additions, one at a time, each drawn from a line of your encyclopedia that it quotes (a recorded salary minimum may suggest "Compensation Fit", a recorded location limit "Location & Attendance Fit"). You answer: add it / add it with changes / no. It proposes nothing when your encyclopedia records nothing beyond what the defaults cover, and it never guesses a preference from your job titles.
- Then: save them / adjust weights / add a dimension of my own / remove one.
- For weights, one dimension at a time: Normal (1), Double (2), Triple (3) or Half (0.5). It asks only if you want to change them. The default is equal weight.
- For a dimension of your own: its name, what it measures, and what scores high and low.

The five defaults:

| Dimension | What it measures |
|---|---|
| Hard Skills Match | How far the posting's technical requirements overlap with skills you have proven |
| Domain Match | Your familiarity with the industry and business model |
| Leadership Match | Whether scope, team size and seniority match your record (too big and too small both score low) |
| Culture & Values Match | What the posting's language says about the culture, against what energizes you |
| Career Trajectory Fit | Whether the role moves you toward your stated goals |

#### What it reads

- `dimensions.md`, if it exists.
- `encyclopedia/career-encyclopedia.md`, especially the Career Aspirations section. If the encyclopedia is empty it tells you to run `/setup` first.

#### What it writes

- `dimensions.md` in the workspace root, with three parts: a Weights table, the scoring anchors, and one section per dimension.

#### Example

```markdown
# Scoring Dimensions

> Used by /jd to evaluate job descriptions against your profile.
> Customize with /dimensions at any time.
> Last updated: 2027-03-06

## Weights

| # | Dimension | Weight |
|---|---|---|
| 1 | Hard Skills Match | 1 |
| 2 | Domain Match | 1 |
| 3 | Leadership Match | 2 |
| 4 | Culture & Values Match | 1 |
| 5 | Career Trajectory Fit | 1 |

Overall score = sum of (score × weight) / sum of weights, rounded to one decimal. Equal weights give the plain average.

## Scoring anchors

Default to 5 (neutral) when information is ambiguous or missing. [...]

## Dimensions

### 1. Hard Skills Match
- **Description:** Tools, platforms and technical competencies the posting requires.
- **Scores high when:** Significant overlap with hands-on skills.
- **Scores low when:** The posting needs deep expertise in something I have not used.
```

#### Good to know

- **Scores follow fixed anchors, saved in the file.** The default is 5 when information is missing or ambiguous. A posting that does not state a salary is a 5 on compensation, not a 9. 9 to 10: exceptional match. 7 to 8: strong, minor gaps. 5 to 6: neutral or partial. 3 to 4: weak. 1 to 2: hard blocker.
- **The overall score** that `/jd` shows under its table, and writes into the `Score` cell of the pipeline, is the weighted mean of the dimension scores, with one decimal. With the weights above and scores of 7, 8, 8, 7 and 9, it is (7 + 8 + 2 × 8 + 7 + 9) / 6 = 7.8. With equal weights it is the plain average.
- **Any number of dimensions works.** Nothing assumes there are exactly five.
- **An older file** with a `Weight: High / Medium / Low` line per dimension still works: `/jd` reads those as 3, 2 and 1, and `/dimensions` moves them into the table the next time you refine.

### /add-to-encyclopedia

#### What it does

Adds new career content to your encyclopedia. It parses what you give it, asks about anything unclear, and merges the result into the right place.

#### When to use it

When you have a newer CV, a LinkedIn export, notes from an interview, or you remember a project the encyclopedia does not mention. `/rehearse` also points you here when a mock interview brings up a fact the encyclopedia lacks.

#### How to call it

```
/add-to-encyclopedia <pasted text>
/add-to-encyclopedia
```

- With text after the command: it uses that text.
- You can also give a file path, or paste the text in your next message.
- With nothing: it asks what you would like to add (paste text / a file to read / add something specific through an interview).

It also starts when you say "add to my profile", "update my encyclopedia" or "import my CV".

#### What it asks you

One question at a time, only where the new content needs it:

- Unclear dates: "When approximately did you start and leave?"
- Skill level: deep, hands-on / working knowledge / oversight or strategic only / historical, not current.
- Contradictions: "Your encyclopedia says X but this content says Y. Which is correct?"
- Missing context: team size, the business outcome.

It closes with: "Does this look correct? Anything to adjust?"

#### What it reads

- `encyclopedia/career-encyclopedia.md`. If it is missing, it tells you to run `/setup` and stops.
- The text or file you provide.

#### What it writes

- `encyclopedia/career-encyclopedia.md`: new facts in their chronological place, the existing structure and headings kept, nothing duplicated, the "Last updated" date changed.

#### Example

```text
Added to your encyclopedia:
- New role: Wingtip Foods, Shift Supervisor (2014 to 2016, approximate)
- Skills updated: SQL moved from "historical" to "working"
- Achievement added under Contoso Logistics: peak-season plan for 3 warehouses
- Marked [UNVERIFIED]: "about 40 seasonal staff" (you were not sure of the number)

Does this look correct? Anything to adjust?
```

#### Good to know

- Anything unconfirmed is tagged `[UNVERIFIED]`. Confirm it and remove the tag when you can.
- It does not store passing details such as task lists or the current conversation.
- You do not have to run this command for facts that come up during `/jd`, `/cv` or `/prep`. Those commands add what they learn themselves.

### /hunt

#### What it does

Sets up and runs the automated job hunt. A script on your own machine runs once a day: it finds new postings on the career sites of companies you choose (and on LinkedIn, only if you switch that on), drops what you have already seen and what fails your rules, lets Claude screen the rest against your profile, and adds the ones worth a decision to the Inbox of `pipeline.md`.

#### When to use it

Once to set it up. After that, whenever you want to run it by hand, correct it, check that it ran, or check that the postings in your queue are still open.

#### How to call it

Type `/hunt` and say what you want. It picks one of five actions from your words:

| You say | Action |
|---|---|
| "set up the hunt", or it is your first use, or there is no `scraper/hunt-config.json` | **Setup** |
| "run the hunt now" | **Run now** |
| "that should have been a skip", "why did it miss Northwind", "stop showing me sales roles" | **Tune** |
| "hunt status", "did it run?" | **Status** |
| "are these still open?" | **Check open** |

It also starts when you say "find jobs for me", "set up the job search" or "automate job discovery".

**Setup.** An interview (see "What it asks you"), then it writes your files, proves the script works with a dry run, offers one supervised first run over the last week, and prints the scheduler entry for your system. It shows you the scheduler command and lets you run it. It only creates the scheduled task itself if you ask it to. If you already have a configuration, setup becomes a re-configuration: every question shows your current value as the default.

**Run now.** It first checks that no run is active (a lock file touched in the last 90 minutes means one is). If one is running, it shows you the end of the run log and does not start a second. Otherwise it starts a run in the background and, when the run ends, continues with the morning briefing (`/brief`). The run screens if you chose screening on in the setup. You can ask for a wider window after a gap, for screening in this one run or for none, or for a screening-only run: that one screens the saved postings of the last 7 days that have no verdict yet, for example after the model step failed or the cap was reached.

**Tune.** Tell it what went wrong and it finds the posting and works out where the mistake happened:

- *Never found*: a search title, a location or a company is missing. It edits `scraper/hunt-config.json`. For a company it first tests the board with `--probe-boards`.
- *Dropped by a filter*: it loosens or tightens the rule in `scraper/hunt-config.json`, tests the change with a dry run, and tells you how many of your saved postings the change affects before keeping it. The dry run measures both directions, over one day or over the last days you ask for (up to 30): postings that passed and would now be dropped, and postings a rule filter dropped that would now pass. For a title rule it also runs the title rules over every title the script remembers, and counts how many would flip each way. What it cannot measure is listed under `--dry-run` in [The hunt script reference](#the-hunt-script-reference).
- *Recorded as a duplicate*: the posting was already on record under another id. A new id counts as a duplicate in two cases: its company and title match a posting that was kept (screened, analysed or queued), or its company, title and location match a posting a filter dropped or another new posting of the same run. The same title in another city is therefore read again when the earlier one was filtered, because a location or language rule may drop one country and keep another. If a duplicate was a real second seat, the digest gives you the link, and you run `/jd` on it yourself.
- *Wrong verdict from the model*: a rule of judgement is missing or unclear. It adds one dated, concrete rule to `screening-criteria.md`.

It tells you in one line exactly what it changed, and keeps a backup of the configuration before any edit.

**Status.** A few lines: when the last run started and ended; the counts of the last digest (cards, new, filtered, screened, strong, worth a look, model cost); how many rate-limit back-offs (HTTP 429) the last run logged, where a rising number means the search delay should be raised; how many postings are waiting for the next run; how many saved postings of the last 7 days have no verdict yet; when the queue was last checked for closed postings; the size of your Inbox and Queue; whether the scheduled task exists (it looks in Windows Task Scheduler, in cron and in launchd).

**Check open.** It runs the script's open-posting check over every posting linked from `pipeline.md`, reports the closed ones and offers to move them to the Closed table. You can ask it to mark closed rows in the file. Three things to know:

- LinkedIn links are only requested when the LinkedIn source is on. With the source off they are reported as "not checked (LinkedIn source is off)", and you open them yourself. `/hunt` adds `--include-linkedin` only after repeating the LinkedIn warning and on your explicit yes.
- A LinkedIn page without an apply button is reported as closed. The public page, read logged out, never prints "Not currently accepting applications": a paused posting only loses its button. So "closed" on a LinkedIn link can also mean "paused".
- The time of each check is recorded in `scraper/hunt/state.json`. `/brief` checks again when the last check is more than 3 days old.
- Marking closed rows rewrites the queue file, and the hunt appends to the same file. So a check with marking takes the hunt's lock and refuses to start while a hunt is running: wait for the hunt, or check without marking. A check without marking only reads and can run at any time. If a hunt is running, it just does not record the time of the check.

#### What it asks you

Setup asks these, one at a time, each with options drawn from your encyclopedia:

1. **Target titles and level.** It proposes 6 to 12 search titles in one to three categories and asks whether they are right.
2. **Titles to refuse.** Look-alikes such as junior and intern titles, or the same level in another function.
3. **Locations.** Where to search, and whether any place has different terms.
4. **Languages.** Should postings written in a language you do not work in be dropped? Should postings that require a language you do not speak be dropped? Is any location exempt?
5. **Salary floors.** A posting that states a salary under your floor is dropped. An unstated salary is neutral. Does any country have a different floor?
6. **Location rules**, only if relevant. For example a country that only works for you above a certain salary and with visa sponsorship. Such a rule is written so that it only concerns postings open in that country alone: a posting you could also do from elsewhere is kept.
7. **Hard disqualifiers.** Anything that should drop a posting before the model reads it.
8. **Company size and other rules of judgement.** Too small, too early, industries to avoid, the kind of role that is a trap for you.
9. **Sources.** The companies you would like to work for: you name them, or it proposes a list from your profile, or both. It then tests which of them have a career site the script can read, checks that each board really is that company, and shows you one table to approve, with the companies it could not add and why. Then LinkedIn, on or off, after the warning quoted under "Good to know".
10. **Screening and cost.** Screening on or off? Your answer is written to the configuration as `screen_enabled`, so the scheduled run needs no flag. Which model (a small, cheap model / my default model / let me name one)? How many postings may one run screen at most (20 / 40 / 80 / no cap)? It states the worst-case cost of the cap you choose. Postings over the cap are not lost: a screening-only run picks them up.
11. **Schedule.** Daily, at what time.

#### What it reads

- `encyclopedia/career-encyclopedia.md`. If it is missing, it tells you to run `/setup` and stops.
- `dimensions.md` and `screening-criteria.md`, if they exist.
- `scraper/hunt-config.example.json` (the list of settings) and your `scraper/hunt-config.json`, if you have one.
- For Tune and Status: the saved postings in `scraper/hunt/<day>/`, `scraper/hunt/seen.json`, `scraper/hunt/run.log`, the daily digest in `scraper/digest/` and `pipeline.md`.
- The careers pages of the companies you name, to find and verify each board name.

#### What it writes

- `scraper/hunt-config.json`: your searches, filters, floors, sources, whether to screen, the model and the cap. Only `/hunt` and you write this file. The script reads it and never changes it.
- `scraper/hunt/profile.md`: a one-page digest of your encyclopedia for the screening step. No private notes, no interview history.
- `screening-criteria.md`: your rules of judgement. Created if missing. If it exists, new rules are added under a dated heading and the rest is left alone.
- `pipeline.md`: created with its three tables if missing.
- `.gitignore`, if your workspace is a git repository: it makes sure `scraper/hunt-config.json`, `scraper/hunt/`, `scraper/digest/`, `scraper/screening-log.md`, `scraper/out/`, `screening-criteria.md`, `pipeline.md` and `interviews/` are ignored, and tells you if it added any. The rest of the personal paths (`encyclopedia/`, `jd-analysis/`, `tailored-cvs/`, `jd-log.md`, `dimensions.md`, `CLAUDE.md`) are added by `/setup`. If they are still missing, `/hunt` names them and offers to add them.
- `scraper/hunt/hunt-config.backup-<date>.json`: a backup before each Tune edit.
- If the script is not in your workspace yet, it copies `job_hunter.py`, `linkedin_jd_scraper.py`, the `sources/` folder and `hunt-config.example.json` from the plugin into `scraper/`. That works when the plugin was installed from its GitHub repository. A copy added from Anthropic's plugin directory holds the skills only: `/hunt` then says so and points to [the hunt add-on](scraper/README.md), which explains how to copy the scripts in by hand.

What the script itself writes on each run is listed in [The hunt script reference](#the-hunt-script-reference).

#### Example

A Tune exchange (invented):

```text
You:   /hunt the Fabrikam Health "Sales Director, Field Operations" should have been a skip

Coach: I found it: scraper/hunt/2027-03-08/gh-fabrikamhealth-88120.md.
       The title filters let it through: "director" matched your level rule
       and "operations" matched your field rule. The model then called it
       "worth a look".
       Proposed fix: add a title_skip pattern for sales titles.
       Dry run: of 41 saved postings from that day, this change drops 2
       (this one and "Sales Operations Director").
       Keep it?

You:   yes

Coach: Changed: one pattern added to title_skip in scraper/hunt-config.json.
       Backup: scraper/hunt/hunt-config.backup-2027-03-09.json.
```

#### Good to know

- **It never applies and never contacts anyone.** The hunt ends at a table.
- **The script runs on your own machine.** It needs your workspace files and your own internet connection. The machine must be on at the scheduled time.
- **The script holds nothing personal.** Your searches, floors and rules live in three files it only reads and never writes: `scraper/hunt-config.json`, `screening-criteria.md` and `scraper/hunt/profile.md`. What it has to remember between runs goes to `scraper/hunt/state.json`.
- **Requirements.** Python 3.9 or newer, and `pip install requests beautifulsoup4`. Screening also needs the Claude command-line tool on the same machine.
- **Cost.** The rule filters are free. Screening runs on your own Claude account each time the hunt runs. As a guide from the skill: a run that screens 20 to 60 postings has cost roughly 1.50 to 3 US dollars with a large model, and a fraction of that with a small one. With screening off you get a free digest of everything that passed the rule filters, to read by hand.
- **LinkedIn is opt-in.** Before asking, `/hunt` says this, in these words: "LinkedIn search finds far more postings, but automated access is against LinkedIn's User Agreement even though the pages are public and no login is used. If you turn it on, it is for personal, low-volume use and at your own risk. The script keeps long delays and never runs twice at once." It is never switched on without your explicit answer.
- **Six career-site systems are supported**: Greenhouse, Lever (including boards hosted in the EU, at `jobs.eu.lever.co`), Ashby, Workable, Personio and Teamtailor. `/hunt` tests your companies with the script's `--probe-boards` flag and tells you which could not be added. A Personio or Teamtailor career site that asks in its `robots.txt` not to be used as input for AI models is not read.
- **What a watchlist adds.** Most senior roles on these boards also reach LinkedIn. The watchlist shows them days earlier, and it shows the ones that never get there. The first run after you add companies reads every open job of each of them once, so that run screens more postings, and costs more, than a normal day.
- **A missed day.** Career sites lose nothing: they always list every open job of a company. LinkedIn is searched by date. Its look-back window (48 hours by default) covers one missed day. After a longer gap, ask for one run with a wider window.
- **Its limits.** The hunt finds what its searches and watchlist cover, nothing else. A weekly look at your favourite sources by hand is still worth it. Screening is a pre-filter: `/jd` verdicts have overturned screening verdicts in both directions. With LinkedIn on, rate limits are normal: a slow run is not a stuck run.
- **The first run.** With LinkedIn on, the supervised first run can take an hour or more because of the delays. Career sites take about a minute.

### /brief

#### What it does

The morning briefing. It reads what last night's hunt found, checks every candidate against your records for repeats, moves the Inbox rows worth a decision into your Queue, and shows the result as one table with a recommendation per row.

#### When to use it

Each morning after the hunt has run. It is the step between "the script found something" and "I decide".

#### How to call it

```
/brief
```

It also starts when you say "morning briefing", "what did the hunt find", "what's new today" or "show me today's jobs". Ask for "the whole queue" to see every row, not only today's.

#### What it asks you

Nothing up front. It presents, then offers:

- to move closed postings to the Closed table;
- to run a screening-only pass, when the digest says a run left postings unscreened (this uses your model, so it asks first);
- to put a dropped row back, if you disagree with the drop;
- `/hunt` tuning, when the batch shows a pattern (the same wrong kind of role every day, or a good role the filters nearly dropped).

#### What it reads

- Today's digest, `scraper/digest/<today>.md`. If the newest digest is older than today, it says so and briefs from that one, clearly dated.
- If there is no digest: the end of `scraper/hunt/run.log`, to tell you whether the run is still going, finished with nothing new, failed, or never started.
- For the repeat check: `jd-log.md`, all three tables of `pipeline.md`, the file names and headers in `jd-analysis/`, and `scraper/screening-log.md`.
- The saved posting, `scraper/hunt/<day>/<id>.md`, whenever the one-line verdict is not enough. It never briefs from a title alone.
- `scraper/hunt/state.json`, for the time of the last open-posting check.

#### What it writes

- `pipeline.md`: rows worth a decision move from the Inbox table to the Queue table, with `Repeat/new` and `Recommendation` filled in. Rows it recommends skipping are removed from the Inbox and named in the briefing. The Inbox is left empty, with its heading and header row intact.
- It runs the script's open-posting check when the last check is more than 3 days old, or was never made. The script records the time of each check in `scraper/hunt/state.json`. With the LinkedIn source off, LinkedIn links are reported as "not checked": `/brief` tells you how many, and you open those yourself. It checks without marking, so it can run while a hunt is running. In that case the time of the check is not recorded, and the next briefing checks again.

#### Example

```text
Ready to send for 4 days: Sam-Example-cv-adventure-works-operations-lead.pdf.
Postings close within days. Send it or pass.

Hunt of 2027-03-08, run 06:40: 212 cards, 31 new, 22 filtered, 9 screened,
2 strong, 3 worth a look, 4 skipped. Model cost $0.41.
```

| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |
|---|---|---|---|---|---|---|---|
| **Northwind Robotics** | Head of Operations · Lyon, hybrid | | Builds the function from 12 people. States EUR 95k to 110k. | New | /jd | [gh-northwindrobotics-4411007](https://boards.greenhouse.io/northwindrobotics/jobs/4411007) | |
| **Fabrikam Health** | Director, Service Operations · Remote, EU | | Scope fits. Requirements lean on a clinical background. Salary not stated. | New seat, company seen: "Operations Manager" screened 2027-02-20, skip | /jd · ask comp first | [gh-fabrikamhealth-88107](https://boards.greenhouse.io/fabrikamhealth/jobs/88107) | |

```text
Today, in this order:
1. Send or pass: Sam-Example-cv-adventure-works-operations-lead.pdf (4 days).
2. Run /jd on: Northwind Robotics first, then Fabrikam Health.

Dropped at triage: Contoso Logistics, Site Lead (repeat of a role you passed);
Proseware, Operations Director (requires fluent Dutch, your rule);
Woodgrove Bank, Branch Operations Lead (a step down, your rule).

Also due: Litware, follow-up was due 2027-03-05 (Live table).
```

#### Good to know

- **It never applies and never contacts anyone.** The briefing ends with recommendations.
- Each new row is classed as **New**, **New seat, company seen** (another role at the same company is on record), or **Repeat** (the same seat under a new id, or one you already applied to, passed or saw close). A repeat of a passed role is dropped. A repeat of an applied role is flagged "do not apply twice".
- Nothing disappears silently: every dropped row is named with a short reason.
- A finished CV that has waited more than two days unsent is the most urgent item. It comes first twice: at the top of the briefing and at the top of the closing list.
- **The `Recommendation` column uses one vocabulary everywhere**: `/jd`, `triage: /jd or pass`, `/cv`, `Apply`, `Apply and ask <what>`, `Hold: <for what>`, `Pass: <why>`, optionally followed by a short note. Rows from the hunt carry a coloured marker in front (🟢 for strong, 🟡 for worth a look). A row written by an earlier version may say "run /jd": that means `/jd`.
- A run without screening shows "N candidates (not screened)" in its digest heading. `/brief` says so and does not pretend there was a verdict.
- The digest may list a `duplicate` group among the filtered postings: new ids for a posting already on record (see the script reference for the exact rule). They need no action unless you know of a real second seat.
- If nothing in the batch is good, it says so. It does not invent a ranking.
- If the run is still going, it tells you when it will look again and stops. It does not start a second run.
- **Repeating it every morning.** The hunt runs from your operating system's scheduler, but the briefing needs a Claude session. In a session you keep open, you can ask for the briefing to repeat every morning. Otherwise type `/brief` when you sit down.

### /install-add-ons

#### What it does

Puts the optional hunt scripts into your career workspace. The skills of the plugin are instructions and need nothing installed; the automated hunt and reading a posting from a link run four script items on your own machine: `job_hunter.py`, `linkedin_jd_scraper.py`, the `sources/` folder and `hunt-config.example.json`.

#### When to use it

Only when your copy of the plugin came without the scripts. That is the case when you installed it from Anthropic's plugin directory, which accepts instructions and images only. A copy installed from the GitHub repository carries the scripts, and `/hunt` puts them in place by itself.

#### How to call it

`/install-add-ons`, in your career workspace. If the scripts are not on your machine yet, it tells you to download the repository from GitHub (Code, then Download ZIP) and asks where you unpacked it.

#### What it does, step by step

1. Checks whether the scripts are already in the workspace.
2. Looks for them in the installed plugin, then in a folder you name.
3. Copies the four items into `scraper/` in your workspace. It copies nothing else and never touches your settings or results.
4. Checks Python (3.9 or newer) and the two packages the scripts need, and tells you what is missing.
5. Proves the copy with the script's dry run.

#### What it never does

It never downloads the scripts or anything else, never installs a package or a program without your clear yes, and never runs a hunt.

### /screen

#### What it does

A quick first read of LinkedIn job links you found yourself. It downloads each posting, checks for repeats, ranks the batch as strong, worth a look or skip with one line each, logs the verdicts and adds the survivors to your Inbox.

#### When to use it

When you have a handful of links, or twenty, and want to know which deserve a full `/jd`. It is a pre-filter, not an analysis.

#### How to call it

```
/screen https://www.linkedin.com/jobs/view/4000000001/ https://www.linkedin.com/jobs/view/4000000002/
```

Or paste the links and say "screen these" or "add to screened jobs". One link or many. Duplicates are removed.

#### What it asks you

Usually nothing. Before the first request it tells you, in two or three lines, that it is about to read the links you pasted (see "Good to know"). It does not wait for an answer, but if you say you would rather paste the text, it fetches nothing.

If you have no `screening-criteria.md`, it derives the criteria from your encyclopedia and dimensions and offers to save them to that file, so later screens are faster and you can edit the rules yourself.

#### What it reads

- `screening-criteria.md`, your personal pre-filter: target roles and seniority, geography and language limits, compensation floor, hard disqualifiers, lessons from earlier batches. Where it disagrees with the encyclopedia, the encyclopedia wins.
- If that file does not exist: `encyclopedia/career-encyclopedia.md` and `dimensions.md`. If the encyclopedia is missing too, it tells you to run `/setup` and stops.
- For the repeat check, the same four places `/jd` and `/brief` use: `scraper/screening-log.md`, `jd-log.md`, all three tables of `pipeline.md`, and the file names and headers in `jd-analysis/`. This spots postings already screened, analysed, applied to, passed or closed, including the same role reposted under a new id.
- The scraped postings in `scraper/out/`.

#### What it writes

- `scraper/out/jobs.csv` (one row per posting) and `scraper/out/jobs/<job_id>.md` (the full text of each posting). These come from the bundled scraper, `scraper/linkedin_jd_scraper.py`.
- `scraper/screening-log.md`: the batch is appended (date, source, the ranked table or the verdicts with reasons). The file is created with a short header if missing.
- `pipeline.md`, if it exists: one row per strong and worth-a-look posting in the `### Inbox from the hunt` table, with `/jd` or `triage: /jd or pass` in the `Recommendation` cell (the same words the hunt script writes). Skips never enter it. Ids already anywhere in the file are not added twice.
- `screening-criteria.md`: created if you accept the offer, and extended when a batch teaches a reusable lesson (a new disqualifier pattern, for example).
- `.gitignore`: if your workspace is a git repository, it makes sure `screening-criteria.md`, `scraper/out/` and `scraper/screening-log.md` are ignored, and tells you if it added a line. `/setup` already adds them in a new workspace.
- For several links, a temporary list of the links, in a temp folder outside your workspace.

#### Example

| # | Company | Title | Location | Verdict | Reason |
|---|---|---|---|---|---|
| 1 | Tailspin Energy | Head of Field Operations | Lyon | worth a look | Level and scope fit. The energy sector is new to you. |
| 2 | Wingtip Foods | Operations Manager | Nantes | skip | A step down: 6 reports, no planning scope. |
| 3 | Proseware | Director of Operations | Utrecht | skip | "Fluent Dutch" sits under Essential. Your recorded disqualifier. |

```text
Nothing in this batch is a strong match.

Did not come through: none.
Repeats: none.

Queued in the Inbox: Tailspin Energy.
Next: /jd Tailspin for the full analysis. This was a pre-filter. A full
analysis can overturn it in either direction.
```

#### Good to know

- **LinkedIn links only.** The skill and its scraper are written for LinkedIn job-posting URLs. For a posting elsewhere, use `/jd` and paste the text.
- **It reads LinkedIn's public job pages with a script, and tells you first.** Before the first request, `/screen` says: you pasted these links, so it will read them; the pages are public and are read logged out, with no login and no cookies; automated access is still against LinkedIn's User Agreement, even for public pages; and you can paste the text of a posting instead, in which case nothing is fetched. This is a notice, not a question: pasting a link is the request. The hunt is different. It searches LinkedIn on its own, so it needs your explicit opt-in. Keep batches small and personal.
- **No login, ever.** The scraper has no cookie or login option. A posting that is visible only when logged in cannot be read: paste its text.
- **Requirements.** Python with `pip install requests beautifulsoup4`.
- **Slow is normal.** LinkedIn limits how fast it can be read. The scraper waits between requests and backs off and retries when it gets an HTTP 429. For more than about 30 links, the delay is raised to 8 to 10 seconds, not split into rapid batches.
- **Failures are reported, never guessed.** Typical reasons: "no description found" (closed, or visible only when logged in: paste the text by hand); "HTTP 429" after retries (wait, then re-run only the failed links with a longer delay); "could not parse job id from URL" (not a job-posting link). If every row comes back with an empty title and company, LinkedIn has changed its page layout and the scraper needs an update.
- **Stated requirements are usually wish-lists.** A gap is noted but not treated as fatal, unless it is a whole "essential" section or one of your recorded disqualifiers.
- **Automate it.** To have postings found and screened every day, see `/hunt`.

### /jd

#### What it does

The full analysis of one job posting against your career. It matches every stated qualification against your encyclopedia, scores the role on your dimensions, gives an honest recommendation (including "pass"), and interviews you about the gaps.

#### When to use it

When a posting deserves a real decision. The posting can be text you paste, a link, or one that the hunt or `/screen` already saved. To analyse several at once, use batch mode (below).

#### How to call it

```
/jd                                   then paste the job description
/jd <pasted job description>
/jd https://www.linkedin.com/jobs/view/4000000001/
/jd https://careers.example.com/jobs/123
/jd Northwind
/jd gh-northwindrobotics-4411007
/jd Northwind, Fabrikam, Contoso
```

- **Pasted text.** Used as it is.
- **A LinkedIn job link** (it contains `linkedin.com/jobs/view/` or `currentJobId=`). It first tells you that it is about to read the public page, logged out (see "Good to know"). Then the bundled scraper downloads the posting to `scraper/out/jobs/<job_id>.md`.
- **Another link.** It tries to fetch the page. If the description cannot be extracted cleanly, it asks you to paste it.
- **A company name from your queue, or a job id.** If the hunt or `/screen` already saved the posting, it reads the saved copy (`scraper/hunt/<day>/<job_id>.md` or `scraper/out/jobs/<job_id>.md`) and does not download it again.
- **Several postings.** Batch mode. "Run /jd on today's strong ones" works too.

It also starts when you say "analyze this JD", "evaluate this job" or "is this role a good fit".

What happens, in order:

1. **Repeat check.** Before analysing, and again before saving, it searches the company name and job id in `jd-log.md`, `pipeline.md`, `jd-analysis/` and `scraper/screening-log.md`. See "Good to know".
2. **Parse.** Title, company, location, attendance, reporting line, responsibilities, must-haves, nice-to-haves, red flags, what the language says about the culture, stated compensation.
3. **Company research.** A brief web search: what the company does, its size and stage, funding, recent news, reputation. Two or three sentences at the top of the analysis. Skipped when a recruiter keeps the company anonymous.
4. **Persona.** What kind of person the posting is looking for. `/cv` uses this later.
5. **Qualification table.** Every stated qualification, in the posting's own words, marked required or preferred, with the evidence from your encyclopedia and a verdict: **Strong**, **Adjacent**, **Miss** or **Unknown**.
6. **Questions on every Adjacent and Unknown item**, one at a time.
7. **Scores**, one per dimension, always as a table, with the overall score on its own line under it.
8. **Recommendation**: Strong match / Worth applying / Stretch / Poor fit (pass).
9. **Gap interview**, unless it is a clear pass.
10. **Save**: the analysis file, the log, the pipeline, and anything new about you in the encyclopedia.

**Batch mode.** Name more than one posting and the analyses run in parallel. Your questions are collected and asked afterwards, so a batch does not become thirty interruptions.

1. The repeat check runs first for the whole list. Postings already analysed are taken out, and you are told which, with the earlier verdict. They are not re-run unless you confirm.
2. Each posting is analysed by its own helper agent (or in groups of two or three). A helper never asks you anything. It settles each Adjacent and Unknown item from what the encyclopedia already records.
3. Where the encyclopedia is silent and the answer could change the verdict, the helper writes the item under `## Open questions (gap interview deferred)` in the analysis file: at most three per posting, each with ready-made answers. The score is marked provisional when an open question could move it by half a point or more.
4. When all are back, the log and the pipeline are written once, and you get one table ordered by score, in the pipeline's column order, followed by one line per posting whose verdict hangs on an open question.
5. Then the open questions, one at a time, starting with the ones that decide whether a role is pursued at all. Roles you have already passed on are not asked about.

If helper agents are not available, the postings are analysed one after another under the same rules.

#### What it asks you

- **One question per Adjacent or Unknown qualification**, with answers such as "Yes, strongly, with evidence" / "Partly: my team did this under my leadership, not me personally" / "No".
- **The gap interview**: three to six questions to bring out experience you did not list, test your real interest, find deal-breakers (location, salary, culture, scope) and choose which part of your career to put forward.

After the interview the recommendation is updated if your answers changed the picture.

#### What it reads

- `encyclopedia/career-encyclopedia.md`. If it is missing or empty, it tells you to run `/setup` and stops.
- `dimensions.md`: the dimensions, their weights and the scoring anchors. If it is missing, it uses the five defaults with equal weights and says so.
- The saved posting, when there is one.
- `jd-log.md`, `pipeline.md`, `jd-analysis/` and `scraper/screening-log.md`, for the repeat check.
- The web, for the company research.

#### What it writes

- `jd-analysis/{company}-{role-short}.md`: header (company, location, date, recommendation), the qualification table, scores with notes and the overall score, strengths and concerns, your gap-interview answers and a suggested CV frame.
- `jd-log.md`: one row per analysis (date, company, role, recommendation, applied or not, a note). The file is created with its header if missing.
- `pipeline.md`, if it exists: the role's Queue row gets its `Score` (the overall score), `Why`, `Repeat/new` and `Recommendation` (`/cv`, `Apply and ask <what>`, `Hold: <for what>` or `Pass: <why>`). A row is added if the posting did not come from the hunt. A pass you confirm goes to the Closed table.
- `encyclopedia/career-encyclopedia.md`: anything new it learned about you, with `[UNVERIFIED]` on what is not confirmed.
- `scraper/out/`, when it downloads a LinkedIn posting.

#### Example

Part of a qualification table:

| # | Qualification (JD wording) | Required / Preferred | Evidence from the encyclopedia | Verdict |
|---|---|---|---|---|
| 1 | "8+ years leading multi-site operations" | Required | Contoso Logistics: two warehouses, 34 people, since 2021. Earlier single-site roles. | Strong |
| 2 | "Experience integrating warehouse robotics" | Required | Robotics integration listed as oversight: led by the team, not done personally. | Adjacent |
| 3 | "Lean Six Sigma Black Belt" | Preferred | Nothing on record. | Unknown |

The score table and the recommendation that follow:

| Dimension | Score | Notes |
|---|---|---|
| Hard Skills Match | 7/10 | Multi-site planning is proven. Robotics is led, not hands-on. |
| Domain Match | 8/10 | Warehouse automation supplier: adjacent to six years in logistics. |
| Leadership Match | 8/10 | 12 people growing to 40. Matches the build at Contoso. |
| Culture & Values Match | 7/10 | "Build", "first hire", "own the function". |
| Career Trajectory Fit | 9/10 | The stated next step: head of a function. |

```text
Overall: 7.8/10 (equal weights)

Recommendation: Worth applying.
Key concerns: robotics must be framed as led, never as hands-on. No Black Belt.
The posting is 6 days old. Postings close fast.

Run /cv when you're ready to tailor a CV for this role.
```

#### Good to know

- **The repeat check decides what happens next.**
  - Same seat already analysed: no second analysis. It opens the existing file, tells you the earlier verdict and date, and adds a dated section only if something changed.
  - Same seat already applied to, passed or closed: it says so first, so you do not apply twice by accident.
  - Same company, different seat: it goes ahead and names the earlier seat and its outcome.
  - Nothing on record: it goes ahead.
- **Qualifications before shape.** It does not judge fit from the title or the industry before the table is done. A required Miss caps the Hard Skills score. A list that is mostly Strong cannot end as a poor fit on hard skills.
- **Led is not did.** If you answer "my people did this under my leadership", it is recorded as led, not performed. You can claim it as leadership, never as a hands-on skill.
- **Absolute disqualifiers.** If you have defined one (a language you do not speak, for example) and the posting requires it, the table is built, the questions are skipped and the answer is a pass.
- **It never guesses a posting.** If a link cannot be read (login required, closed, rate-limited), it says so and asks you to paste the text. It never analyses from the link's wording or from memory.
- **The overall score** is the weighted mean of the dimension scores: the sum of score times weight, divided by the sum of the weights, rounded to one decimal. The weights come from `dimensions.md`. Without weights, or without the file, it is the plain average. It works for any number of dimensions. It ranks roles in the pipeline. It never overrides the recommendation: a hard blocker is a pass whatever the mean says.
- **LinkedIn links** are downloaded by the same scraper as `/screen`, with the same requirements (`pip install requests beautifulsoup4`) and the same notice before the request: you pasted the link, so it is read; the page is public and is read logged out, with no login and no cookies; automated access is still against LinkedIn's User Agreement; pasting the text is always an alternative, and then nothing is fetched.
- **It does not write the CV.** That is `/cv`. After a pass it just saves and moves on.
- **Batch mode is not a lower standard.** Every analysis still has its full qualification table, and no CV is written for a role whose deciding question is still open.

### /cv

#### What it does

Writes a tailored CV for a role you have already analysed with `/jd`. It picks the framing that fits what the posting is really asking for, and produces three files: markdown, print-ready HTML and PDF.

#### When to use it

After `/jd`, when the recommendation says the role is worth an application.

#### How to call it

```
/cv
/cv Northwind
/cv head of operations
```

It also starts when you say "write a CV", "tailor my CV" or "create a resume for this role".

The company or role name is optional. It selects the analysis: it is matched against the file names and headers in `jd-analysis/`, ignoring case, and part of a name is enough. One match is used directly. With several matches it asks which, showing only the matches. With no match it says so and lists what exists.

Without a name:

- One analysis in `jd-analysis/`: it uses that one.
- Several: it asks which.
- None: it tells you to run `/jd` first.

#### What it asks you

- Which analysis, if there are several and you gave no name, or the name matches more than one.
- If the analysis was a pass: "This JD was analyzed as a Pass. Are you sure you want to tailor a CV for it?"
- Any open questions left by `/jd` batch mode, one at a time, before a word is written.
- After showing the CV: whether you want changes. It revises until you are satisfied.
- Only if you have no `pipeline.md`: whether to mark the role as "Applied" in the JD log.

#### What it reads

- `encyclopedia/career-encyclopedia.md`. If it is missing, it tells you to run `/setup`.
- The chosen analysis in `jd-analysis/`.
- `pipeline.md`, to update the role's row.

#### What it writes

- `tailored-cvs/{Name}-cv-{company}-{role-short}.md`
- `tailored-cvs/{Name}-cv-{company}-{role-short}-styled.html`
- `tailored-cvs/{Name}-cv-{company}-{role-short}.pdf`
- `pipeline.md`, if it exists: the PDF's file name goes into the `Tailored CV` cell of the role's Queue row, and `Recommendation` becomes "Apply" (plus anything to state or ask on the form).
- The analysis file and the encyclopedia, with your answers to any open questions.
- `jd-log.md`, only when there is no `pipeline.md` and you say yes to marking the role as applied.

#### Example

```text
Saved:
  tailored-cvs/Sam-Example-cv-northwind-robotics-head-of-operations.md
  tailored-cvs/Sam-Example-cv-northwind-robotics-head-of-operations-styled.html
  tailored-cvs/Sam-Example-cv-northwind-robotics-head-of-operations.pdf

Frame: Builder, blended with Enterprise leader. The posting says "build the
function" four times and names the team growing from 12 to 40.

Emphasised: the planning team built from 0 to 9; order-to-ship from 4 days to 2.
Compressed: the two supervisor roles before 2016, to one line each.
Left out: the SQL reporting work. The posting does not ask for it.
Your call: robotics appears as "led the integration programme", not as a
hands-on skill, as recorded in your encyclopedia.

Want any changes?

(after you say it is fine)

Pipeline updated: the Northwind Robotics row now shows the PDF and "Apply".
Send it soon. The posting is 7 days old: open the link first and check it is
still accepting applications.
```

#### Good to know

- **Frames.** Builder / Technical Leader, Enterprise / Strategic Leader, Product / Digital Leader, Transformation Leader, Startup / CTO, Consulting / Practice Leader. Blends are common.
- **What the CV contains.** A header with a truthful title line and three to five keywords, a summary of three to five sentences in your voice, experience with the lead bullets mirroring the posting, a competencies table (only what your encyclopedia supports, most relevant first), education and languages.
- **It never fabricates.** Oversight is framed as oversight. Early or irrelevant roles may be compressed or left out.
- **PDF generation tries three ways, in order.** First a browser that is already installed prints the styled HTML: Edge on Windows, Chrome on macOS, Chrome or Chromium on Linux. Then the `md-to-pdf` tool, only if it is already installed. If both fail, it tells you to open the HTML file in your browser and print it to PDF (Ctrl+P or Cmd+P). The HTML is styled for clean printing.
- **A file name in the `Tailored CV` cell means "ready to send".** Postings often close within days. A finished CV that waits a week is often a CV for a closed role.
- **Help with the form is optional.** `/apply` fills it with you in your own browser and stops before Submit.
- **When you have applied, say so**: "Northwind applied". `/pipeline` records the date, the channel, this CV file, your form answers and any figure you stated.
- **A sent CV is frozen.** It is never edited again. Corrections go into new documents.

### /cover-letter

#### What it does

Writes a short cover letter for a role you have analysed with `/jd`. It explains why this role and this company, in your voice, and leaves the "what I did" to the CV.

#### When to use it

When an application asks for a letter, or a short note would help.

#### How to call it

```
/cover-letter
/cover-letter Northwind
```

It also starts when you say "cover letter", "write a cover letter", "application letter" or "letter of motivation". As with `/cv`, an optional company or role name selects the analysis. Without a name: one analysis is used directly, several and it asks which, none and it tells you to run `/jd` first.

#### What it asks you

- Which analysis, if there are several and you gave no name, or the name matches more than one.
- "What tone should the cover letter have?" (direct and confident / conversational and personal / formal and professional / short and punchy, three to four sentences).
- After showing the letter: "How does this feel? Want me to adjust the tone, length, or emphasis?" It revises until you are satisfied.

#### What it reads

- `encyclopedia/career-encyclopedia.md`. If it is missing, it tells you to run `/setup`.
- The chosen analysis in `jd-analysis/`, including its company research.
- `pipeline.md`, to find the role's row.

#### What it writes

- `tailored-cvs/{Name}-cover-letter-{company}-{role-short}.md`
- `tailored-cvs/{Name}-cover-letter-{company}-{role-short}.txt`, if you want a plain-text copy without markdown, for pasting into application forms.
- `pipeline.md`, if it exists and the role has a Queue row: the letter's file name is added as a note at the end of the `Recommendation` cell, for example `Apply · letter: Sam-Example-cover-letter-northwind-robotics-head-of-operations.md`. The `Tailored CV` cell is left alone: a file name there means a CV is ready to send.

#### Example

```text
Northwind Robotics is about to triple the team that gets its machines into
customers' warehouses. That is the stage I know best.

At Contoso Logistics I built the planning team from nothing to nine people
while volume doubled, and cut order-to-ship time from four days to two. I did
it from inside the warehouse, with the people who run the shifts. Your posting
asks for someone to "own the function before it exists". That sentence
describes my work since 2021.

I have led robotics integration, with my team doing the engineering. I would
bring the operator's view of what your customers go through in week one.

I would be glad to talk about how you plan the first 90 days.

Sam Example
```

#### Good to know

- One page at most, ideally under 250 words. Hiring managers skim.
- The structure is an opening of one or two sentences (never "I am writing to apply for..."), two or three short paragraphs on two or three things, and a confident close.
- It uses the posting's own words: if they say "builder", so does the letter.
- It only refers to experience that is in your encyclopedia.
- When you apply, tell `/pipeline`: it asks whether a cover letter or note went with the application, and offers the letter noted in the row as the default answer.

### /apply

#### What it does

Fills a job application form together with you, in your own browser, for one role you name. It uploads the tailored CV, types the answers your encyclopedia already holds, asks you for the ones it does not hold, shows you every value before you submit, and writes down exactly what the company receives. You give consent, pass robot checks, type passwords and click Submit.

#### When to use it

After `/cv`, when the Queue row says "Apply" and you want help with the form. It is optional: you can always fill the form yourself and tell `/pipeline` "Northwind applied".

It needs a browser-control tool connected to your own browser (in Claude Code: the Claude in Chrome extension). Without one it says so at the start and offers an application pack instead: the CV file and a sheet of answers to paste in by hand.

#### How to call it

```
/apply Northwind
```

It also starts when you say "help me apply to Northwind", "fill in the application for Northwind" or "open the form and fill it for me".

One role at a time. If you name several, it does them one after another, each to the end.

#### What it asks you

One question at a time, and only what the form requires and your records do not hold. Typical ones:

- If no browser is connected: whether to prepare the application pack or wait until you have connected the browser.
- When can you start? What figure goes into the salary field (default: the one from the analysis)?
- A language level on the form's scale, a degree level the form forces you to choose, right to work, relocation.
- If the name on your official documents differs from the name on your CV: which one this form gets.
- For a free-text question such as "why this role": it shows its draft and types it only after your yes.
- After you say you submitted: whether you changed anything before submitting.

It tells you, by name, what it leaves to you: sign-in or account creation, robot checks, verification codes, every consent box, and the Submit button.

#### What it reads

- `pipeline.md` (the role's Queue row), the role's file in `jd-analysis/` and the tailored CV in `tailored-cvs/`.
- `encyclopedia/career-encyclopedia.md` and earlier application records in `interviews/`, for the answers.
- `jd-log.md` and the Live and Closed tables, for the repeat check.
- The application form, in a new tab of your browser.

#### What it writes

- `interviews/{company}-application-{date}.md`: every field and value, the CV file, the figure stated, what was left for you, and the status. The status is "FORM FILLED, NOT SUBMITTED" until you say you submitted; "PACK PREPARED, form not opened" when no browser was connected.
- The encyclopedia, with any new fact you gave while answering.
- After you say you submitted: `pipeline.md` (the row moves from Queue to Live), the analysis file (`## APPLIED`) and `jd-log.md`, exactly as `/pipeline` does for "Northwind applied".

#### Example

```text
Your browser is connected; I will work in a new tab.

Northwind Robotics, Head of Operations. Checks before I open the form:
  analysis: jd-analysis/northwind-robotics-head-of-operations.md (7.8, apply)
  repeat check: no earlier application to Northwind
  CV: Sam-Example-cv-northwind-robotics-head-of-operations.pdf, two pages, looked at
  posting: still open

The form is on Northwind's own careers site. Some sites forbid automated form
filling in their terms. I work in your own browser, at your request, one form at
a time, and you review and submit. Left for you: the privacy box and Submit.

(one question: "Northwind asks when you can start. Your notice period is three
months to the end of a month." You pick "In more than three months".)

The form now contains:
```

| Field | Value | Where it came from |
|---|---|---|
| Name | Sam Example | Encyclopedia |
| City, country | Lyon, France | Encyclopedia |
| CV | Sam-Example-cv-northwind-robotics-head-of-operations.pdf | Uploaded first; two parsed dates corrected |
| Expected salary | 100,000 EUR | Your analysis |
| Earliest start | In more than three months | **You, today** |
| English | C1 | **My choice: check it** |
| How did you hear about us | Company careers page | The Queue row |

```text
Left for you: tick "I have read the privacy notice", then click Submit.
I left "Keep my profile for other roles" unticked.
Record saved: interviews/northwind-robotics-application-2027-03-09.md
(status: form filled, not submitted). Tell me when you have submitted.
```

#### Good to know

- **It never submits and never contacts anyone.** It stops before the last click. It does not write to recruiters.
- **Consent is yours.** It never ticks a privacy, terms or "keep my data" box and never accepts more than necessary cookies. It leaves optional boxes unticked and tells you about required ones.
- **Passwords, robot checks and verification codes are yours.** If the site needs an account, you create it or sign in, then say you are in.
- **The CV goes in first.** Many applicant systems read the uploaded CV and overwrite the form, so it uploads before typing and then corrects what the system misread: dates, titles, an invented degree.
- **It does not guess.** A figure, a date, a degree level or a language level that is not in your records becomes a question to you. Identity, tax and bank numbers are always typed by you.
- **The repeat check runs first.** If you already applied to this seat, also under another id, it stops. For a second seat at the same employer it checks that the figure is the same and that the new CV does not contradict the one they already hold.
- **Values it chose itself are marked** in the review table. Those are the ones to look at.
- **Some sites forbid automated form filling.** It says so before it starts. Whether to go on is your decision; the answer sheet in the record lets you type the form yourself.
- **A control that will not take its value** is left after two or three attempts, and named to you with the value that belongs there.
- **Personal data given for one form** (a date of birth, an address) is used for that application only.
- **The record is written before you submit**, so what the company received never depends on memory.

### /pipeline

#### What it does

Shows and maintains `pipeline.md`, the one file that tracks every job from discovery to outcome. It answers three questions: what do I still have to decide, what have I sent and to whom, and what is over.

#### When to use it

Whenever you want the overview, and every time something happens: you applied, you passed, a posting closed, a company replied.

#### How to call it

Type `/pipeline`, or just say what happened. It works out which action you mean:

| You say | What it does |
|---|---|
| `/pipeline`, "pipeline", "status", "what's open", "what do I still have to apply to" | **Show**: the Queue table, then three short lists: *Ready to send* (rows with a CV file, oldest first, with days waiting), *Due* (Live rows whose next-action date is today or earlier), *Inbox* (how many rows wait for `/brief`) |
| "what's my status", "overview" | Show, plus a workspace overview: encyclopedia present and last updated, dimensions defined, counts per table, number of analyses and CVs, the oldest unsent CV, the last hunt run |
| "Northwind applied", "I applied to Northwind" | **Applied**: asks what was submitted, moves the row from Queue to Live |
| "pass Fabrikam" | **Pass**: moves the row from the Queue or the Inbox to Closed, with your reason in your words |
| "Contoso is closed", "closed Contoso", "Contoso rejected me" | **Closed**: moves the row to Closed from wherever it is |
| "Northwind invited me", "update Northwind: second round on the 18th" | **Update**: edits the Live row (what happened, the date, the next action and its date) |
| "what follow-ups are due" | **Follow-ups**: Live rows by next-action date |

You can report several things at once ("applied to Northwind and Tailspin, Contoso is closed"). It makes each change and confirms in three lines what moved where.

#### What it asks you

For "applied", one question at a time, skipping what you already said:

1. Which channel? (company portal / the job board's own form / email to a person / through a recruiter)
2. Which CV file went out? (default: the one in the row)
3. Was a salary figure asked, and what did you enter? Any other form answers worth remembering (notice period, location, right to work, free-text questions)?
4. A cover letter or note? (default: the letter `/cover-letter` noted in the row, if there is one)

Otherwise:

- If a company name matches more than one row, it asks which.
- After a pass, if your reason is a reusable rule ("never this kind of role"), it offers to add it to `screening-criteria.md`.
- After an invitation, it offers `/prep`.

#### What it reads

- `pipeline.md`.
- `jd-log.md` and `jd-analysis/`, to build a Live row when you applied to something that was never in the Queue.
- For the overview: the encyclopedia, `dimensions.md`, `jd-analysis/`, `tailored-cvs/` and `scraper/hunt/run.log`.

#### What it writes

- `pipeline.md`. Created if missing, with this layout:

```markdown
# Pipeline

## Queue

| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |
|---|---|---|---|---|---|---|---|

### Inbox from the hunt

| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |
|---|---|---|---|---|---|---|---|

## Live

| Company | Role | Applied (date · channel) | What they received | Status / next action · date |
|---|---|---|---|---|

## Closed

| Company | Role | Date | Reason |
|---|---|---|---|
```

The real file also has a one-paragraph explanation under the title and one line under the Inbox heading.

- The role's file in `jd-analysis/`: an `## APPLIED <date>` section with the same facts. Passes, disclosed figures and terms are noted there too.
- `jd-log.md`: the Applied cell of the role's row.
- `screening-criteria.md`, if you accept the offer after a pass.

#### Example

The Queue, as `/pipeline` shows it:

| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |
|---|---|---|---|---|---|---|---|
| **Northwind Robotics** | Head of Operations · Lyon, hybrid | 7.8 | Builds the function from 12 to 40 people. States EUR 95k to 110k. | New | Apply | [gh-northwindrobotics-4411007](https://boards.greenhouse.io/northwindrobotics/jobs/4411007) | Sam-Example-cv-northwind-robotics-head-of-operations.pdf |
| **Fabrikam Health** | Director, Service Operations · Remote, EU | 5.9 prov. | Scope fits. Clinical background is a required Miss unless the open question changes it. | New seat, company seen | Hold: answer the open question | [gh-fabrikamhealth-88107](https://boards.greenhouse.io/fabrikamhealth/jobs/88107) | |
| **Tailspin Energy** | Head of Field Operations · Lyon | | Level and scope fit. New sector. | New | /jd | [4000000001](https://www.linkedin.com/jobs/view/4000000001/) | |

```text
Ready to send: Northwind Robotics, CV waiting 1 day.
Due: nothing.
Inbox: 0 rows waiting for /brief.
```

After "Northwind applied" and four short answers, the row leaves the Queue and this appears in the Live table:

| Company | Role | Applied (date · channel) | What they received | Status / next action · date |
|---|---|---|---|---|
| **Northwind Robotics** | Head of Operations | 2027-03-09 · company portal | Sam-Example-cv-northwind-robotics-head-of-operations.pdf. Salary field: 100,000 EUR. Notice period: 3 months. No cover letter. | Wait; follow up not before 2027-03-19 |

#### Good to know

- **It never submits an application and never contacts anyone.** "Northwind applied" is you reporting what you did. If `/apply` filled the form with you, its record already holds the answers and `/pipeline` asks only whether you changed anything.
- **You always know what each company received.** Every application records the CV file, the form answers and any figure you stated.
- **A sent CV is frozen.** Corrections go into new documents.
- **Follow-ups.** The default next action after an application is to wait, with a follow-up not before ten days. A follow-up message is drafted only when you ask, is one short line, never mentions other applications, and you send it yourself.
- **Unknown stays unknown.** When a status is not recorded, it says "not recorded". It does not guess that an application is "awaiting reply".
- **If a role closed before you applied although a CV was ready**, it tells you how many days the CV waited.
- **The Queue columns are fixed, in this order:** `Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV`. `Score` is blank until `/jd` has run ("prov." while an open question could still move it). `Tailored CV` is blank until `/cv` has run. The Queue is always sorted by score, with unscored rows last.
- **`Score` is the overall score from `/jd`**: the weighted mean of the dimension scores, with one decimal.
- **`Recommendation` uses one vocabulary**, shared by the hunt script and every command: `/jd`, `triage: /jd or pass`, `/cv`, `Apply`, `Apply and ask <what>`, `Hold: <for what>`, `Pass: <why>`. A short note may follow, such as `· letter: <file>` from `/cover-letter` or the closed mark from the open-posting check. Rows from the hunt carry a coloured marker in front. An older row that says "run /jd" means `/jd`.
- **Do not rename the heading `### Inbox from the hunt` or change its table header.** The hunt script looks for them.
- **The file is edited, never regenerated.** Changes are small and local, and no table is reordered unless you ask (except that the Queue stays sorted by score).
- A recruiter's unnamed client is written "Recruiter (client anonymous)".

### /prep

#### What it does

Prepares you for a specific call with a specific person, in a document written for speaking: one theme, a spoken opening, the hard questions with short honest answers, and what to say about salary and location. After the call, it turns your notes or transcript into a record the next round can build on.

#### When to use it

When you are invited to a screening call or an interview. And again right after the call.

#### How to call it

```
/prep
```

It also starts when you say "prepare me for the interview", "I have a call with Northwind", "interview prep" or "Northwind invited me".

After the call, paste the transcript, a file path to it, or your notes ("here is how it went"). It switches to recording the call.

#### What it asks you

Only what it cannot find in the invitation or your records, one question at a time:

- Who is the interviewer, and what is their role? (recruiter or talent partner / hiring manager / future peer / executive or founder)
- When, how long, and on which channel (video, phone, on site)?
- Has anything changed since you applied (another offer, a new constraint)?
- Which analysis, if several could match.

#### What it reads

- `encyclopedia/career-encyclopedia.md`. If it is missing, it tells you to run `/setup`.
- The role's analysis in `jd-analysis/`. If there is none, it asks for the posting and runs `/jd` first.
- The Live row in `pipeline.md` (or `jd-log.md`): which CV was sent, your form answers, any figure already stated. It then reads that exact CV, because the interviewer may quote it.
- Earlier files for the same company in `interviews/`.
- `interviews/speaking-playbook.md` and `cv-checklist.md`, if present. Both are optional files of your own. No command creates them, and `/prep` works the same without them.
- The standing rules in `CLAUDE.md`.
- The web, briefly: the interviewer (role, tenure, background, what they have said in public) and what has happened at the company since the posting.

#### What it writes

Before the call:

- `interviews/{company}-{stage}-prep-{YYYY-MM-DD}.md`, where the stage is `screen`, `hiring-manager`, `round2`, `final` and so on. The date is the date of the call, not the day the document is written. If the call has no date yet, today's date is used and the file is renamed once the date is fixed.

After the call:

- `interviews/{company}-{stage}-transcript-{date}.txt`, if you gave it a transcript that is not already in the workspace.
- A `## CALL HELD {date}` section added to the prep file: the outcome and next step, what they said, what you said (checked against your encyclopedia), lessons, and what did not come up.
- `pipeline.md`: the Live row's status, next action and date.
- The role's file in `jd-analysis/`: a dated section, any disclosed band or terms, and a revised score if the call changed the picture.
- `encyclopedia/career-encyclopedia.md`: new facts about you. Contradictions are flagged for you to resolve.

The prep document has these parts, in this order:

| Part | Content |
|---|---|
| Header | With whom, the seat, how and when you applied and with which CV, the analysis verdict, the meeting link |
| 0. What this call is | What this kind of interviewer checks, the ONE THEME sentence, the company's own phrases to use, and what to answer if they name a priority you have not prepared (your nearest evidence, by business function) |
| 1. Opening | "Tell me about yourself", 45 to 60 seconds, three chapters with the most relevant last |
| 2. Why this company | 30 seconds, three true reasons, the strongest last |
| 3. Why leave, why now | 30 seconds, with a list of things never to say here |
| 4. The one question they will certainly ask | A 40-second answer, then deeper material: two to four short proofs from your record, likely follow-ups, a second version of the answer |
| 5. Difficult questions | A table of questions and answers, built from every Adjacent and Miss row of the analysis and every awkward fact in the CV |
| 6. Compensation protocol | The exact sentences: ask how the package is built and what the band is before naming a number |
| 7. Location and presence protocol | Ask what presence the role needs before you answer |
| 8. Questions to ask | Five, about eight minutes |
| 9. Never say | One dense line |
| 10. What they have | The CV they hold. "They may quote it; agree with it." |
| 11. Logistics | The link, joining early, and the reminder to paste your notes afterwards |

#### Example

A few lines of a prep document. Rehearsed answers are in speech layout: one sentence per line, `|` for a short pause, `||` for a long pause, bold for the one stressed word.

```markdown
**ONE THEME:** Sam builds the operations function a growing company needs,
before the company knows it needs one.

**Their words to use:** "deployment", "first hire", "own the function".
Not: "fulfilment", "SLA".

## 1. Opening (about 50 seconds)

I run **operations** for a logistics company of 140 people. |
Before that, I spent six years on warehouse floors. ||
Three things matter for this seat. |
I built a planning team from **nothing**. |
I cut order-to-ship time from four days to **two**. |
And I did both while the company **doubled**, which your posting says comes next. ||
(Stop. Let them ask.)

## 5. Difficult questions

| Question | Answer |
|---|---|
| "Have you integrated robots yourself?" | No. My team did, and I led it. What I bring is the operator's side. |
| "You have no Black Belt?" | Correct. I have the results it is meant to produce. |
```

After the call, the record that is added:

```markdown
## CALL HELD 2027-03-15

**Outcome:** Positive. Next: hiring manager (VP Operations), week of 2027-03-22.
**What they said:** Reports to the VP Operations. Band: EUR 100k to 115k fixed.
**What you said:** Notice period 3 months (matches the form). "That works" to the band.
**Lessons:** The opening ran to about 90 seconds. Next time stop after the third point.
**Did not come up:** relocation, the Black Belt.

Rule for this company from now on: the midpoint of the band (107.5k) or above.
```

#### Good to know

- **Honesty rule.** Every claim in the document must be supported by your encyclopedia. Gaps get honest answers, not cover.
- **Answers stay under about 40 seconds.** Only the opening may run to about a minute. A sentence over 16 words is a warning light: split it.
- **Concede, then stop.** When a weakness is real, the prepared answer says so in one line, adds the one fact that matters, and ends.
- **Compensation.** Structure first, number second. Once a band is disclosed, the line is "that works", and nothing more. Bonus and equity are never folded into the base, and no figure from another application is ever named.
- **The document is for rehearsing aloud.** Close it before the call. Answers that sound memorised impress nobody.
- **Privacy.** Web research uses company and person names only. Your name and details are never put into a search or any outside service. Sources are cited at the end of the document, and anything that could not be verified is marked.
- **The read after the call is honest too:** what spoke for you, what spoke against, and nothing the transcript does not support.

### /rehearse

#### What it does

A mock interview built from your prep document. The coach plays the interviewer and asks one question at a time. After each answer you get measured feedback, then the follow-up question a real interviewer would ask.

#### When to use it

After `/prep`, ideally the day before the call. It is for making answers shorter and for surviving the second question. It is not for memorising a script.

#### How to call it

```
/rehearse
```

It also starts when you say "mock interview", "practise the interview", "drill me", "ask me the hard questions" or "test my answers".

During the session you can type three words: `pause` to stop (you get the scorecard), `skip` to move on, `again` to retry the same question.

#### What it asks you

Three questions to set the session, one at a time:

1. **Who am I playing?** The interviewer named in the prep file by default. Or: a recruiter or talent partner / the hiring manager / an executive or founder / a sceptical future peer.
2. **How hard?** Warm-up (the expected questions, friendly) / Realistic (follow-ups and one curveball) / Hostile (interruptions, doubt, the questions you hope they do not ask).
3. **How will you answer?** Speak and paste the dictated transcript (best) / type what you would say.

Then the interview itself, about eight to ten questions: the opening; why this company and why leave; the one question the prep file says they will certainly ask; two or three of the difficult questions, weakest first; compensation and location; one curveball the prep did not cover; "Do you have questions for me?" At least once the interviewer names a priority inside a question, to test whether you answer to it instead of telling the prepared story.

If several prep files exist, it asks which.

#### What it reads

- The prep file in `interviews/` for this company and stage. If there is none, it says `/prep` should run first. It offers a generic rehearsal from the analysis only if you insist.
- `encyclopedia/career-encyclopedia.md`, for every factual check.
- The role's analysis in `jd-analysis/` and the CV that was sent.
- Earlier `## REHEARSAL` sections in the prep file. It starts with the answers marked "drill again".

#### What it writes

- A section `## REHEARSAL {date} ({persona}, {difficulty})` at the end of the prep file: the scorecard, the three answers to drill and their tighter versions. Your prepared answers are not overwritten. Improved versions are added beneath them, with the date.

#### Example

One feedback block, after the opening:

```markdown
**Feedback** (out of role)

Good: you ended on their posting, not on your history.

- **Length**: 131 words, about 56 seconds. The opening may take 60, so this passes,
  but only just. Cut the sentence about the 2019 reorganisation.
- **Warning lights**: one sentence of 29 words ("When I joined, the team was...").
  "basically" 3, "you know" 2.
- **Unsupported claims**: "I integrated the picking robots". Your encyclopedia
  records this as led by you, done by your team. True version: "My team
  integrated the picking robots. I set the plan and the go-live date."
- **Tighter version**:

  I run **operations** for a logistics company of 140 people. |
  I built its planning team from **nothing**. |
  My team put picking robots into two warehouses, and I led that. ||
  You are about to grow from 12 people to 40. |
  That is the stage I **know**.

**Back in role:** "You say you led it. Who decided the go-live date, you or the vendor?"
```

And the scorecard at the end:

| Answer | Theme | Length | Honesty | Verdict |
|---|---|---|---|---|
| Opening | yes | 56 s of 60 | one unsupported claim | nearly |
| Why leave | partly | 34 s of 40 | clean | ready |
| Salary | no | 48 s of 40 | clean | drill again |

#### Good to know

- **Honesty rule.** It never coaches a claim your encyclopedia does not support. When an answer over-claims, the feedback says so and gives the true version, even if it is weaker.
- **Feedback is short.** Eight things can be checked (theme, length, warning lights, never-say hits, unsupported claims, their words, their priority, a tighter version). You get the three or four that would change the outcome, and one specific line of praise.
- **Length is measured.** Word count, converted at 140 words a minute. The target is under 40 seconds, 60 for the opening.
- **Speak, do not type.** Typing hides length and filler words.
- **Things it plays on purpose.** A "yes" question ("Could you start in March?"): a hesitant yes is flagged, because a delayed yes is heard as a no. The salary band: if you react with relief or name a lower figure, the scene is stopped and replayed. A real weakness: if you defend for thirty seconds, you are shown the one-line concession. Anything you volunteer that nobody asked for (family, other applications, criticism of an employer) is flagged.
- **At "Hostile"**, long answers are interrupted at 40 seconds: "Sorry, let me stop you there. In one sentence?"
- **The compression drill.** If two answers in a row run long, you tell one story in two minutes, then one minute, then thirty seconds, then one sentence.
- **After the scorecard** you get the three answers to drill, the one habit that would improve every answer, and one or two things to keep exactly as they are.
- If the session brings up a fact your encyclopedia lacks, or contradicts it, you are told and offered `/add-to-encyclopedia`.

## The hunt script reference

This part is for readers who are comfortable in a terminal. You do not need it to use `/hunt`: the command writes the configuration and prints the scheduler entry for you.

The script is `scraper/job_hunter.py`. It never applies to a job and never contacts anyone. It resolves all paths from its own location, so it can be started from any folder.

**Requirements:** Python 3.9 or newer, `pip install requests beautifulsoup4`, and for the screening step the Claude command-line tool (`claude`) on the same machine.

### What one run does

Before step 1, a run clears away what the retention settings allow: `scraper/hunt/<day>/filtered/` folders older than `retention_days` (30 by default) and, only if you set `seen_retention_days`, old entries of `seen.json`. See "Retention" under the configuration file.

1. **Search** every enabled source: the career sites on your watchlist and, if enabled, LinkedIn.
2. **Remove what is known**: ids in `scraper/hunt/seen.json`, in earlier `scraper/hunt/<day>/` folders, in `scraper/out/` and in `scraper/screening-log.md`. A posting with a new id can still be a **duplicate**: a repost, or a second seat with the same title. A new id counts as a duplicate in two cases: its company and title match a posting that was kept (screened, analysed or queued), or its company, title and location match a posting a filter dropped or another new posting of the same run. The same title in another city is therefore read again when the earlier one was filtered, because a location or language rule may drop one country and keep another. "On record" means `seen.json`, `scraper/out/jobs.csv` and `jd-log.md`. Filtered postings recorded before release 1.1.0 carry no location and block on company and title alone. A duplicate is not screened, but it is not dropped in silence: it is recorded in `seen.json` with the status `duplicate` and the id (or file) it duplicates, counted in the run log, and listed in the digest among the filtered postings. A card without a company or without a title is never matched this way.
3. **Title filters**: cheap pattern checks on the title, before anything is downloaded.
4. **Fetch** the full posting where the source did not already deliver it (LinkedIn and Workable).
5. **Rule filters** on the full text: posting language, required languages, location rules, keyword skips, a stated salary under your floor. Postings dropped here are saved under `scraper/hunt/<day>/filtered/`, so that a dry run can later measure a loosened rule.
6. **Screen** (when `screen_enabled` is `true` in the configuration, or with `--screen`; never with `--no-screen`): the survivors go to `claude -p` in batches, together with `screening-criteria.md` and `scraper/hunt/profile.md`. Each posting gets a verdict (strong, look or skip) and one line. At most `max_screen_per_run` postings are screened. No posting leaves this step without a verdict: one that was over the cap, in a batch whose model call failed, left out of the model's answer, or answered with a word that is not a verdict, is marked `unscreened`. It is listed in the digest under "Not screened", gets a row in the screening log, and stays saved for `--screen-only`. The run log and the digest say how many were left and tell you to run `--screen-only`.
7. **Output**: see "What a run writes".

### Command-line flags

```
python -X utf8 scraper/job_hunter.py [flags]
```

| Flag | What it does | Example |
|---|---|---|
| (none) | Search and filter. The model screen runs only if `screen_enabled` is `true` in the configuration. Without screening, the digest lists the survivors as candidates that were not screened, and nothing is added to the pipeline. This is the form the scheduler uses. | `python -X utf8 scraper/job_hunter.py` |
| `--screen` | Run the model screen in this run, whatever `screen_enabled` says. | `python -X utf8 scraper/job_hunter.py --screen` |
| `--hours HOURS` | Look-back window for searches, in hours. Overrides `hours` in the configuration for this run. | `python -X utf8 scraper/job_hunter.py --hours 96` |
| `--screen-only` | No search. Screen the saved postings of the last 7 days that have no verdict yet, newest first, up to `max_screen_per_run`. Use it after a failed model step or when a run reached the cap. Cannot be combined with `--no-screen`. | `python -X utf8 scraper/job_hunter.py --screen-only` |
| `--no-screen` | No model call in this run (free). It wins over `--screen` and over `screen_enabled` in the configuration. | `python -X utf8 scraper/job_hunter.py --no-screen` |
| `--max-fetch MAX_FETCH` | Cap on full-posting downloads for this run. Overrides `max_detail_fetches`. | `python -X utf8 scraper/job_hunter.py --max-fetch 50` |
| `--dry-run` | Run the filters again, with the current configuration, over what earlier runs saved. No network, no model, no writes, no lock. Three parts. First the setup: sources, queue file, whether the profile and criteria files exist, where `claude` was found, the model, the cap, whether screening is on without a flag, and how many saved postings of the last 7 days have no verdict yet. Then the postings of one saved day (or of several, with `--days`): those that passed and those a rule filter dropped, with the number that would flip in each direction and their ids. Then the title rules over every entry of `seen.json` that carries a title: how many would flip in each direction, for the same days and for the whole file. It ends with what it cannot measure, and builds the screening prompt for the first batch. | `python -X utf8 scraper/job_hunter.py --dry-run` |
| `--day DAY` | With `--dry-run`: the saved day to use, or the last day of the window (`YYYY-MM-DD`). The default is the latest saved day. | `python -X utf8 scraper/job_hunter.py --dry-run --day 2027-03-08` |
| `--days DAYS` | With `--dry-run`: cover the N calendar days that end with `--day`. The default is 1 and the most is 30. | `python -X utf8 scraper/job_hunter.py --dry-run --days 7` |
| `--verbose` | With `--dry-run`: also print the titles and companies behind the counts. Without it, the dry run prints counts and ids only. | `python -X utf8 scraper/job_hunter.py --dry-run --days 7 --verbose` |
| `--check-open` | Check whether the postings linked from the queue file are still open. Prints the time of the previous check, then a table of open, closed, unknown and not checked. It only reads, so it can run while a hunt is running. It records the time of this check in `scraper/hunt/state.json`, under the lock: if a hunt holds the lock, the time is not recorded and the output says so. | `python -X utf8 scraper/job_hunter.py --check-open` |
| `--mark` | With `--check-open`: write a warning mark and `closed <date>` into the Recommendation cell of each closed row. This rewrites the queue file, so the check takes the hunt's lock for its whole length. While a hunt is running it does not start: it prints "A hunt is running" and exits with code 2. While it runs, a hunt does not start either. | `python -X utf8 scraper/job_hunter.py --check-open --mark` |
| `--include-linkedin` | With `--check-open`: request LinkedIn links even though the LinkedIn source is off in the configuration. See the LinkedIn warning below before you use it. | `python -X utf8 scraper/job_hunter.py --check-open --include-linkedin` |
| `--force-unlock` | Take over the lock of a crashed run. Works for a run and for `--check-open --mark`. | `python -X utf8 scraper/job_hunter.py --force-unlock` |
| `--probe-boards COMPANIES` | No hunt. For each company it asks every supported career-site system whether it publishes a board under that name. COMPANIES is a comma-separated list, or a file with one company per line. After a colon you can give the board names to try ("Example Company: examplecompany example-co"); otherwise they are guessed from the company name. For each board that answers it prints the number of open jobs, the name the board gives for itself where the system has one, three sample titles and locations, and the entry for `sources.ats.companies`. It reads public job lists only: no model call, no lock, nothing written, your configuration untouched. It works before a configuration exists. | `python -X utf8 scraper/job_hunter.py --probe-boards "Example Company, Another Example"` |
| `--location-match REGEX` | With `--probe-boards`: also count the jobs whose location matches this pattern. The default is `sources.ats.location_match` from your configuration, if there is one. | `python -X utf8 scraper/job_hunter.py --probe-boards companies.txt --location-match "france"` |
| `--out FILE` | With `--probe-boards`: also write the result to FILE as JSON: the entries that answered with their counts and samples, and the companies without a board. | `python -X utf8 scraper/job_hunter.py --probe-boards companies.txt --out probe.json` |
| `-h`, `--help` | Show the list of flags and exit. | `python -X utf8 scraper/job_hunter.py --help` |

Notes:

- `-X utf8` is an option of Python itself, not of the script. The hunt skill uses it in every command, so that Python reads and prints UTF-8 text on every system.
- `--hours` only matters for sources that search by date, which today means LinkedIn. A career site always returns all of the company's open jobs, and step 2 removes the ones already seen.
- `--check-open` can check links to the six supported career-site systems, and LinkedIn links. Any other link is reported as "unknown". A Teamtailor career site on the company's own domain is recognised by the job id in the link text (`tt-careers.example.com-123`), which is how the hunt writes it.
- `--probe-boards` is a test, not a decision. The same board name can belong to another company: compare the board's own name and the sample titles with the company you mean before you add an entry. A board with no open job and no name is listed as empty and is not offered. One company costs about ten requests per board name tried, each to a different vendor, so fifty companies take several minutes. In a comma-separated list a comma starts the next company, so separate board names with a space; in a file a comma works too.
  - **LinkedIn links are only requested when the LinkedIn source is on** (`sources.linkedin.enabled`). With the source off, they are reported as "not checked (LinkedIn source is off)" and are never marked. `--include-linkedin` requests them anyway.
  - **A LinkedIn page with no apply button is reported as closed.** The public page, read logged out, never prints "Not currently accepting applications". A posting the employer has paused, or whose responses are managed off LinkedIn, simply loses its apply button. The script therefore treats a full page without that button as closed, so "closed" on a LinkedIn link can also mean "paused". A page that says "No longer accepting applications" or returns "not found" is closed too. A page that is too short to be a posting, or a failed request, is "unknown".
  - A career-site posting is closed when its id is no longer on the company's board.
  - An open LinkedIn card does not prove that the employer's own portal still accepts applications: when a posting sends you to a company portal, trust the portal.
- `--screen-only` and `--no-screen` contradict each other. The script refuses the pair.
- **What a dry run cannot measure.** It says so itself at the end of its output:
  - A posting dropped on its title was never downloaded. "Filtered -> kept" in the title section means it would be fetched the next time it is found. Whether it would then pass the rule filters or the model is not known.
  - Postings a rule filter dropped before release 1.1.0 were not saved, and `filtered/` folders older than `retention_days` are gone. A loosened rule can only be measured on the days that still have such a folder.
  - Duplicates, postings that came without a description, and postings your searches or your watchlist never found.
  - The model. Nothing is screened again, so a verdict is never re-checked.
- In the title section, "filtered" means dropped on the title at the time, under the reason names of this version or the older ones. Entries that never went through the title rules (duplicates, entries you added by hand) are left out.
- `--days` must be between 1 and 30. A day without a saved folder inside the window is simply not there.
- `--mark` only changes rows in the eight-column Queue format, and never marks a row twice.
- The script exits with code 2 when another run holds the lock, and stops with a message when there is no `scraper/hunt-config.json`.

### What a run writes

| File | Content |
|---|---|
| `scraper/digest/YYYY-MM-DD.md` | The digest. One section per run, added at the end of the day's file. |
| `scraper/hunt/YYYY-MM-DD/<id>.md` and `<id>.json` | Each posting that passed the filters: readable text, and the record the script reuses for `--dry-run` and `--screen-only`. |
| `scraper/hunt/YYYY-MM-DD/filtered/<id>.json` | Each posting a rule filter dropped (step 5): the same record plus its `reason`. `--dry-run` reads these to measure a loosened rule. Postings dropped on the title alone are not saved: they were never downloaded. Postings filtered before release 1.1.0 were not saved either. A run removes these folders when they are older than `retention_days` (30 by default), and nothing else from a day's folder. |
| `scraper/hunt/seen.json` | Every posting id seen and what happened to it: `filtered` (with the reason), `duplicate` (with `duplicate_of`: the id or file that already holds this company and title), `pending` (passed the title check, not downloaded yet), `candidate` (passed all filters, no verdict yet), `screened` (with verdict and line), `expired` (pending for more than 14 days). |
| `scraper/hunt/state.json` | What the script has to remember between runs: `last_check_open` (the time of the last `--check-open`) and `hours_once_used` (which `hours_once` was used, and when). Created when first needed. Written only while the lock is held. |
| `scraper/hunt/run.log` | One line per step, with a timestamp. Added to, never rewritten. |
| `scraper/hunt/hunt.lock` | Exists only while something is writing: a run, a `--check-open --mark`, or for a moment the write of `state.json`. The file says which. |
| `scraper/screening-log.md` | On a run with screening: a `HUNT <date>` section with one table row per screened posting. |
| The queue file (`pipeline.md`) | On a run with screening: one row per strong and worth-a-look posting, added after the last row of the Inbox table. `Score` and `Tailored CV` are blank, `Why` is the model's line, `Repeat/new` is `new · hunt <date>`, `Recommendation` is `🟢 /jd` for a strong posting and `🟡 triage: /jd or pass` for one worth a look. Ids already anywhere in the file are skipped. If the file does not exist, it is created with its three tables. |

Apart from `run.log` and the lock, every file is written through a temporary file and then copied into place, so a crash never leaves half a file.

Every command that writes one of these files holds `scraper/hunt/hunt.lock` while it does: a run, `--check-open --mark`, and the write of `state.json`. A dry run and a plain `--check-open` only read, and take no lock.

The script never writes `scraper/hunt-config.json`, `screening-criteria.md` or `scraper/hunt/profile.md`.

Each digest section starts with one heading line of counts:

```markdown
## Run 06:40 · 212 cards · 31 new · 22 filtered · 9 screened · **2 strong · 3 worth a look** · 4 skipped · model cost $0.41
```

A run without screening ends its heading differently, because nothing was screened:

```markdown
## Run 06:40 · 212 cards · 31 new · 22 filtered · 9 candidates (not screened)
```

A `--screen-only` run is marked `(screen-only)` after the time. When postings were left unscreened (the cap, a failed model call, or a posting the model left out of its answer), the heading ends with their number, one line under the heading names `--screen-only`, and the postings are listed under "Not screened". Counts are written in the singular where they are one: "1 card", "1 candidate (not screened)".

Below it come the strong postings, the ones worth a look, any that were not screened, and two folded lists: those the model skipped, and those filtered before the model, grouped by reason. The file puts a coloured marker in front of these headings (🟢 strong, 🟡 worth a look, ⚪ not screened, 🔴 skipped), and the same markers in the Inbox rows it writes.

Filter reasons you will see in the digest and in `seen.json`:

| Reason | Meaning |
|---|---|
| `title-level` | The title did not match `title_require` (your level) |
| `title-field` | The title did not match `title_domain_require` (your field) |
| `duplicate:<id>` | A new id for a posting already on record: same company and title as a kept posting, or same company, title and location as a filtered posting or another new posting of the run. `<id>` is the posting it duplicates, or `jd-log.md` or `scraper/out/jobs.csv` when the earlier record is there. |
| `title-skip:<pattern>` | The title matched a `title_skip` pattern |
| `<language>-language-posting` | The posting is written in a language listed in `languages.skip_postings_in` |
| `<language>-required` | The posting requires a language listed in `languages.skip_when_required` |
| the rule's own `reason`, or `location-rule` | A `location_rules` entry was not satisfied |
| the rule's own `reason`, or `keyword-skip` | A `keyword_skips` entry matched |
| `salary-below-floor:<amount>` | The highest stated salary is under your floor |
| `no-description` | The posting came back without any text |

Until this fix the first two reasons were called `title-not-leadership` and `title-not-tech`, which was wrong for anyone outside technology leadership. Entries written to `seen.json` and to older digests keep the old names. They mean the same, and everything that reads a reason accepts both.

### The configuration file

`scraper/hunt-config.json` is your file. `/hunt` writes it. `scraper/hunt-config.example.json` documents the keys: do not edit the example. Keys that start with an underscore are comments and are ignored. All patterns are regular expressions, matched without regard to case.

"Default" below is what the script uses when the key is absent. Every key below is in the example file. For the numbers and switches the example ships the same values as the defaults. Its titles, patterns, companies and floors are illustrations to replace. The script only reads your configuration. It never writes it.

**Run and pacing**

| Key | Meaning | Default | Example |
|---|---|---|---|
| `hours` | How far back a keyword search looks, in hours | `48` | `72` |
| `hours_once` | A wider window for one run, for example after a few days without a run. `0` means off. The first run after you save the file uses it. Later runs ignore it: the script notes the use in `scraper/hunt/state.json` and does not touch your file. Saving the file again with the key still set arms it again, so set it back to `0` when you next edit. Ignored when `--hours` is given, and by `--screen-only`. | `0` | `96` |
| `max_detail_fetches` | Cap on full-posting downloads per run. What is left over waits for the next run. | `150` | `350` |
| `detail_delay` | Seconds between full-posting downloads | `5.0` | `8.0` |
| `max_pages_per_search` | Result pages read per keyword search (10 cards per page) | `3` | `2` |
| `search_delay` | Seconds between search pages | `15.0` | `20.0` |

**Sources**

| Key | Meaning | Default | Example |
|---|---|---|---|
| `sources.ats.companies` | Your watchlist. One entry per company: `ats` (`greenhouse`, `lever`, `ashby`, `workable`, `personio` or `teamtailor`), `board` (the name in the careers address), an optional display `name`, and for a Lever board hosted in the EU (`jobs.eu.lever.co/<board>`) `"region": "eu"`. For a Teamtailor career site on the company's own domain, `board` is the host name (`careers.example.com`). A Personio entry may carry `"language"` (default `en`). | empty list | `[{"ats": "greenhouse", "board": "examplecompany", "name": "Example Company"}]` |
| `sources.ats.location_match` | Optional pattern. Jobs whose location does not match are ignored, so a global board does not flood your queue. | not set (every location kept) | `"europe\|emea\|remote\|france"` |
| `sources.linkedin.enabled` | Switches the LinkedIn source on. See the warning below. | `false` | `false` |
| `keywords` | Search titles, grouped into categories you name. The category name is shown to the screener. Used only by sources that search by keyword (LinkedIn). | empty | `{"A_operations_leadership": ["Head of Operations", "Director of Operations"]}` |
| `locations` | Search locations. Every keyword is searched in every location. | empty list | `["European Union"]` |
| `extra_searches` | Single extra searches: `keyword`, `location` and an optional `category` (default `C_extra`) | empty list | `[{"category": "C_home_market", "keyword": "Operations Director", "location": "Portugal"}]` |

**Title filters** (free, applied before anything is downloaded)

| Key | Meaning | Default | Example |
|---|---|---|---|
| `title_require` | The level you want. A title that does not match is dropped. | empty (no check) | `"director\|\\bvp\\b\|vice president\|head\|chief"` |
| `title_domain_require` | Your field. A title that does not match is dropped. | empty (no check) | `"operations\|logistics\|supply chain"` |
| `title_skip` | List of patterns for titles that look right and are not | empty list | `["\\b(intern\|junior\|assistant)\\b"]` |

**Rule filters** (free, applied to the full text)

| Key | Meaning | Default | Example |
|---|---|---|---|
| `languages.skip_postings_in` | Drop postings written in these languages. Codes: `de`, `fr`, `nl`, `it`, `es` (the English names, such as `German`, work too). | not set | `["nl"]` |
| `languages.skip_when_required` | Drop postings that require these languages ("fluent Dutch", "Dutch C1"). "Dutch is a plus" does not count. | not set | `["Dutch"]` |
| `languages.exempt_locations` | Places where neither language rule applies, as lower-case fragments of the location | not set | `["lisbon"]` |
| `languages.required_phrases` | Extra phrases (patterns) that also mean "required", keyed by the language name exactly as written in `skip_when_required`. | empty | `{"Dutch": ["nederlands vereist"]}` |
| `location_rules` | List of rules. A posting whose location matches `match` is dropped unless it states at least `require_salary_min` in `currency` and also contains `require_phrase`. Leave one of the two out to check only the other. `reason` names the drop. With `"only_if_all_locations_match": true` the rule only concerns a posting when every place it names matches `match`, so a posting open in several countries is kept. Places are separated by a semicolon, a middle dot, a slash or a line break; a comma-separated list is split only when it names two or more countries, because a comma usually sits inside one address. A list of cities in one field ("London, New York") cannot be told from "city, region" and stays one place. Without the key, one matching place is enough. | empty list | `[{"match": "united states\|\\busa\\b", "require_salary_min": 200000, "currency": "USD", "require_phrase": "sponsor\|relocation", "reason": "us-without-salary-and-sponsorship"}]` |
| `keyword_skips` | List of rules. A posting is dropped when `pattern` is in the title (with `in_title` true), or appears at least `min_hits_in_text` times in the text. `reason` names the drop. | empty list | `[{"pattern": "examplevendor", "in_title": true, "min_hits_in_text": 3, "reason": "examplevendor-centred"}]` |
| `salary_floor.default` | A posting that states a salary under this is dropped. An unstated salary is neutral. | not set (no check) | `100000` |
| `salary_floor.currency` | Currency of the floor. `EUR`, `GBP`, `USD` and `CHF` are recognised by symbol as well as by code. | `EUR` | `"EUR"` |
| `salary_floor.by_country` | A different floor where the location matches the pattern | not set | `{"\\bportugal\\b": 70000}` |

If you are reading this file as plain text: inside the tables, a pipe in a pattern is written `\|` because of the table syntax. In your configuration it is a plain `|`.

How the salary check reads a posting: it looks for amounts in your currency that stand near a salary word, reads "120k", "120.000" and a bare "120" as 120000, ignores amounts under 30,000 or over 400,000, and compares the highest one with your floor.

**Screening**

| Key | Meaning | Default | Example |
|---|---|---|---|
| `screen_enabled` | `true`: every run screens. `false`: a run screens only when started with `--screen`. `--no-screen` always turns screening off for that run. `/hunt` writes this key from your answer in the setup. | `false` | `true` |
| `screen_batch_size` | Postings per call to the model | `12` | `12` |
| `max_screen_per_run` | The most postings one run may screen. This caps what a run can cost. The rest appear in the digest as not screened and stay saved: `--screen-only` screens them later. **Key absent: the cap is 40. `null` or `0`: no cap.** | `40` | `20`, or `null` for no cap |
| `screen_model` | Model name passed to the Claude command-line tool. Empty means your default model. | `""` (your default model) | a model name your Claude CLI accepts |
| `claude_path` | Full path to the `claude` program. Empty means it is found on your PATH. Set it only if the scheduler cannot find it. | `""` (found on your PATH) | `"/usr/local/bin/claude"` |

Each batch sends the model the text of the postings (up to 7,000 characters each), your profile digest and your screening criteria, and nothing else. The model is called with no tools.

**Queue**

| Key | Meaning | Default | Example |
|---|---|---|---|
| `queue_file` | The file whose Inbox table receives the strong and worth-a-look postings. Relative to the workspace root, or an absolute path. | `pipeline.md` | `"pipeline.md"` |
| `queue_inbox_heading` | The heading the script looks for. New rows go under it. | `### Inbox from the hunt` | `"### Inbox from the hunt"` |

**Retention**

| Key | Meaning | Default | Example |
|---|---|---|---|
| `retention_days` | At the start of each run, the folders `scraper/hunt/<day>/filtered/` older than this many days are removed. Only those folders: the postings that passed, `seen.json` and the digests stay. `null` or `0` keeps them all. | `30` | `90` |
| `seen_retention_days` | `null` keeps every entry of `seen.json`. That is the safe choice, and the default. A number removes, at the start of each run, the entries older than that many days whose status is `filtered`, `duplicate` or `expired`. Entries with the status `candidate`, `screened` or `pending` are never removed, whatever their age. | `null` (keep everything) | `180` |

What removing an entry from `seen.json` costs: the script no longer knows that posting. If it is still listed somewhere, it counts as new again. It is filtered again and shows up in the digest again, or it is downloaded again. Career sites always list every open job, so with a watchlist a low number brings old filtered postings back every time they are removed. Leave `seen_retention_days` at `null` unless `seen.json` has grown too large, and then prefer a high number.

After any change by hand, run `--dry-run`. It must complete and show `profile: ok · criteria: ok`.

### Scheduling

The script must run on your own machine: it needs the workspace files and your own connection. `/hunt` prints the entry for your system with the real paths filled in. It does not create the task unless you ask. Find Python with `where python` (Windows) or `which python3` (macOS, Linux).

The entries below carry no screening flag. Whether a scheduled run screens is decided by `screen_enabled` in your configuration, which `/hunt` writes from your answer. An entry that ends in `--screen` (the form earlier versions printed) keeps working: the flag turns screening on for that run whatever the configuration says.

**Windows (Task Scheduler)**, one line in a terminal:

```
schtasks /create /tn "CareerCoach-JobHunt" /sc daily /st 06:40 /tr "\"C:\path\to\python.exe\" -X utf8 \"C:\path\to\workspace\scraper\job_hunter.py\""
```

**macOS / Linux (cron)**, via `crontab -e`:

```
40 6 * * * cd /path/to/workspace && /usr/bin/python3 -X utf8 scraper/job_hunter.py >> scraper/hunt/cron.log 2>&1
```

**macOS (launchd).** Not tested on a Mac by the maintainers: the file follows Apple's documented format, so check the first run in the log. Save it as `~/Library/LaunchAgents/com.careercoach.jobhunt.plist`, with your real paths:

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

Load it with `launchctl load ~/Library/LaunchAgents/com.careercoach.jobhunt.plist`. Remove it with `launchctl unload` and the same path. launchd starts programs with a short `PATH`: if the log says the Claude program was not found, set `claude_path` in the configuration.

To check that the task exists:

| System | Command |
|---|---|
| Windows | `schtasks /query /tn CareerCoach-JobHunt` |
| cron (macOS, Linux) | `crontab -l` |
| launchd (macOS) | `launchctl list \| grep com.careercoach.jobhunt` (a line means it is loaded; not tested on a Mac by the maintainers) |

The machine must be on at that time. After a missed day:

- **Career sites lose nothing.** A career site always lists every open job of a company, so the next run sees whatever was posted in between.
- **LinkedIn is searched by date.** Its look-back window (`hours`, 48 by default) covers one missed day. After a longer gap, run once with a wider window (`--hours 96`), or set `hours_once` to `96` in the configuration and let the scheduled run use it.

### Logs, the lock, and a failed run

- **The log** is `scraper/hunt/run.log`. Every run starts with a line `=== run <date> <time> · window <N>h · screen=<True or False>` and ends with `=== done`. The cron entry above also sends the script's output to `scraper/hunt/cron.log`, and the launchd file to `scraper/hunt/launchd.log`.
- **The lock** is `scraper/hunt/hunt.lock`. Every command that writes workspace files takes it: a run (created when the run starts, refreshed with every log line and every download, removed when the run ends), `--check-open --mark` (for the whole check), and the write of `state.json` (for a moment). It exists so that two commands never write `seen.json`, the queue file or `state.json` at the same time. The file names its holder: `(hunt)`, `(check-open --mark)` or `(check-open state)`.
- A second run started while the lock is fresh prints "Another hunt is running" and exits with code 2. The same happens when a `--check-open --mark` holds the lock.
- A `--check-open --mark` started while a hunt is running prints "A hunt is running", checks nothing and exits with code 2. A plain `--check-open` runs, but does not record its time: it prints "The time of this check was not recorded".
- A lock that has not been touched for 90 minutes is treated as left by a crashed run, and the next run takes it over by itself. If you know the run crashed and do not want to wait, add `--force-unlock`.

When a run fails or looks wrong, read the end of `scraper/hunt/run.log` first:

| You see | What it means | What to do |
|---|---|---|
| `HTTP 429 on search, backing off` | LinkedIn is limiting the search. The script waits (about 20, 40, 60, then 80 seconds) and retries. | Nothing. If it happens more every day, raise `search_delay`. |
| `fetch failed: HTTP 429` and `cooling down 60s` | A download was limited. The script waits 60, then 120, then 180 seconds. | Nothing. |
| `throttled four times in a row; stopping fetches` | The script gave up downloading for this run. The remaining postings are marked pending. | Nothing. The next run picks them up. Pending postings expire after 14 days. |
| `SCREEN FAILED for batch N` | The model call failed for one batch. Those postings are in the digest as not screened. | Run `--screen-only` within 7 days. |
| `batch N: no usable verdict for M postings; they stay unscreened` | The model's answer left postings out, or used a word that is not a verdict. They are in the digest under "Not screened" and in the screening log as `unscreened`. | Run `--screen-only` within 7 days. |
| `screening capped at N of M postings` | `max_screen_per_run` was reached. | Run `--screen-only` for the rest, read them by hand in the digest, or raise the cap. |
| `N postings of this run were left unscreened (M saved and unscreened in the last 7 days): run --screen-only` | The cap, a failed model call or an incomplete answer left postings without a verdict. The same sentence is in the digest. | Run `--screen-only`. It screens the newest first, up to the cap. |
| `N duplicates of a known company and title recorded` | New ids for postings already on record, from an earlier run or, with the same location, earlier in this run. They are in `seen.json` as `duplicate` and in the digest among the filtered postings. | Nothing, unless one is a real second seat: then open its link and run `/jd` on it. |
| `removed N filtered/ folders older than 30 days (retention_days)` | Old folders of rule-filtered postings were cleared away. | Nothing. Raise `retention_days` to keep them longer. |
| `removed N entries older than D days from seen.json (seen_retention_days)` | You set `seen_retention_days`, and old filtered, duplicate or expired entries were removed. | Nothing. Set the key back to `null` to keep everything. |
| `one-off window of Nh (hours_once) used for this run` | The run used `hours_once` from your configuration and noted it in `state.json`. | Set `hours_once` back to `0` when you next edit the configuration. |
| `career site 'Name': FAILED` | The board could not be read, or the career site asks in its `robots.txt` not to be used as input for AI models (the message says which). | Check the `ats` and `board` values of that company; `--probe-boards` tests them. A site that refuses stays unread: look at it by hand. |
| `no source enabled` | The watchlist is empty and LinkedIn is off. | Add companies with `/hunt`. |
| `No scraper/hunt-config.json` | There is no configuration. | Run `/hunt`. |
| `nothing new today` | The run worked and found nothing new. No digest section is written for that run. | Nothing. |
| `claude: NOT FOUND` in a dry run | The scheduler or shell cannot find the Claude command-line tool. | Set `claude_path` in the configuration. |

### Career-site sources

The default source. The script reads the public job lists that six applicant-tracking vendors publish for a company's open jobs. No login is used.

| System | The careers address looks like | The script reads |
|---|---|---|
| Greenhouse | `boards.greenhouse.io/<board>` or `job-boards.greenhouse.io/<board>` | `https://boards-api.greenhouse.io/v1/boards/<board>/jobs?content=true` |
| Lever | `jobs.lever.co/<board>` | `https://api.lever.co/v0/postings/<board>?mode=json` |
| Lever, hosted in the EU | `jobs.eu.lever.co/<board>` | `https://api.eu.lever.co/v0/postings/<board>?mode=json`. The watchlist entry needs `"region": "eu"`. |
| Ashby | `jobs.ashbyhq.com/<board>` | `https://api.ashbyhq.com/posting-api/job-board/<board>?includeCompensation=true` |
| Workable | `apply.workable.com/<board>` | `https://apply.workable.com/api/v3/accounts/<board>/jobs`, then one more request per job for its text |
| Personio | `<board>.jobs.personio.de` or `<board>.jobs.personio.com` | `https://<board>.jobs.personio.de/xml?language=en`, the XML feed of open positions that Personio documents for this purpose |
| Teamtailor | `<board>.teamtailor.com`, or the company's own careers host | `https://<host>/jobs.rss`, the jobs feed that Teamtailor documents: the address of the jobs page with `.rss`, 100 jobs per request |

**How to find a company's board name.** Open the company's careers page and click any job. Look at the address bar. If the address has one of the shapes above, the part marked `<board>` is the board name. Copy it exactly as written. If you cannot find one of these shapes, ask `/hunt`: it looks the company up and tells you when it uses another system that cannot be watched yet.

`/hunt` does this for you. It tests each company with `--probe-boards`, which tries the company's name on every supported system, and for a company it does not find that way it reads the board name from the careers address. You can check a Greenhouse name yourself: open `https://boards-api.greenhouse.io/v1/boards/<board>/jobs` in a browser, and a list of jobs means the name is right.

Good to know:

- Job ids from career sites have the form `<prefix>-<board>-<id>` in lower case, with the prefix `gh`, `lv`, `ab`, `wk`, `ps` or `tt`. LinkedIn ids are plain numbers.
- Workable does not include the job text in its list, so each Workable job that passes the title filters costs one download, counted against `max_detail_fetches`.
- Where Ashby or Workable publish a salary, it is added to the posting text, so your salary floor can act on it.
- Lever keeps some customers in an EU data centre. Their careers address starts with `jobs.eu.lever.co`, and their board does not exist on the global address: without `"region": "eu"` in the entry, the log shows `career site 'Name': FAILED` with "404". A queue link to `jobs.eu.lever.co` is recognised by itself when postings are checked for being open. This path was tested once against a live EU-hosted board on 2026-12-13.
- Where a posting is open in several places, the places are joined with a middle dot ("Lisbon · Madrid"). Location rules with `only_if_all_locations_match` rely on that.
- Personio and Teamtailor career sites belong to the company, not to the vendor. Before reading one, the script reads the site's `robots.txt` once. If it carries the line `Content-Signal: ai-input=no`, the site is not read and the log says so: the hunt hands postings to a model, and that line asks for the content not to be used that way.
- A Teamtailor career site on the company's own domain is given by its host name (`"board": "careers.example.com"`). Its links name no vendor, so the open-posting check recognises them by the job id the hunt writes as the link text.
- Personio's feed names offices, not countries. For those boards `sources.ats.location_match` and your location rules see city names.
- Personio and Teamtailor were tested against live public boards on 2026-12-19.
- Two systems were looked at and left out. SmartRecruiters documents a public posting interface, but the `robots.txt` of that host asks every automated client except one named bot to stay out. Recruitee's careers interface still answers without a key, but its documentation says a key of the company's becomes mandatory in February 2027. Workday and company-built career sites publish no list of this kind.

### LinkedIn: opt-in, with a warning

The LinkedIn source is off unless `sources.linkedin.enabled` is `true` in your configuration. `/hunt` never sets it without your explicit answer to the warning quoted in the [/hunt](#hunt) section. The source file `scraper/sources/linkedin.py` says it this way:

> Automated access to LinkedIn is against LinkedIn's User Agreement even for public pages. [...] If you enable it, you do so for personal, low-volume use and at your own risk: keep the delays, never run two instances, never raise the page counts to scrape in bulk.

How it works when it is on:

- It uses LinkedIn's public guest search and guest job pages. No login, no cookies.
- It searches every keyword in every location, plus your `extra_searches`, for postings from the last `hours` hours, reading up to `max_pages_per_search` pages per search and waiting `search_delay` seconds between pages.
- It downloads the full text of each posting that passes the title filters, waiting `detail_delay` seconds between downloads.
- On the first run with LinkedIn on, it writes the warning into `run.log` once.
- With the source off, the script requests nothing from LinkedIn. That includes `--check-open`: LinkedIn links in your queue are reported as "not checked (LinkedIn source is off)" unless you add `--include-linkedin`.

`/jd` and `/screen` are separate from this switch. They read a LinkedIn link only when you paste one, and they tell you before the request. The scraper they use, `scraper/linkedin_jd_scraper.py`, reads the public page logged out and has no cookie or login option.

Runs with LinkedIn on are slow by design. The delays are the safety margin: do not shorten them.

### Running the tests

From the workspace root:

```
python -X utf8 -m unittest discover -s scraper/tests -v
```

There are 105 tests in `scraper/tests/test_job_hunter.py`. They use no network and make no model calls: the LinkedIn search, the downloads and the model are replaced by fakes.

They are hermetic. Every test runs in its own temporary folder with invented fixtures (profile, criteria, postings, queue), and every path of the script points into that folder. A guard watches the whole run: if a test opens, lists, creates, changes or deletes anything in your real workspace other than the code under test, the tests folder and `scraper/hunt-config.example.json`, or starts a process or a network connection, the run fails. Set the environment variable `HUNT_TEST_AUDIT=1` to print what was touched.

They cover the LinkedIn card parser, the title filters and their reason names, language detection, required-language detection and extra phrases, location rules, salary parsing and floors, keyword skips, writing to the Inbox and its recommendation words, the open-posting check (LinkedIn on and off, the apply-button rule, the recorded time of the last check), the career-site helpers and the Lever EU addresses, configuration defaults (including that the example file is valid, agrees with the defaults in the code, and that LinkedIn is off by default), the screening switch, `hours_once` without writing the configuration, a complete run, duplicates, saving filtered postings, the dry run in both directions, a run without screening, `--screen-only` over 7 days with the cap, taking over a stale lock, and the screening cap. Since the review they also cover: a posting the model leaves out of its answer, a word that is not a verdict, the same company and title twice in one run, the lock around `--check-open --mark` and around the state file, the dry run over several days and its title section, the two retention keys, and singular and plural in the output.

They also cover the Personio and Teamtailor feeds with invented feeds (parsing, paging, a site that refuses, board names that are not valid, a feed that declares a document type), the board probe and its report (a look-alike board, an empty board, a refused site, the output file), the company list of `--probe-boards`, and location rules limited to postings that are open in one place only.

## Files in your workspace

Everything below lives in your workspace folder and stays on your machine. "The script" means `scraper/job_hunter.py`.

| File or folder | Created by | Also written by | Safe to edit by hand? |
|---|---|---|---|
| `CLAUDE.md` | `/setup` | | Yes. A re-run of `/setup` overwrites it. |
| `encyclopedia/career-encyclopedia.md` | `/setup` (only when it does not exist yet) | `/add-to-encyclopedia`, `/jd`, `/cv`, `/prep` | Yes. It is your source of truth. Keep the section headings. Remove an `[UNVERIFIED]` tag once you have confirmed the fact. |
| `dimensions.md` | `/dimensions` | | Yes, in the same format: the Weights table, the scoring anchors, one section per dimension. `/dimensions` is the easier way. |
| `jd-analysis/{company}-{role-short}.md` | `/jd` | `/cv` (answers to open questions), `/pipeline` (`## APPLIED`), `/prep` (after a call) | Yes, with care. Keep the headings the commands look for, such as `## Open questions (gap interview deferred)`. |
| `jd-log.md` | `/jd` | `/pipeline` and `/cv` (the Applied cell) | Yes. Keep the table shape: the script reads company and role from its rows to avoid showing you a role twice. |
| `tailored-cvs/` (CV as `{Name}-cv-{company}-{role-short}` with `.md`, `-styled.html` and `.pdf`; cover letter as `{Name}-cover-letter-{company}-{role-short}` with `.md` and, if you want it, `.txt`) | `/cv`, `/cover-letter` | | Before sending: yes. After sending: no. A sent CV is frozen, and corrections go into new documents. |
| `pipeline.md` | `/hunt`, `/pipeline`, or the script on its first screened run | The script (Inbox), `/screen` (Inbox), `/brief`, `/jd`, `/cv`, `/cover-letter` (a note in the row), `/pipeline`, `/prep` | Yes, with care. Keep the heading `### Inbox from the hunt`, its header row and the eight Queue columns. Do not edit it while a hunt is running. |
| `screening-criteria.md` | `/hunt` or `/screen` | `/hunt` (Tune), `/screen`, `/pipeline` (after a pass) | Yes. It is meant to be read and edited by you. It is sent to the model with every screening call. |
| `interviews/{company}-{stage}-prep-{date}.md` | `/prep` | `/prep` (`## CALL HELD`), `/rehearse` (`## REHEARSAL`) | Yes. Keep those two headings: later rounds and rehearsals read them. |
| `interviews/{company}-{stage}-transcript-{date}.txt` | `/prep` | | Leave it. It is the record of the call. |
| `interviews/{company}-application-{date}.md` | `/apply` | `/apply` and `/pipeline` (the status line, once you say you submitted) | Correct it if you changed a value before submitting. It is the record of what the company received. |
| `interviews/speaking-playbook.md`, `cv-checklist.md` | You, if you want them | | Yes. `/prep` reads them when they exist. No command creates them. |
| `scraper/job_hunter.py`, `scraper/linkedin_jd_scraper.py`, `scraper/sources/`, `scraper/hunt-config.example.json` | Copied from the plugin by `/hunt`, or by hand ([the hunt add-on](scraper/README.md)) | | No need. Personal rules belong in the configuration and in `screening-criteria.md`, not in the code. |
| `scraper/hunt-config.json` | `/hunt` | `/hunt` (Tune). The script reads it and never writes it. | Yes. It is plain JSON. Run `--dry-run` afterwards. |
| `scraper/hunt/profile.md` | `/hunt` | | Yes, with care. Keep it to one page. It is sent to the model with every screening call. Where it disagrees with the encyclopedia, the encyclopedia wins. |
| `scraper/hunt/hunt-config.backup-<date>.json` | `/hunt` (Tune) | | Leave them. They are your way back. |
| `scraper/hunt/seen.json` | The script | | No. It is the script's memory of every posting it has seen. |
| `scraper/hunt/state.json` | The script | | No need. It holds the time of the last open-posting check and the record of a used `hours_once`. Deleting it is harmless: the next check counts as the first, and a `hours_once` still set in the configuration is used once more. |
| `scraper/hunt/<date>/<id>.md` and `<id>.json` | The script | | No. `/jd` reads the `.md`. The script reads the `.json`. |
| `scraper/hunt/<date>/filtered/<id>.json` | The script | The script removes the folder after `retention_days` (30 by default) | No. The dry run reads them. |
| `scraper/hunt/run.log` | The script | | Read only. |
| `scraper/hunt/hunt.lock` | The script (a run, `--check-open --mark`, the state write) | | No. Use `--force-unlock` after a crash. |
| `scraper/hunt/cron.log`, `scraper/hunt/launchd.log` | Your cron entry or launchd file, if you use the ones above | | Read only. |
| `scraper/digest/<date>.md` | The script | | Read only. `/brief` reads it. |
| `scraper/screening-log.md` | `/screen` or the script | Both add to the end | Add to it if you must. Do not rewrite it: the script reads posting ids from it. |
| `scraper/out/jobs.csv`, `scraper/out/jobs/<id>.md` | `scraper/linkedin_jd_scraper.py`, run by `/screen` and `/jd` | | No. `/jd` and the script read them. |
| `.gitignore` | You, or `/setup` if there is none | `/setup`, `/hunt`, `/screen`. They only append lines. | Yes. |

The script also keeps one small marker file, `scraper/hunt/.linkedin-warning-shown`, once it has logged the LinkedIn warning.

If your workspace is a git repository, check what is ignored before you publish it anywhere. Exactly what the commands do:

- `/setup` appends every personal path that is missing, and tells you which lines it added: `CLAUDE.md`, `dimensions.md`, `jd-log.md`, `pipeline.md`, `screening-criteria.md`, `encyclopedia/`, `jd-analysis/`, `tailored-cvs/`, `interviews/`, `scraper/hunt-config.json`, `scraper/hunt/`, `scraper/digest/`, `scraper/out/` and `scraper/screening-log.md`.
- `/hunt` makes sure its own are there: `scraper/hunt-config.json`, `scraper/hunt/`, `scraper/digest/`, `scraper/screening-log.md`, `scraper/out/`, `screening-criteria.md`, `pipeline.md` and `interviews/`.
- `/screen` makes sure of `screening-criteria.md`, `scraper/out/` and `scraper/screening-log.md`.
- No command adds `cv-checklist.md` or other files of your own. Add those yourself.
- A workspace set up with an earlier version has only what `/hunt` added. Run `/setup` again (it leaves your encyclopedia alone) or add the lines by hand.
- Ignoring a file does not remove it from a repository it was already committed to.

## Troubleshooting

**The hunt is slow, or the log is full of "HTTP 429".**
That is LinkedIn limiting the rate, and it only happens with the LinkedIn source on. The script waits and retries by itself. After four limited downloads in a row it stops downloading and leaves the rest for the next run. A slow run is not a stuck run. If the number of back-offs grows from day to day, raise `search_delay`. Never start a second run to "help".

**There is no digest this morning.**
Type `/brief`. It reads the end of `scraper/hunt/run.log` and tells you which of four things happened: the run is still going, it finished with nothing new, it failed (it quotes the error line), or it never started. If it never started, the scheduled task did not fire: check that the machine was on, then ask `/hunt` for the status.

**The hunt missed a day.**
For career sites nothing is lost: they always list every open job, so the next run sees what was posted in between. LinkedIn is searched by date, and its look-back window (`hours`, 48 by default) covers one missed day. After a longer gap, run it once with a wider window: `python -X utf8 scraper/job_hunter.py --hours 96`. If you cannot run it by hand, set `hours_once` to `96` in `scraper/hunt-config.json`: the next scheduled run uses it once.

**A posting in my queue has closed.**
Ask `/hunt` "are these still open?", or run `python -X utf8 scraper/job_hunter.py --check-open`. Then tell `/pipeline`: "Contoso is closed". The row moves to the Closed table. If a CV was ready, you are told how many days it waited. An open LinkedIn card is no proof: if the posting sends you to a company portal, the portal is what counts.

**The check says a LinkedIn posting is closed, but I can still see it.**
Read logged out, a LinkedIn posting that the employer has paused looks like an open one without its apply button: the public page never prints "Not currently accepting applications". The script treats a posting page with no apply button as closed. Open the link while logged in. If it says "Not currently accepting applications", the check was right. If you can apply, tell `/pipeline` nothing and remove the closed mark from the row by hand.

**The check says "not checked (LinkedIn source is off)".**
You did not switch the LinkedIn source on, so the script does not request LinkedIn pages, not even to see whether a posting is open. Open those links yourself. If you accept the terms described under "LinkedIn: opt-in, with a warning", add `--include-linkedin` to check them with the script.

**The PDF was not created.**
`/cv` first prints the styled HTML with a browser that is already installed, then tries the `md-to-pdf` tool if you have it. It never fetches a tool. If both fail, open the `-styled.html` file in your browser and print it to PDF with Ctrl+P or Cmd+P. The HTML is styled for printing.

**Screening costs too much.**
The digest heading shows the model cost of each run. Four levers, cheapest first: tighten the free rule filters (`title_skip`, `title_domain_require`, `sources.ats.location_match`) so fewer postings reach the model; lower `max_screen_per_run`; set `screen_model` to a small model; or set `screen_enabled` to `false` (and take `--screen` out of your scheduler entry if it is there) for a free digest to read by hand. `/hunt` can change all of these for you.

**"Another hunt is running", but nothing is running.**
Open `scraper/hunt/hunt.lock`: it says what took the lock and when. If a `--check-open --mark` is running, wait for it: it holds the lock while it checks. Otherwise a run crashed and left the file behind. After 90 minutes without activity the next run takes the lock over by itself. To run now, add `--force-unlock`. Use it only when you are sure the other command is dead: two writers would both write `seen.json`.

**`--check-open --mark` says "A hunt is running".**
Marking rewrites the queue file, and a running hunt appends to the same file, so the check does not start. Wait until the hunt has finished (the log ends with `=== done`) and run it again. Or run `--check-open` without `--mark` now: it only reads. It will tell you that the time of the check was not recorded, which only means `/brief` checks again next time.

**The digest says postings were "not screened".**
Three possible causes. The run had no screening: its heading ends in "candidates (not screened)", because `screen_enabled` is `false` and the run was started without `--screen`. Or the model call failed (look for `SCREEN FAILED` in the log). Or `max_screen_per_run` was reached. In the last two cases a line under the digest heading says how many postings were left. Run `python -X utf8 scraper/job_hunter.py --screen-only`: it screens every saved posting of the last 7 days that has no verdict yet, newest first, up to the cap. Run it again if more are left. Postings older than 7 days are not picked up: read those by hand.

**A second opening at a company never showed up.**
A new id counts as a duplicate in two cases: its company and title match a posting that was kept (screened, analysed or queued), or its company, title and location match a posting a filter dropped or another new posting of the same run. The same title in another city is therefore read again when the earlier one was filtered, because a location or language rule may drop one country and keep another. A duplicate is not screened and it is not lost: it is in the digest among the filtered postings, under `duplicate`, with its id, and in `seen.json` with the id it duplicates. If it is a real second seat, open the posting and give it to `/jd`.

**I loosened a rule and the dry run shows no effect.**
The dry run can only re-evaluate what was saved. For a rule on the text: postings a rule filter dropped are saved from release 1.1.0 on, under `scraper/hunt/<day>/filtered/`, and kept for `retention_days`. Days before the upgrade have no such folder, and the dry run says so. Use `--days 7` (up to 30) to cover more than the latest day. For a rule on the title: look at the title section of the dry run. It runs your title rules over every title in `seen.json` and counts the flips. A title that would now pass was never downloaded, so the dry run cannot tell you whether the posting would survive the rule filters and the model. That shows in the next run. Add `--verbose` to see which titles flip.

**A posting is in the digest under "Not screened" although screening is on.**
The model's answer left it out, used a word that is not a verdict, the call failed, or the cap was reached. The line under the posting says which. Nothing is lost: run `python -X utf8 scraper/job_hunter.py --screen-only`.

**The scheduled run cannot find Claude.**
Run `python -X utf8 scraper/job_hunter.py --dry-run`. If it prints `claude: NOT FOUND`, set `claude_path` in `scraper/hunt-config.json` to the full path of the `claude` program.

**A company could not be added to the watchlist.**
Only Greenhouse, Lever, Ashby, Workable, Personio and Teamtailor boards are supported, and a Personio or Teamtailor career site can ask not to be read. For other companies, look by hand and bring what you find to `/screen` or `/jd`. It lands in the same queue.

**`/apply` says no browser is connected.**
It needs a browser-control tool attached to your own browser: in Claude Code, the Claude in Chrome extension, connected to the session. Connect it and say "apply" again. Without it, `/apply` prepares an application pack (the CV file and a sheet of answers) and you fill the form by hand.

**`/apply` could not fill a field.**
Some sites do not accept automated input in every control. It leaves the field after two or three attempts and names it, with the value that belongs there. Type that one yourself.

**The hunt keeps showing the wrong kind of role, or missed a good one.**
Tell `/hunt` in plain words: "that should have been a skip", "why did it miss Northwind". It finds where the decision was made and changes the configuration or adds a rule to `screening-criteria.md`.

**`/jd` or `/screen` could not read a LinkedIn link.**
The posting is closed, visible only when logged in, or LinkedIn is limiting the rate. Neither command guesses. Paste the text of the posting into `/jd`. For a rate limit in `/screen`, wait and re-run only the failed links with a longer delay.

**`/screen` fails with a "PermissionError".**
The list of links was written inside a folder that a cloud service (OneDrive, iCloud) keeps in sync. The skill writes it to a temp folder for this reason. If it happens, ask it to use a temp folder outside the workspace.

**Every scraped row has an empty title and company.**
LinkedIn has changed its page layout. The selector lists in `parse_job()` in `scraper/linkedin_jd_scraper.py` need updating.

**`scraper/job_hunter.py` is not in my workspace.**
Run `/hunt`. It copies the script, the LinkedIn scraper, the `sources/` folder and the example configuration from the plugin into `scraper/`. If your copy of the plugin came from Anthropic's plugin directory, it has no scripts: follow [the hunt add-on](scraper/README.md) first.

**The same role shows up again under a new id.**
That is what the repeat check is for. `/brief`, `/jd` and `/screen` all look the company and the id up in your records before doing anything, and tell you what you decided last time.
