<p align="center">
  <img src="plugin/assets/hero.png" width="100%" alt="An office worker riding a rocket toward a flag, past four waypoints: search, a checked document, a paper plane and a conversation">
</p>

# AI Career Coach

A plugin for Claude Code and Codex that turns your AI assistant into your long-term career positioning partner — not a one-shot CV writer.

> **What's new in 1.1** (December 2026): the plugin now works before and after the CV. `/hunt` finds postings for you every day and screens them against your profile. `/brief` and `/pipeline` keep one queue of decisions and a record of what every company received. `/prep` and `/rehearse` get you ready for the interview. It still never applies for you and never contacts anyone. See the [command reference](COMMANDS.md) and the [changelog](CHANGELOG.md).

> **Coming in 1.2: Codex support**, contributed by Mazen Alsenih. The same skills and the same career files work in Claude Code and in Codex. See [Using it in Codex](#using-it-in-codex).

## What it does

Most people paste a job description into AI and get a generic CV back. This plugin does something different: it builds a deep, persistent understanding of your career that **grows with every interaction**.

Every gap interview surfaces experience you forgot to mention. Every JD analysis reveals skills worth capturing. Every conversation adds to your career encyclopedia — so the 10th CV you generate is dramatically better than the first, because Claude knows things about your career that aren't on any single CV.

The plugin also tells you when to **pass** — your time is more valuable than another application.

### Use cases

1. **Analyze a job posting before applying** — Paste a JD, get an honest score across customizable dimensions (defaults: hard skills, domain, leadership, culture, career trajectory), and a clear recommendation: apply or pass. Stop wasting time on poor-fit roles.
2. **Surface hidden experience through gap interviews** — The interactive interview digs into your past and surfaces relevant experience you forgot to mention. "Oh right, I did pre-sales at that job too." Every discovery gets saved to your encyclopedia.
3. **Generate persona-targeted CVs** — The same career gets framed as "builder/CTO" for a startup, "SAP transformation leader" for enterprise, or "cloud modernization architect" for consulting — each truthful, each perfectly targeted to what the hiring manager is looking for.
4. **Find jobs automatically** — A daily hunt watches the career sites of companies you choose (and, if you opt in, LinkedIn), drops what fails your rules, lets Claude screen the rest against your profile, and hands you a short morning briefing. It never applies for you.
5. **Track your entire job search** — One pipeline file: the queue of jobs awaiting your decision, every application with exactly what that company received, and everything that closed. Nothing falls through the cracks.
6. **Prepare and rehearse interviews** — A preparation document written for *speaking* (one theme, the company's own words, answers under 40 seconds), a record of what was said on every call, and a mock interview that measures your answers.

## Getting Started

The steps below use Claude Code. For Codex, see [Using it in Codex](#using-it-in-codex): the workspace, the files and the commands are the same.

### Prerequisites

1. **Install Claude Code CLI** — If you don't have Claude Code yet, install it from [claude.ai/code](https://claude.ai/code). Claude Code is Anthropic's CLI tool for working with Claude directly in your terminal. Available on Mac, Windows, and Linux.

2. **Verify it works** — Open your terminal and run:
   ```bash
   claude --version
   ```

### Install the plugin

```bash
# Add the marketplace
claude plugin marketplace add max-favilli/ai-career-coach

# Install the plugin
claude plugin install ai-career-coach
```

On Claude Code 2.1.275 or later, one step inside Claude Code does the same:

```
/plugin install ai-career-coach --marketplace max-favilli/ai-career-coach
```

To upgrade an existing installation:

```bash
claude plugin marketplace update ai-career-coach-marketplace
claude plugin update ai-career-coach
```

**Two ways to get it, one difference.** Installed from this GitHub repository, as above, the plugin comes with the scripts of the automated job hunt. A copy added from Anthropic's plugin directory (on claude.ai, in Cowork, or synced into Claude Code) holds the skills only, because that directory accepts instructions and images from individual authors, not programs. Every command works in both, except that `/hunt`, `/brief` and reading a posting from a link need the scripts: [the hunt add-on](scraper/README.md) explains how to add them by hand.

### Using it in Codex

Use a current [Codex](https://developers.openai.com/codex/) client with plugin support. With the Codex CLI:

```bash
codex plugin marketplace add max-favilli/ai-career-coach
codex plugin add ai-career-coach@ai-career-coach-marketplace
```

Start a new Codex session in your job-search folder and select **AI Career Coach** in the skill picker, or ask "Set up my career coach". If `codex plugin add` is unavailable in your client version, register the marketplace with `codex plugin marketplace add`, then install **AI Career Coach** from that source in the desktop app's plugin browser. Restart the app and start a new chat after installing or updating.

Codex reads `.codex-plugin/plugin.json` and the existing `.claude-plugin/marketplace.json` through its legacy marketplace support, so there is one set of skills, not a copy per host. See OpenAI's [plugin packaging documentation](https://developers.openai.com/plugins/build/plugins).

**How to call a command.** This README and [COMMANDS.md](COMMANDS.md) write commands in their short form: `/setup`, `/jd`, `/cv`.

| | Claude Code | Codex |
|---|---|---|
| A command | `/ai-career-coach:jd` (namespaced plugin command) | `$ai-career-coach:jd`, or the skill picker |
| Plain words | "analyze this job" | "analyze this job" |

**One workspace, both hosts.** `/setup` writes its instructions into a marked block of `CLAUDE.md` in Claude Code and of `AGENTS.md` in Codex, and leaves everything outside the block alone. If you use both hosts in the same folder, run `/setup` once in each: the encyclopedia, analyses, CVs and pipeline are shared, and a second run never touches an existing encyclopedia.

**The automated hunt in Codex.** The daily hunt is a script that your operating system's scheduler runs, outside any session. Its screening step calls the Claude Code command-line tool (`claude`, or the path in `claude_path`). If you use only Codex and that tool is not installed, run the hunt with screening off (`screen_enabled: false` in `scraper/hunt-config.json`, or `--no-screen` for one run): the rule filters still work and the digest lists what passed them, not screened and not yet queued. `/brief` reports those candidates, and you can have them read against your criteria in the session, or send the good ones to `/jd`. With the Claude Code CLI installed, screening works whichever host you use for everything else.

### Set up your workspace

```bash
# Create a folder for your job search
mkdir my-job-search
cd my-job-search

# Launch Claude Code (or Codex: codex)
claude
```

### Build your career profile

1. **Run `/setup`** — it walks you through everything interactively:
   - Creates the folder structure
   - Builds your career encyclopedia through an interview (you can paste an existing CV or LinkedIn export to speed this up)
   - Optionally defines your scoring dimensions

2. **Analyze a job** — paste a job description with `/jd`:
   - Researches the company automatically
   - Scores the role against your profile across customizable dimensions (hard skills, domain, leadership, culture, trajectory)
   - Gives an honest recommendation: apply, stretch, or pass
   - Conducts a gap interview to dig into your past experience that matches this specific JD
   - New discoveries get added to your encyclopedia — so the next analysis is even better

3. **Generate a tailored CV** — run `/cv` if the analysis says it's worth applying

4. **Generate a cover letter** — run `/cover-letter` for a short, compelling letter in your voice

5. **Let it find jobs for you** — run `/hunt` once to set up the daily search (see [Find jobs automatically](#find-jobs-automatically)), then `/brief` each morning

6. **Keep track** — tell it "X applied" or "pass X"; `/pipeline` shows what is still open and which finished CVs have not been sent

7. **Get ready for the call** — `/prep` when you are invited, `/rehearse` the day before, and paste your notes or transcript into `/prep` afterwards

### For developers (from source)

```bash
git clone https://github.com/max-favilli/ai-career-coach.git
cd ai-career-coach
```

The repository has two parts. `plugin/` holds the skills, the images and a manifest of its own: it is a complete plugin made of instructions only, and it is the folder submitted to Anthropic's plugin directory. Everything else stays at the top: `scraper/` (the scripts of the hunt, an optional add-on), the tests, the validator and the documentation. The manifests at the top make the whole repository a plugin too, with the same skills plus the scripts; that is what a GitHub or Codex installation gets.

Claude Code loads project commands from `.claude/skills/`. That folder is not in the repository (it is in `.gitignore`), so a fresh clone has none. Copy the skills there, and repeat the copy after you edit one:

```bash
# bash
mkdir -p .claude/skills && cp -r plugin/skills/. .claude/skills/
```

```powershell
# PowerShell
New-Item -ItemType Directory -Force .claude\skills | Out-Null; Copy-Item -Recurse -Force plugin\skills\* .claude\skills\
```

Then open Claude Code in this folder. The tests of the hunt script run with `python -X utf8 -m unittest discover -s scraper/tests`.

To test the checkout as an installed plugin instead, register it as a local marketplace in the host you are testing:

```bash
# Claude Code
claude plugin marketplace add .
claude plugin install ai-career-coach@ai-career-coach-marketplace

# Codex
codex plugin marketplace add .
codex plugin add ai-career-coach@ai-career-coach-marketplace
```

If the marketplace name is already registered from another source, remove that registration first. Installing copies the plugin into a cache: reinstall after an edit and start a new session. For Claude Code, `claude --plugin-dir /absolute/path/to/ai-career-coach` loads the checkout directly for one session.

The package checks (the manifests, the skills and their Codex metadata, and that `plugin/` holds instructions and images only):

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate_plugin.py
python -m unittest discover -s tests
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the manual smoke tests in both hosts and for what the automated checks do not prove.

## Commands

| Command | What it does |
|---------|-------------|
| `/setup` | One-time onboarding. Creates your workspace, builds your career encyclopedia through an interactive interview. |
| `/dimensions` | Define the scoring criteria used to evaluate job descriptions against your profile. |
| `/jd` | Analyze a job description. Scores it on your dimensions, gives an honest recommendation, conducts a gap interview. Can analyze several postings at once (batch mode). |
| `/cv` | Craft a tailored CV for a role you've analyzed with `/jd`. Generates markdown, styled HTML, and PDF. |
| `/cover-letter` | Generate a tailored cover letter for a role you've analyzed with `/jd`. Short, compelling, in your voice. |
| `/add-to-encyclopedia` | Add new career content — paste a CV, LinkedIn export, or career notes and it gets integrated. |
| `/screen` | Quick pre-filter for a batch of job-posting links you found yourself: scrape, check for repeats, rank, queue the survivors. |
| `/hunt` | Set up, run and tune the automated daily job hunt. An interview defines your searches, filters, sources, screening model and cost cap. |
| `/brief` | The morning briefing: reads the hunt's digest, checks for repeats, triages the Inbox and shows your decision queue as one table. |
| `/install-add-ons` | Put the optional hunt scripts into your workspace, for copies of the plugin that came without them (Anthropic's plugin directory). You download the repository, it copies the four script items and checks what they need. It never downloads anything itself. |
| `/apply` | Fill an application form with you in your own browser, for one role you name: CV uploaded, answers from your encyclopedia, every value shown for review. You give consent and click Submit. Needs a browser-control tool (in Claude Code: Claude in Chrome). |
| `/pipeline` | Show and update `pipeline.md`: what is awaiting a decision, what was sent to whom, what closed. Understands "X applied", "pass X", "X is closed". |
| `/prep` | Prepare for an interview or screening call, written for speaking. Afterwards, records what was said on the call. |
| `/rehearse` | Mock interview from your prep document: one question at a time, feedback on length, theme, wording and honesty, then the follow-up probe. |

Full reference with examples: [COMMANDS.md](COMMANDS.md)

In Codex, the same commands are `$ai-career-coach:setup`, `$ai-career-coach:jd` and so on: see [Using it in Codex](#using-it-in-codex).

What changed in each release: [CHANGELOG.md](CHANGELOG.md)

## How it works

### The encyclopedia

The core of the system is your **career encyclopedia** — a structured document containing everything about your professional history: roles, achievements, technologies, skills (with honest proficiency levels), career aspirations, and key stories. The `/setup` command builds this through an interactive interview, and `/add-to-encyclopedia` lets you expand it over time.

The encyclopedia is the single source of truth. Every JD analysis and CV tailoring reads from it. **Crucially, it grows with every interaction:** gap interviews during `/jd` often surface experience you didn't think to include ("Oh right, I did pre-sales at that job too"), and those discoveries get added back to the encyclopedia. The more jobs you analyze, the more Claude knows about you, and the more precise every subsequent CV becomes.

### Dimensions

Scoring dimensions define what matters to YOU in a job. The defaults are:

| Dimension | What it measures |
|-----------|-----------------|
| **Hard Skills Match** | How well the JD's technical requirements overlap with your proven skills |
| **Domain Match** | Your familiarity with the industry and business model |
| **Leadership Match** | Whether the role's scope matches your leadership experience |
| **Culture & Values** | Company culture signals vs. what energizes you |
| **Career Trajectory** | Whether this role moves you toward your stated career goals |

You can customize weights, add dimensions, or remove ones that don't matter to you. `/dimensions` also proposes additions drawn from what your encyclopedia records (a salary minimum, a location limit), for you to accept or reject. Weights are equal unless you change them.

### JD analysis

When you run `/jd`, the plugin:
- Parses the job description into structured sections
- Identifies the "persona" the company is looking for
- Scores the match on each of your dimensions (presented as a table), with one overall score: the weighted mean of the dimension scores
- Gives an honest recommendation: **Strong match** / **Worth applying** / **Stretch** / **Pass**
- Conducts a gap interview — one question at a time with pre-baked answer options — to surface hidden experience and identify deal-breakers
- **Updates your encyclopedia** with anything new discovered during the interview (skills, experience, preferences you hadn't captured yet)
- Saves the analysis and appends to a running log (`jd-log.md`)

### Tailored CVs

The `/cv` command doesn't just reshuffle bullet points. It selects the right **frame** for your experience based on what the JD is actually asking for:

- **Builder / Technical Leader** — greenfield builds, architecture, hands-on depth
- **Enterprise / Strategic Leader** — scale, budget, team size, stakeholder management
- **Product / Digital Leader** — revenue impact, user growth, product thinking
- **Transformation Leader** — change management, modernization, crisis turnaround
- **Startup / CTO** — full-stack ownership, speed, founder mentality

It tailors the headline, summary, bullet selection, and emphasis to match. Output: markdown, print-ready styled HTML, and PDF.

### Find jobs automatically

`/hunt` sets up a small Python script (`scraper/job_hunter.py`) that your operating system's scheduler runs once a day:

1. **Discover** — it lists the open jobs on the career sites of companies you choose (Greenhouse, Lever, Ashby, Workable, Personio and Teamtailor boards, through the job lists these vendors publish) and, if you opt in, searches LinkedIn's public job pages for your target titles.
2. **Filter** — it removes everything already seen, then applies your rules without any AI cost: title level and field, posting language, required languages, location rules, stated salary under your floor.
3. **Screen** — the survivors are read by Claude against a one-page digest of your encyclopedia and your own screening criteria: *strong*, *worth a look* or *skip*, with one line of reasoning each.
4. **Queue** — strong and worth-a-look postings land in the Inbox of `pipeline.md`. `/brief` triages them each morning; you decide: `/jd`, `/cv`, apply, or pass.

Everything personal — your searches, floors, languages and rules of judgement — lives in files in your own workspace that `/hunt` writes by interviewing you. The script itself contains no one's preferences. When it gets something wrong, tell `/hunt` ("that should have been a skip") and the rule is written back to your criteria, so the next run is better.

**It never applies to a job and never contacts anyone.**

> **LinkedIn is opt-in, and you should know why.** The LinkedIn source reads public job pages without logging in, with long delays between requests. Automated access is nevertheless against LinkedIn's User Agreement. It is switched off by default; if you switch it on in `/hunt`, that is your decision, for personal low-volume use, at your own risk. The career-site sources use APIs the vendors publish for exactly this purpose.
>
> The same holds for single links: when you paste a LinkedIn job link into `/jd` or `/screen`, the command tells you it is about to read that public page, logged out, and that you can paste the text instead. Nothing in the plugin logs in to LinkedIn or sends cookies.

> **Cost.** The rule filters are free. The screening step runs on your own Claude account each time the hunt runs. As a guide, screening 20 to 60 postings in a run has cost about 1.50 to 3 US dollars with a large model, and a fraction of that with a small one. `/hunt` asks you whether to screen at all, which model to use and how many postings a single run may screen (40 unless you say otherwise). With screening off you get a free digest.

Postings close fast, often within days. `python -X utf8 scraper/job_hunter.py --check-open` checks whether the postings in your queue are still open (LinkedIn links only if you switched the LinkedIn source on), and `/brief` puts finished-but-unsent CVs at the top of the list.

### The pipeline

`pipeline.md` is one file with three tables:

- **Queue** — every job awaiting your decision, always in the same columns: `Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV`, ordered by score. The score appears when `/jd` has run, the CV file name when `/cv` has run.
- **Live** — every application you sent, with the date, the channel and exactly what that company received: which CV file, which form answers, which figure.
- **Closed** — everything passed, rejected or closed, with the reason.

Before anything is analysed, the plugin checks for repeats: job boards repost the same role under a new id, and applying twice by accident helps nobody.

### Filling the application form (optional)

A form is twenty minutes of typing what your encyclopedia already knows, with two or three questions in it that matter: the salary field, the start date, a degree level the form forces you to pick. `/apply` does the typing with you, in your own browser, and stops at those questions to ask you.

- **It checks for a browser first.** It needs a browser-control tool connected to your own browser (in Claude Code: the Claude in Chrome extension). If none is connected it says so at once and offers an application pack instead: the CV file and a sheet of answers to paste in by hand.
- **It uploads the CV first**, because many applicant systems read it and overwrite the form, then corrects what the system misread.
- **It never guesses.** What is not in your records becomes one question to you.
- **It leaves the decisions to you.** You sign in, pass robot checks, tick every consent box and click Submit. It shows you one table of every value before you do, and marks the values it chose itself.
- **It writes down what the company receives** before you submit, in `interviews/`.

Some job sites forbid automated form filling in their terms. `/apply` says so before it starts, works on one form at a time at your request, and never runs unattended.

### Interview preparation

`/prep` writes the preparation document for a specific call with a specific person. It is built on one idea: an interview is a conversation, and an answer longer than about 40 seconds turns it into a speech that nobody follows. So every prepared answer has:

- **ONE THEME** — the single sentence you want the interviewer to repeat to a colleague afterwards;
- **a translation pass** — your experience in the company's own vocabulary, not yours;
- **speech layout** — one sentence per line, pauses marked, the stressed word in bold, a warning at 16 words;
- **honest answers to the hard questions** — concede what is true in one line, then stop.

It also prepares the two conversations that cost people money and offers: compensation (structure first, ask the band, never undercut a band you were told) and location (ask before you answer). After the call, paste your notes or transcript and `/prep` records what was said, what you committed to, and what to correct next time.

`/rehearse` then plays the interviewer: one question at a time, feedback on length in seconds, filler words, unsupported claims and whether the theme landed, followed by the probe a real interviewer would ask.

## Workspace structure

After `/setup`, your workspace looks like this:

```
my-job-search/
├── CLAUDE.md                    # Behavioral instructions (created by /setup; AGENTS.md in Codex)
├── dimensions.md                # Your scoring criteria
├── jd-log.md                    # Running log of all analyzed JDs
├── pipeline.md                  # Queue, live applications, closed roles
├── screening-criteria.md        # Your personal pre-filter (used by /screen and the hunt)
├── encyclopedia/
│   └── career-encyclopedia.md   # Your career source of truth
├── jd-analysis/
│   └── {company}-{role}.md      # One file per analyzed JD
├── tailored-cvs/
│   ├── {Name}-cv-{company}-{role-short}.md
│   ├── {Name}-cv-{company}-{role-short}-styled.html
│   └── {Name}-cv-{company}-{role-short}.pdf
├── interviews/
│   └── {company}-{stage}-prep-{date}.md   # Prep, call record, rehearsal notes
└── scraper/                     # Only if you use /hunt or /screen
    ├── job_hunter.py            # The daily hunt (generic; your rules live in the config)
    ├── hunt-config.json         # Your searches, filters, sources, cost cap (written by /hunt)
    ├── digest/{date}.md         # What each run found
    └── hunt/                    # Saved postings, run log, your profile digest
```

Everything in this folder is yours and stays on your machine. If you keep the folder in git, `/setup` appends every personal path to `.gitignore` and tells you which lines it added: `CLAUDE.md`, `AGENTS.md`, `dimensions.md`, `jd-log.md`, `pipeline.md`, `screening-criteria.md`, `encyclopedia/`, `jd-analysis/`, `tailored-cvs/`, `interviews/` and the hunt's files under `scraper/`. `/hunt` checks its own files again when you set it up. A workspace created with an earlier version is not covered until you run `/setup` again or add the lines yourself, and ignoring a file does not remove it from a repository it was already committed to.

## Why it gets better over time

This is what makes the plugin different from a one-shot AI CV generator:

1. **JD #1:** You run `/setup`, paste your CV, answer 10 questions. The encyclopedia has the basics.
2. **JD #5:** Gap interviews have surfaced pre-sales experience you forgot, a side project with 1M users, and the fact that you provisioned cloud infrastructure yourself. All added to the encyclopedia.
3. **JD #15:** Claude knows your career so deeply that it can frame your experience as a "builder who brings order to complexity" for a startup, or an "SAP transformation leader" for an enterprise role, or a "cloud modernization architect" for a consulting firm — each version truthful, each perfectly targeted. The encyclopedia now contains insights that no single CV or LinkedIn profile ever captured.

The encyclopedia is the compounding asset. Every conversation makes it richer.

## Philosophy

- **Interview before crafting.** Every analysis starts with understanding, not output.
- **Honesty about fit.** The plugin tells you to pass when a role is wrong. That's a feature.
- **Never fabricate.** Strategic representation is OK. Lying is not.
- **Your voice, not corporate boilerplate.** The CV should sound like you, not a template.
- **One question at a time.** All interactions use interactive questions with pre-baked options. No walls of text.
- **You apply, you write, you decide.** The plugin finds, analyses, drafts and prepares, and can fill a form with you. It never submits an application and never contacts anyone.

## Requirements

- [Claude Code](https://claude.ai/code) CLI, or a [Codex](https://developers.openai.com/codex/) client with plugin support
- The screening step of `/hunt` needs the Claude Code CLI on the machine, also when you use Codex (without it, the hunt runs with screening off)
- A browser (Edge, Chrome or Chromium) for PDF generation: the styled HTML is printed to PDF. The `md-to-pdf` tool is used instead only if it is already installed
- A browser-control tool connected to your own browser, such as the Claude in Chrome extension (only for `/apply`; without it you get an answer sheet to paste in by hand)
- Python 3.9+ with the `requests` and `beautifulsoup4` packages, and the hunt scripts (only for `/hunt`, `/brief`, `/screen` and LinkedIn links in `/jd`; see [the hunt add-on](scraper/README.md))

## Author

Built by [Max Favilli](https://linkedin.com/in/maxfavilli) — making AI work for people, not the other way around.

## License

MIT
