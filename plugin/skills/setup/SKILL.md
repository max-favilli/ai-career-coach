---
name: setup
description: "Set up the AI Career Coach: create workspace structure, build your career encyclopedia through an interactive interview, and define scoring dimensions. Use when: user says 'setup', 'get started', 'initialize', 'onboard'."
---

# Setup — Career Coach Onboarding

One-time setup for the AI Career Coach. Creates workspace structure, builds your career encyclopedia through an interactive interview, and optionally defines scoring dimensions.

**One rule for a second run:** an existing encyclopedia is never rebuilt, re-interviewed or overwritten by `/setup`. A re-run only refreshes the Career Coach block in the host's instruction file (`CLAUDE.md` or `AGENTS.md`) and creates what is missing.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

If the current folder is the installed plugin directory itself (the host's plugin cache), ask the user for a career workspace before saving anything personal. A clone of the plugin's repository used as a workspace is fine: its `.gitignore` covers the personal files.

## Instructions

### Step 1: Check if already set up

**Pick the instruction file of the host you are running in:** `CLAUDE.md` in Claude Code, `AGENTS.md` in Codex. If you cannot tell which host this is, ask the user which file they want. "The instruction file" below means that one. Leave the other host's file exactly as it is unless the user asks for both.

Check whether the instruction file exists in the workspace root and whether it contains the managed block: the lines from `<!-- AI CAREER COACH:START -->` to `<!-- AI CAREER COACH:END -->` (Step 3).

- **It contains the managed block:** setup has been run. Warn the user: "Setup has already been run. Do you want to re-run it? This will replace the Career Coach section between the markers in your {CLAUDE.md or AGENTS.md} but will NOT touch anything outside the markers, your encyclopedia or other files." If they say no, stop.
- **It has no markers but holds a Career Coach section written by a version before 1.2.0** (it begins with `# Career Coach Command Center`): setup has been run. Say so and ask what to do with the file, with these options: "Replace the old Career Coach section with the new marked block" (lines outside that section are kept; changes the user made inside it are replaced, so say that) / "Keep my file exactly as it is" (leave the file untouched, do not append a second Career Coach section, and continue with the other steps) / "Stop".
- **It holds only the user's own instructions:** this is not a re-run. Nothing in the file will be changed; the block is added at the end (Step 3).
- **It does not exist:** first run.

Then check whether `encyclopedia/career-encyclopedia.md` exists and has content. Remember the answer: it decides Step 4. This applies on a re-run and also on a first run in a folder that already holds an encyclopedia.

### Step 2: Create folder structure

Create these directories if they don't exist:
- `encyclopedia/`
- `jd-analysis/`
- `tailored-cvs/`
- `interviews/`

### Step 2b: Keep personal files out of git

Run `git rev-parse --is-inside-work-tree` in the workspace. If it is not a git repository, skip this step.

If it is, make sure `.gitignore` (create it if missing) contains every one of these lines, and append the ones that are missing. Never remove or reorder existing lines.

```
# AI Career Coach: personal files
CLAUDE.md
AGENTS.md
dimensions.md
jd-log.md
pipeline.md
screening-criteria.md
encyclopedia/
jd-analysis/
tailored-cvs/
interviews/
scraper/hunt-config.json
scraper/hunt/
scraper/digest/
scraper/out/
scraper/screening-log.md
```

Tell the user which lines you added. Add one sentence: ignoring a file does not remove it from a repository it was already committed to, so if the folder was pushed anywhere before, they should check what is there.

### Step 3: Write the instruction file (`CLAUDE.md` or `AGENTS.md`)

Write the block below, markers included, to the instruction file chosen in Step 1, in the workspace root. Only the text between the markers is ever yours to change:

- **No file:** create it with the block.
- **A file with the managed block:** replace only what is between the markers. Everything outside them stays exactly as it is. If the block would not change, do not rewrite the file.
- **A file with an old, unmarked Career Coach section:** only if the user chose "Replace" in Step 1, replace that section, from `# Career Coach Command Center` to the end of its `## Representation Rules` list, with the block, and keep every line outside it. If you cannot tell where the old section ends, keep the doubtful lines below the block and say so. If the user chose to keep the file, do not write to it.
- **A file with only the user's own instructions:** append the block at the end.
- **Markers incomplete or duplicated** (a START without an END, two blocks): change nothing in that file, say what you found, and let the user decide. Never guess which text to replace.

In `AGENTS.md`, replace "Claude" with "The assistant" only in the opening paragraph and Core Principle 7 below. Keep the product name "Claude Code" in the host-specific question and invocation instructions.

```markdown
<!-- AI CAREER COACH:START -->
# Career Coach Command Center

This workspace is your long-term job hunting system. Claude is your career positioning partner, not a one-shot CV writer.

## Core Principles

1. **Never fabricate experience — but represent strategically.** Don't claim skills or achievements you don't have. But represent truthfully in the most favorable light. The CV's job is to get you past screening so you can prove your worth in person.
2. **Authenticity over polish.** Preserve your personal voice. Generic corporate language is the enemy.
3. **The encyclopedia is the source of truth.** `encyclopedia/career-encyclopedia.md` contains everything known about your career. Read it at the start of every task.
4. **Interview before crafting.** For every new JD, conduct a gap interview before writing anything.
5. **Honesty about fit.** Tell the user when a role is a poor match. Their time is more valuable than another application.
6. **Prepare speaking, not just content.** A correct interview answer is two-thirds of the job. Every prepared answer gets ONE THEME, the company's own vocabulary, and is written for speaking: one sentence per line, under about 40 seconds.
7. **Never submit, never contact.** Claude finds, analyses, writes and prepares, and with `/apply` can fill an application form together with the user. Submitting an application and writing to people is always the user's own act.

## Interaction Style

**CRITICAL:** When asking questions during gap interviews, encyclopedia building, or any coaching interaction:
- ALWAYS ask through the host's question tool: in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat
- Ask ONE question at a time
- Provide 2–4 pre-baked answer options that cover the most likely responses; if the host's input tool has a lower limit, use fewer options or ask a follow-up question
- Always allow a free-text answer; use the host's built-in free-text entry when available
- Wait for the answer before asking the next question
- Never dump multiple questions at once

## Scoring Presentation

When scoring a JD against dimensions, ALWAYS present scores as a table for easy scanning:

| Dimension | Score | Notes |
|---|---|---|
| Hard Skills | X/10 | Brief note |
| Domain | X/10 | Brief note |
| ... | ... | ... |

Follow the table with the overall score (the weighted mean of the dimension scores, one decimal; equal weights unless `dimensions.md` says otherwise), then the recommendation and key concerns.

## Folder Structure

- `encyclopedia/career-encyclopedia.md` — Single source of truth for career history
- `dimensions.md` — Scoring dimensions for JD evaluation
- `jd-analysis/` — Job description analyses
- `jd-log.md` — Running log of all analyzed JDs
- `tailored-cvs/` — Output CVs (markdown, HTML, PDF)
- `pipeline.md` — One file, three tables: the **Queue** of jobs awaiting a decision, **Live** applications with exactly what each company received, and **Closed** roles
- `interviews/` — Interview preparation documents, call records, rehearsal notes and the record of each application form
- `screening-criteria.md` — Your personal pre-filter (used by `/screen` and the hunt)
- `scraper/` — The job-hunt script, its configuration, daily digests and saved postings

## Pipeline Rules

- The Queue table always has these columns, in this order: `Company | Role · Location | Score | Why | Repeat/new | Recommendation | JD | Tailored CV`. Score is blank until `/jd` has run; Tailored CV is blank until `/cv` has run. It is ordered by score, unscored rows last.
- A row leaves the Queue only when the job is applied to (it moves to Live) or passed/closed (it moves to Closed).
- Update `pipeline.md` on every `/jd`, `/cv`, application, reply and rejection. Change it by small located edits written through a temp file; never regenerate it.
- Before analysing or saving any posting, check for repeats: the same role is often reposted under a new id.
- The user must always know exactly what each company received: record the CV file, form answers and any stated figure with every application.
- Never edit a CV that has already been sent. Corrections go into new documents.

## Available Commands

They can be invoked as `/ai-career-coach:name` in Claude Code and `$ai-career-coach:name` in Codex; plain-language requests also work.

- `/setup` — Initial onboarding (run once)
- `/dimensions` — Define or refine scoring dimensions
- `/jd` — Analyze a job description
- `/cv` — Craft a tailored CV after JD analysis
- `/cover-letter` — Generate a tailored cover letter after JD analysis
- `/add-to-encyclopedia` — Add new career content
- `/screen` — Quick pre-filter for a batch of job-posting links
- `/hunt` — Set up and run the automated daily job hunt
- `/brief` — Morning briefing: triage what the hunt found
- `/install-add-ons` — Put the optional hunt scripts into this workspace (only if your copy of the plugin came without them)
- `/apply` — Fill an application form with you in your own browser; you review and submit
- `/pipeline` — Show and update the pipeline ("X applied", "pass X")
- `/prep` — Prepare for an interview; record the call afterwards
- `/rehearse` — Mock interview from your prep document

## Representation Rules

- Never fabricate experience or skills
- Frame oversight as oversight, not hands-on expertise
- Early career dates can be approximate
- Strategic representation is OK — help the company make a good hiring decision
- Education: state what you studied and where, without specifying completion status unless the user tells you to
<!-- AI CAREER COACH:END -->
```

### Step 4: Build the career encyclopedia

**If `encyclopedia/career-encyclopedia.md` already exists and has content (Step 1), skip Step 4 and Step 5 completely.** Do not interview, do not parse a CV, do not save, do not touch the file. Tell the user: "Your encyclopedia is already there and I have not changed it. To add to it, run `/add-to-encyclopedia`." Then continue with Step 6. On such a run `/setup` only refreshes the Career Coach block in the instruction file and creates what is missing (folders, `.gitignore` lines).

Otherwise, build it now. Ask the user ONE question at a time and wait for the answer: in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat. Always provide pre-baked answer options; a free-text answer must always be possible.

**First question:** "Do you have an existing CV, LinkedIn export, or career summary I can start from?"
- Options: "Yes, I'll paste it now" / "Yes, I have a file path" / "No, let's start from scratch"

If the user already pasted or attached such material in this conversation, do not ask: use it.

**If they provide content:** Read it and parse it into the encyclopedia structure below. Then you MUST conduct a thorough clarification interview BEFORE saving. Do NOT skip this step. Do NOT move on to dimensions until the interview is complete.

**MANDATORY CLARIFICATION INTERVIEW (after parsing provided content):**

Go through the parsed content section by section and ask about anything that is missing, vague, or could be stronger. Ask ONE question at a time (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat). Typical gaps to probe:

- **For each role:** "What was your team size at {company}?" / "What was the key achievement you're most proud of here?" / "Why did you leave?"
- **Technologies:** "You mention {technology} — what's your honest proficiency level?" (Options: Deep hands-on / Working knowledge / Oversight only / Historical, not current)
- **Missing sections:** If the content doesn't mention side projects, education details, or career aspirations, ask about each.
- **Ambiguous dates:** "You mentioned {company} — when approximately did you start and leave?"
- **Achievements without metrics:** "You mention {achievement} — can you quantify the impact? Team size, revenue, users, budget?"
- **Career aspirations:** ALWAYS ask these even if not in the source content:
  - "What kind of role are you looking for next?" 
  - "What energizes you at work?"
  - "What drains you?"
  - "What's your minimum compensation requirement?"
  - "Location preferences — remote, hybrid, relocation?"

Ask at minimum 5-8 clarifying questions. The goal is to make the encyclopedia richer than the source content, not just a reformatted copy. This interview is the core value of the setup process. The user may decline a question (compensation and contact details in particular): do not press, record nothing for it and move on.

**If starting from scratch (no source content):** Interview systematically through each section below, one question at a time:

1. **Personal details** — name, email, location, languages
2. **Education** — degrees, institutions, dates
3. **Career timeline** — for each role, ask:
   - Company name and your title
   - Dates (approximate is fine)
   - Location
   - What did you build/lead/deliver? (key achievements)
   - Team size and scope
   - Technologies used
   - Why did you leave?
4. **Side projects** — any startups, open source, communities
5. **Technology skills** — for each technology, ask about proficiency level (deep/working/oversight/historical)
6. **Career aspirations** — what they want next, what energizes them, what drains them, practical requirements (salary, location, company size)

### Step 5: Save the encyclopedia

(Skipped when the encyclopedia already existed: see Step 4.)

Save to `encyclopedia/career-encyclopedia.md` with this structure:

```markdown
# Career Encyclopedia

> Single source of truth for your professional history.
> Last updated: {date}

## Personal Details
- Name:
- Email:
- Location:
- Languages:

## Education
(degrees, institutions, dates)

## Career Timeline
(chronological, each role as a ### subsection with: company, title, dates, location, achievements, team size, technologies)

## Side Projects & Entrepreneurship
(startups, open source, communities)

## Technology Skills — Truth Map
| Skill | Level | Notes |
|---|---|---|
(each technology with honest proficiency: deep/working/oversight/historical)

## Career Aspirations
- Ideal role:
- What energizes you:
- What drains you:
- Salary minimum:
- Location preferences:
- Company size/stage preference:
- Target companies:

## Key Stories & Differentiators
(leadership stories, crisis management, unique achievements — added over time through /add-to-encyclopedia)
```

Treat what the user states directly and what their own documents record as confirmed. Mark inferred, contradictory or uncertain claims with `[UNVERIFIED]`; never silently resolve a contradiction. If the user pauses the interview, save what is confirmed so far and list the gaps that remain, without filling them in.

### Step 6: Offer to define dimensions

Ask: "Would you like to define your scoring dimensions now? Dimensions are the criteria used to score job descriptions against your profile."
- Options: "Yes, let's do it" / "No, I'll do it later with /dimensions"

If yes, tell the user to run `/dimensions`.

### Step 7: Offer the automated hunt and ask for target companies

Ask: "Would you like me to look for jobs for you every day? The hunt watches the career sites of companies you choose (and, if you opt in, LinkedIn), filters postings with your rules, and puts the ones worth a decision into your pipeline."
- Options: "Yes, set it up" / "Later, I'll run /hunt when I'm ready" / "No, I'll bring my own job postings"

Unless the answer was "No", ask one more question: "Which companies would you like to work for? Name as many as you like, or I can propose a list from your profile when the hunt is set up."
- Options: "I will name some now" / "Propose a list later, in /hunt" / "Skip"

Write the answer to the encyclopedia, under Career Aspirations, on the line `Target companies:`: the names exactly as given, and the words `propose a list in /hunt` if the user asked for that. In an encyclopedia that already existed, add or fill only that line and change nothing else. `/hunt` starts its watchlist from this line. Do not look the companies up now, and do not judge the list: testing which career sites can be read is part of `/hunt`.

If the user wants the hunt, tell them to run `/hunt` (it needs Python 3.9+ on this machine and the hunt scripts, an optional add-on that `/hunt` explains when this copy of the plugin does not include them). Do not start it inside `/setup`: it is its own interview.

Print a summary of what was created (naming the instruction file that was written: `CLAUDE.md` or `AGENTS.md`), what was left untouched (an existing encyclopedia, everything outside the markers), which lines were added to `.gitignore` if the workspace is a git repository, and what commands are available.
