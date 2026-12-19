---
name: brief
description: "Morning briefing after the automated hunt: read today's digest, check every candidate for repeats, triage the Inbox into the decision queue, flag closed postings and unsent CVs, and show the queue as one table. Use when: user says 'brief', 'morning briefing', 'what did the hunt find', 'what's new today', 'show me today's jobs', or a scheduled prompt asks for the daily briefing."
---

# Brief — The Morning Briefing

Turn last night's hunt into decisions. The hunt (`/hunt`) appended its strong and worth-a-look postings to the Inbox of `pipeline.md`; this skill triages that Inbox, so that the user ends up with one short table and a clear recommendation per row.

**Never apply and never contact anyone.** The briefing ends with recommendations.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

## Instructions

### Step 1: Find today's run

1. Look for `scraper/digest/<today YYYY-MM-DD>.md`. If the workspace has no `scraper/job_hunter.py` and no `scraper/digest/` folder, the automated hunt was never set up: say so in one line, point to `/hunt` (which explains the optional scripts), skip to Step 4 and show the queue as it stands.
2. **If it exists**, read it: the heading line of each run gives the counts (cards, new, filtered, screened, strong, worth a look, skipped, model cost). A run without screening ends its heading with "N candidates (not screened)" instead: say that nothing was screened, and that the candidates are listed in the digest to read by hand. A line under the heading saying a posting "was left unscreened" or postings "were left unscreened" means a model call failed, the model's answer left a posting out, or the cap was reached; they are listed under "Not screened": report the number and offer to run `python -X utf8 scraper/job_hunter.py --screen-only`, which screens them (it costs model usage, so ask first). The "Filtered before the model" list may hold a `duplicate` group: new ids for a company and title already on record. Mention the count; they need no action unless the user knows of a real second seat.
3. **If it does not exist**, read the tail of `scraper/hunt/run.log` and say in two lines what is happening: still running (rate-limit back-offs are the usual cause of a slow run), finished with nothing new, failed (quote the error line), or never started (the scheduled task did not fire: suggest `/hunt` status). If it is still running, say when you will look again and stop; do not start a second run.
4. If the newest digest is older than today, say so and brief from it anyway, clearly dated.

### Step 2: Repeat check, before anything else

Job boards repost the same role under a new id, recruiters re-advertise a client's role, and a company the user already applied to opens a sibling seat. For every strong posting and every worth-a-look posting you intend to keep:

1. Search the company name and the job id in `jd-log.md`, `pipeline.md` (all three tables), the file names and headers of `jd-analysis/`, and `scraper/screening-log.md` (ignore the lines today's hunt wrote itself).
2. Classify the row:
   - **New**: nothing on record.
   - **New seat, company seen**: another role at the same company was analysed or screened; name it and its verdict.
   - **Repeat**: the same seat under a new id, or a seat already applied to, passed or closed. Point to the earlier record. A repeat of a *passed* role is dropped; a repeat of an *applied* role is flagged "do not apply twice"; a reopened role with a CV on file is worth a line of its own.
3. Read the posting file (`scraper/hunt/<day>/<id>.md`) whenever the one-line verdict is not enough to judge. Never brief from a title alone.

### Step 3: Triage the Inbox

Open the queue file (`pipeline.md` unless the workspace's `CLAUDE.md`, or `AGENTS.md` in Codex, names another) and work through the Inbox table:

- **Into the Queue**: rows worth a decision. Fill `Repeat/new` and `Recommendation`. Move the row from the Inbox table into the Queue table.
- **One vocabulary for `Recommendation`**, here and in every other command: `/jd`, `triage: /jd or pass`, `/cv`, `Apply`, `Apply and ask <what>`, `Hold: <for what>`, `Pass: <why>`. A short note may follow ("/jd · ask comp first"). The hunt writes `/jd` for a strong posting and `triage: /jd or pass` for one worth a look, with a coloured marker in front; keep or drop the marker, it carries no meaning of its own. Rows written before this vocabulary may say "run /jd": read that as `/jd`, and write `/jd` when you touch the row.
- **Dropped**: rows you recommend skipping (a rule of the screening criteria fails on a closer read, a repeat of a passed role, a location or language wall). Remove them from the Inbox and name each one in the briefing with a five-word reason, so nothing disappears silently. If the user disagrees, put it back.
- Keep the Queue **ordered by score, unscored rows last**. Leave the Inbox table empty, with its heading and header row intact: the hunt script appends there.

Write the file through a temp file and move it into place. Never restructure the other tables while doing this.

### Step 4: Flag what is going stale

Postings close fast, often within days of being found. While you are in the file:

- **Unsent CVs.** Any Queue row with a file in `Tailored CV` that has been there more than two days is the most urgent item of the briefing: say how many days, and put it first (Step 5).
- **Closed postings.** Read `last_check_open` in `scraper/hunt/state.json`. Run `python -X utf8 scraper/job_hunter.py --check-open` when that time is more than 3 days old, or when the file or the key is missing (never checked). Without the hunt script in the workspace, skip the check and say that the links were not checked. Report closed rows and offer to move them to Closed. With the LinkedIn source off, LinkedIn links come back as "not checked (LinkedIn source is off)": say how many, and that the user can open them by hand. Do not add `--include-linkedin` yourself (see `/hunt`, Check open). Run the check without `--mark`: it only reads, so it is safe while a hunt is still running. If it says the time of the check was not recorded (a hunt held the lock), nothing is wrong: the next briefing checks again. Mark or move closed rows yourself when you edit the queue file in Step 3, not through the script.
- **Follow-ups due.** Any Live row whose next-action date is today or past.

### Step 5: Present

If Step 4 found unsent CVs, open the briefing with them, before anything else: the file, the role, the number of days. Then one line of counts. Then the table, always in this exact column order:

| Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV |
|---|---|---|---|---|---|---|---|

- Show today's new rows first, then (if the user asks for the whole queue) the rest by score.
- `Score` is blank until `/jd` has run. `Tailored CV` is blank until `/cv` has run; a file name there means "ready to send".
- `Why` is one or two short sentences: the decisive reason, plus compensation, attendance and language where the posting states them.
- `JD` is the link to the posting, with the job id as the link text.
- Keep cells short: eight columns are wide.

Close with, in this order:
1. What to do today, most urgent first: the unsent CVs (send or pass), then which rows to run `/jd` on, in order. If nothing in the batch is good, say so; do not manufacture a ranking.
2. One line naming the rows dropped at triage and why.
3. The other stale items from Step 4: closed postings and follow-ups due.

Unsent CVs come first in both places: at the top of the briefing and at the top of the closing list.

### Step 6: Feed the lesson back

If the batch shows a pattern (the same wrong kind of role surfacing every day, a good role the filters nearly dropped), say it in one line and offer `/hunt` tune. A reusable lesson belongs in `screening-criteria.md`.

## Scheduling the briefing itself

The hunt runs from the operating system's scheduler; the briefing needs an open session with the assistant (Claude Code or Codex). In a long-lived Claude Code session the user can ask for it to be repeated every morning (a session cron); otherwise they simply type `/brief` when they sit down.
