# Privacy Policy

AI Career Coach is a plugin that runs on your local machine, through the host you choose: Claude Code or Codex. It has no server of its own.

- **No data is collected by the plugin's author.** There is no analytics, no telemetry, no tracking, no account, no registration.
- **All your files stay local.** Your career encyclopedia, JD analyses, tailored CVs, pipeline, interview preparation and everything else are plain files in your workspace folder. Keep that folder separate from the installed plugin.
- **What the host itself sends.** Like any work you do in Claude Code or Codex, your prompts, your attachments, the files the assistant reads and its tool activity are processed by that host product's provider, under your own account and that product's data controls and privacy terms. Local storage does not mean the host processes everything on your device. The plugin adds nothing to that.

## What goes out to the internet, and when

The plugin's commands make network requests in the situations below, and in no others. None of them sends your name, your CV, your encyclopedia or any other personal data to the site that is read. The sites see the requests coming from your own internet connection, as they would if you browsed them.

| When | What is requested | From whom |
|---|---|---|
| `/jd` or `/screen` with a LinkedIn job link you pasted | The public page of that posting, logged out, with no cookies. The command tells you before the request, and you can paste the text instead. | linkedin.com |
| `/jd` with any other link you pasted | That page | The site in the link |
| Company research in `/jd` | Web searches with the company's name | The web search of your Claude Code or Codex session |
| Research in `/prep` | Web searches and page reads with the company's and the interviewer's names | The web search of your Claude Code or Codex session, and the pages it finds |
| `/hunt` setup, for each company you ask it to watch | The company's careers page, and one test call to its job board | The company's site; Greenhouse, Lever, Ashby or Workable |
| The hunt script, each time it runs | Described in the next section | Greenhouse, Lever, Ashby, Workable; linkedin.com only if you switched it on |
| The open-posting check (`--check-open`, run by `/hunt` and `/brief`) | The job boards of the postings in your queue. LinkedIn pages only if the LinkedIn source is on, or if you add `--include-linkedin`. | The same sites |
| `/cv`, when it makes the PDF with `npx md-to-pdf` | The `md-to-pdf` package, the first time it is used | The npm registry |

The screening step calls the provider saved in your hunt configuration: see below.

`/setup`, `/dimensions`, `/add-to-encyclopedia`, `/cover-letter`, `/pipeline` and `/rehearse` make no network requests of their own.

Nothing in the plugin logs in to LinkedIn. `scraper/linkedin_jd_scraper.py` has no cookie or login option.

## The automated job hunt (`/hunt`), if you use it

The hunt is optional. It is the only part of the plugin that makes requests without you typing a command: the script runs from your operating system's scheduler.

**What it requests.** The script downloads public job listings: the open-jobs lists of the companies on your watchlist, from the public job-board APIs of Greenhouse, Lever, Ashby and Workable; and, only if you switch it on, LinkedIn's public job search and job pages, without logging in. These requests contain a company's board name or your search keywords and locations. **They never contain your name, your CV, your encyclopedia or any other personal data.** The sites see the requests coming from your own internet connection, as they would if you browsed them.

**What it stores, locally only.** In `scraper/` in your workspace: the postings it found (`hunt/<date>/`, and under `hunt/<date>/filtered/` the ones a rule filter dropped, which are removed after 30 days unless you change `retention_days`), a record of every posting id it has seen and what happened to it (`hunt/seen.json`), a small state file (`hunt/state.json`), screening checkpoints with input fingerprints and verdicts (`hunt/screen-checkpoints.json`), a run log, a daily digest, your configuration (`hunt-config.json`, which normal runs only read; setup can create it if missing) and a one-page digest of your profile for screening (`hunt/profile.md`). Postings worth a decision are added to `pipeline.md`.

**What the screening step sends to your model provider.** When screening is on, the script starts the provider saved in `screen_provider` (`claude` or `codex`) under your authenticated CLI account. The screening prompt contains the postings, your profile digest (`hunt/profile.md`) and criteria (`screening-criteria.md`). Fresh setup selects the current host; existing configurations without the key retain Claude. There is no fallback to another provider on failure. Read those files before enabling screening, or use `--no-screen` to avoid model calls.

The Codex adapter runs in a temporary directory, ignores user configuration, suppresses project instructions and memories, disables tool integrations, and uses an ephemeral read-only session. Authentication remains in the normal CLI credential store; credentials are not copied into the workspace. CLI/provider defaults and organization-managed policies still apply. The adapter does not store raw CLI output or prompts in hunt logs; it records token usage, safe error messages and validated verdicts. Checkpoints contain verdicts and input fingerprints, not a second copy of the profile. See [screening details](docs/hunt-screening.md) for configuration and limits.

**LinkedIn.** The LinkedIn source is off by default. Automated access is against LinkedIn's User Agreement even for public pages; enabling it is your own decision and at your own risk. With the source off, the script requests nothing from LinkedIn, not even when it checks whether the postings in your queue are still open (unless you add `--include-linkedin` yourself). `/jd` and `/screen` read a LinkedIn link only when you paste one, and say so first.

**It never applies to a job and never contacts anyone.**

## Interview preparation (`/prep`)

When `/prep` researches a company or an interviewer on the web, it searches with their names only. It is instructed never to put your name or details into a search or any outside service.

## If your workspace is a git repository

Your workspace holds personal data. What the commands do about it:

- `/setup` appends every personal path to `.gitignore` and tells you which lines it added: `CLAUDE.md`, `AGENTS.md`, `dimensions.md`, `jd-log.md`, `pipeline.md`, `screening-criteria.md`, `encyclopedia/`, `jd-analysis/`, `tailored-cvs/`, `interviews/`, `scraper/hunt-config.json`, `scraper/hunt/`, `scraper/digest/`, `scraper/out/` and `scraper/screening-log.md`.
- `/hunt` makes sure the hunt's own files are in that list when you set the hunt up. `/screen` does the same for `screening-criteria.md`, `scraper/out/` and `scraper/screening-log.md`.
- A workspace created with a version before 1.1.0 is not covered until you run `/setup` again or add the lines yourself. `AGENTS.md` is in the list from 1.2.0.
- Ignoring a file does not remove it from a repository it was already committed to. If you publish the folder anywhere, check what you are publishing.

The plugin is open-source under the MIT License. You can inspect the full source code at [github.com/max-favilli/ai-career-coach](https://github.com/max-favilli/ai-career-coach).
