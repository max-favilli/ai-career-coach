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
| `/hunt` setup, for each company you name or it proposes | The company's careers page where needed, and test calls to the job boards (`--probe-boards` tries the company's name on each supported system) | The company's site; Greenhouse, Lever, Ashby, Workable, Personio, Teamtailor |
| The hunt script, each time it runs | Described in the next section | Greenhouse, Lever, Ashby, Workable; the career sites of watched companies on Personio or Teamtailor; linkedin.com only if you switched it on |
| The open-posting check (`--check-open`, run by `/hunt` and `/brief`) | The job boards of the postings in your queue. LinkedIn pages only if the LinkedIn source is on, or if you add `--include-linkedin`. | The same sites |
| `/cv`, when it makes the PDF with `npx md-to-pdf` | The `md-to-pdf` package, the first time it is used | The npm registry |

The screening step of the hunt also calls your Claude provider, whichever host you use: see below.

`/setup`, `/dimensions`, `/add-to-encyclopedia`, `/cover-letter`, `/pipeline` and `/rehearse` make no network requests of their own.

Nothing in the plugin logs in to LinkedIn. `scraper/linkedin_jd_scraper.py` has no cookie or login option.

## The automated job hunt (`/hunt`), if you use it

The hunt is optional. It is the only part of the plugin that makes requests without you typing a command: the script runs from your operating system's scheduler.

**What it requests.** The script downloads public job listings: the open-jobs lists of the companies on your watchlist, from the public job lists of Greenhouse, Lever, Ashby and Workable and from the career sites of companies on Personio or Teamtailor (their jobs feed, and once per run their `robots.txt`); and, only if you switch it on, LinkedIn's public job search and job pages, without logging in. These requests contain a company's board name or your search keywords and locations. **They never contain your name, your CV, your encyclopedia or any other personal data.** The sites see the requests coming from your own internet connection, as they would if you browsed them.

**What it stores, locally only.** In `scraper/` in your workspace: the postings it found (`hunt/<date>/`, and under `hunt/<date>/filtered/` the ones a rule filter dropped, which are removed after 30 days unless you change `retention_days`), a record of every posting id it has seen and what happened to it (`hunt/seen.json`), a small state file (`hunt/state.json`), a run log, a daily digest, your configuration (`hunt-config.json`, which the script reads and never writes) and a one-page digest of your profile for screening (`hunt/profile.md`). Postings worth a decision are added to `pipeline.md`.

**What the screening step sends to your model provider.** When screening is on, the script calls the Claude command-line tool on your machine, under your own account. Each call contains: the text of the job postings being screened, your profile digest (`hunt/profile.md`) and your screening criteria (`screening-criteria.md`). Nothing else is sent, and it goes only to the Claude provider you already use. You can read both files before enabling screening, and you can run the hunt with screening off. This step always uses the Claude command-line tool, also when you use the plugin from Codex: without that tool on the machine, the hunt runs with screening off and this call is never made.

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
