# AI Career Coach

![An office worker riding a rocket toward a flag, past four waypoints: search, a checked document, a paper plane and a conversation](assets/hero.png)

A long-term job-search partner for Claude. It builds a detailed record of your career once, by interview, and uses it for everything after: judging job postings honestly, writing a CV for each role, keeping track of every application and preparing you for interviews. Every conversation adds to the record, so the tenth CV is much better than the first.

It never submits an application and never contacts anyone. Those are always your own acts.

## What you can ask for

| Command | What it does |
|---|---|
| `/setup` | Creates your career workspace and builds your career encyclopedia through an interview |
| `/dimensions` | Sets how jobs are scored against your profile |
| `/jd` | Analyses a job posting: every stated qualification matched against your record, a score, an honest recommendation, and questions about the gaps |
| `/screen` | A quick first look at several postings at once |
| `/cv` and `/cover-letter` | A CV and a short letter written for one role, from confirmed facts only |
| `/pipeline` | One file with what is awaiting a decision, what was sent to whom, and what closed |
| `/install-add-ons` | Copies the optional hunt scripts into your workspace from a copy of the repository you downloaded; it downloads nothing itself |
| `/apply` | Fills an application form together with you in your own browser; you give consent and click Submit |
| `/prep` and `/rehearse` | An interview preparation document written for speaking, and a mock interview with feedback |
| `/add-to-encyclopedia` | Adds new material to your career record |
| `/hunt` and `/brief` | A daily automated search for new postings and a morning briefing (needs the optional add-on below) |

Start with `/setup` in an empty folder that will be your career workspace.

## Install

From Anthropic's plugin directory, add **AI Career Coach** to your account. In Claude Code you can also install it from its own marketplace, which includes the optional hunt scripts as well:

```
/plugin install ai-career-coach --marketplace max-favilli/ai-career-coach
```

## What this plugin does on your machine

- **Files.** It reads and writes Markdown, HTML and PDF files in your career workspace: the encyclopedia, analyses, CVs, the pipeline and interview notes. Nothing personal is stored in the plugin itself, and nothing is sent to the plugin's author.
- **Web.** `/jd` and `/prep` may search the web for public facts about a company, using the search tool of your Claude app. Only company and role names are searched, never your details.
- **Browser.** `/apply` works only when you have connected a browser tool. It types into the application form you opened and stops before the last click. Without a browser tool it gives you a sheet of answers to paste in by hand.
- **PDF.** `/cv` prints its HTML file to PDF with a browser that is already installed on your computer. If that is not possible, it tells you how to print the file yourself.
- **Programs.** The plugin contains no programs, no hooks, no servers and no settings. It is made of instructions (skills) only.

## Optional add-on: the automated job hunt

`/hunt`, `/brief`, and reading a job posting straight from a link in `/jd` and `/screen` use a small set of Python scripts. They are not part of this plugin. They live in the plugin's public repository, with a page that explains how to add them to your workspace:

[The hunt add-on](https://github.com/max-favilli/ai-career-coach/blob/main/scraper/README.md)

Without the add-on, everything else works: paste the text of a posting and continue from there.

## More

- [Every command, with examples](https://github.com/max-favilli/ai-career-coach/blob/main/COMMANDS.md)
- [Privacy](https://github.com/max-favilli/ai-career-coach/blob/main/PRIVACY.md)
- [Source, issues and change history](https://github.com/max-favilli/ai-career-coach)

MIT licence. Written by Max Favilli, with contributions from Mazen Alsenih.
