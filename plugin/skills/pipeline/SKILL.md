---
name: pipeline
description: "Show and maintain pipeline.md, the one file that tracks every job from discovery to outcome: the decision queue, live applications with exactly what each company received, and closed roles. Use when: user says 'pipeline', 'status', 'what's open', 'what do I still have to apply to', 'X applied', 'I applied to X', 'pass X', 'X is closed', 'X rejected me', 'X invited me', 'update X', 'what follow-ups are due'."
---

# Pipeline — One File, Every Job

`pipeline.md` answers three questions at a glance: **what do I still have to decide**, **what have I sent and to whom**, and **what is over**. Every other skill writes to it: the hunt and `/screen` add to the Inbox, `/brief` triages, `/jd` fills the score, `/cv` fills the CV file name. This skill shows it and records the user's own actions.

**Rules**
- **Never submit an application and never contact anyone on the user's behalf.** "X applied" is the user reporting what they did, also when `/apply` filled the form with them.
- **The user must always know exactly what each company received.** Every application row records the CV file, the form answers and any figure stated.
- **`pipeline.md` is irreplaceable working data.** Change it by small, located edits written through a temp file and moved into place. Never regenerate it from memory, never reorder a table the user did not ask you to reorder (except: the Queue stays sorted by score).
- If the workspace's `CLAUDE.md` (`AGENTS.md` in Codex) says the queue lives in another file or that `pipeline.md` has its own layout, follow that and do not restructure.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

## The file

Create it if missing, exactly like this:

```markdown
# Pipeline

_One file, three tables. **Queue**: every job that still needs a decision (/jd, /cv, apply or pass), ordered by score. **Live**: applications sent, with exactly what each company received. **Closed**: passed, rejected or closed postings. A row leaves the Queue once it is applied or passed._

## Queue

| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |
|---|---|---|---|---|---|---|---|

### Inbox from the hunt

_New postings land here after each hunt. Triage them with /brief: into the Queue, or dropped with a reason._

| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |
|---|---|---|---|---|---|---|---|

## Live

| Company | Role | Applied (date · channel) | What they received | Status / next action · date |
|---|---|---|---|---|

## Closed

| Company | Role | Date | Reason |
|---|---|---|---|
```

**Queue columns** (fixed, in this order):
- `Company`: bold; a recruiter's anonymous client is written "Recruiter (client anonymous)".
- `Role · Location`: title, city, attendance if known.
- `Score`: blank until `/jd` has run; then the overall score (the weighted mean of the dimension scores, one decimal, as `/jd` defines it), "prov." when open questions could still move it.
- `Why`: the decisive reason in one or two short sentences, with stated compensation.
- `Repeat/new`: "New", "New seat, company seen", or the pointer to the earlier record.
- `Recommendation`: the next action, in one vocabulary shared by the hunt script and every command: `/jd`, `triage: /jd or pass`, `/cv`, `Apply`, `Apply and ask <what>`, `Hold: <for what>`, `Pass: <why>`. A short note may follow (for example "Apply · letter: <file>", or the "⚠ closed <date>" the open-posting check adds). The hunt writes `/jd` for a strong posting and `triage: /jd or pass` for one worth a look, with a coloured marker in front. When reading, accept the older "run /jd" as `/jd`; when writing, use the vocabulary.
- `JD`: link to the posting, job id as link text.
- `Tailored CV`: blank until `/cv` has run; then the PDF file name. A file name here means "ready to send".

The heading `### Inbox from the hunt` and its table header must stay as they are: the hunt script looks for them.

## Verbs

Work out which one the user means. When a company name matches more than one row, ask which.

### show (default)

Print the Queue table in its column order, sorted by score with unscored rows last, then three short lists:
1. **Ready to send**: Queue rows with a CV file, oldest first, with the number of days waiting. Postings close within days; this is the list that costs interviews.
2. **Due**: Live rows whose next-action date is today or earlier.
3. **Inbox**: how many rows are waiting for `/brief`.

If the user asks "what's my status" or "overview", add the workspace overview: encyclopedia present and its last-updated date · dimensions defined · counts per table · analyses in `jd-analysis/` · CVs in `tailored-cvs/` · the oldest unsent CV · last hunt run (from `scraper/hunt/run.log`, if the hunt is set up).

### "X applied"

1. Find the Queue row. If there is none, check `jd-log.md` and `jd-analysis/` and build the Live row from there.
2. If `/apply` left a record for this role (`interviews/{company}-application-{date}.md`), read it first: it holds the channel, the CV file, the form answers and the figure. Ask only whether anything was changed before submitting, set the record's status to applied, and point "What they received" to it. Otherwise ask what was submitted, ONE question at a time (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat), skipping what the user already said:
   - Which channel? (company portal / the job board's own form / email to a person / through a recruiter)
   - Which CV file went out? (default: the row's Tailored CV)
   - Was a salary figure asked, and what was entered? Any other form answers worth remembering (notice period, location, right to work, free-text questions)?
   - A cover letter or note? (default: the letter named after "letter:" in the row's Recommendation cell, if `/cover-letter` left one)
3. Move the row: delete it from the Queue, add it to **Live** with today's date and channel, "What they received" filled in, and a next action with a date (default: "wait; follow up not before <ten days from today>").
4. Append the same facts to the role's file in `jd-analysis/` under `## APPLIED <date>`, and set the Applied cell in `jd-log.md`.
5. The CV that was sent is now frozen: never edit that file again; corrections go into new documents.

### "pass X"

Delete the row from the Queue (or the Inbox) and add it to **Closed** with today's date and the reason in the user's words. Note it in the analysis file if one exists. If the reason is a reusable rule ("never this kind of role"), offer to add it to `screening-criteria.md`.

### "closed X" / "X rejected me"

Move the row to **Closed** from wherever it is. Reason: "posting closed before applying", or "rejected <date>: <their wording, shortly>". For a rejection after an application, keep what they received in the reason cell or the analysis file. If a role closed before the user applied although a CV was ready, say how many days the CV waited: it is the most useful number in the file.

### "X invited me" / "update X …"

Edit the Live row's status: what happened, the date, the next action with its date. For an interview invitation, offer `/prep`. For any stated figure, band or term, record it in the row and in the analysis file.

### follow-ups

List Live rows by next-action date. Draft a follow-up only when the user asks; they send it themselves. One short line per follow-up; never mention other processes.

## Keeping it honest

- When a status is unknown, say "not recorded". Do not guess that an application is "awaiting reply".
- When the user reports several things at once ("applied to A and B, C is closed"), make each change, then show a three-line confirmation of what moved where.
- After any change, the Queue is still sorted by score and the Inbox heading and header are intact.
