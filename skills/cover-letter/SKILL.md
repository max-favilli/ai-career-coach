---
name: cover-letter
description: "Generate a tailored cover letter for a specific role after JD analysis. Use when: user says 'cover letter', 'write a cover letter', 'application letter', 'letter of motivation'."
---

# Cover Letter — Generate Tailored Cover Letter

Generate a short, compelling cover letter for a specific role after `/jd` analysis.

**Argument (optional):** a company or role name, as in `/cover-letter Northwind`. It selects the analysis. Without an argument the command behaves as described in Step 1.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

## Instructions

### Step 1: Load context

1. Read `encyclopedia/career-encyclopedia.md`. If missing, tell the user to run `/setup` first.
2. List JD analyses in `jd-analysis/`.
   - **If the user gave a company or role name** (as the command's argument, or in their words), match it against the file names and the headers of the analyses, ignoring case, partial matches allowed. One match: use it. Several matches: ask which, with only the matches as options. No match: say so, list what exists, and ask.
   - With no name: if only one exists, use it.
   - If multiple exist, ask the user which one, with the available analyses as options (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat).
   - If none exist, tell the user to run `/jd` first.
3. Read the selected JD analysis. If it still has open questions (a deferred or paused gap interview) that matter for the letter, ask them first, one at a time, as `/cv` does.

### Step 2: Determine the tone

Ask the user ONE question and wait for the answer (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat):

"What tone should the cover letter have?"
- Options: "Direct and confident" / "Conversational and personal" / "Formal and professional" / "Short and punchy (3-4 sentences)"

If the user already named a tone, do not ask again.

### Step 3: Write the cover letter

Write a cover letter following these rules:

**Structure:**
- **Opening (1-2 sentences):** Why this role, why this company. NOT "I am writing to apply for..." — start with something that shows you understand what they need.
- **Body (2-3 short paragraphs):** Connect the user's most relevant experience to the JD's top priorities. Use concrete proof points from the encyclopedia — numbers, outcomes, scale. Focus on 2-3 things, not everything.
- **Close (1-2 sentences):** Forward-looking, confident, not needy.

**Rules:**
- **Keep it short.** Maximum one page. Ideally under 250 words. Hiring managers skim.
- **Use the user's voice.** Read the encyclopedia summary and career aspirations for tone. No corporate boilerplate.
- **Mirror the JD's language.** If they say "builder," use "builder." If they say "scale," use "scale."
- **Never fabricate.** Only reference experience that's in the encyclopedia. Leave out anything marked `[UNVERIFIED]` or contradictory until it is resolved, and do not invent enthusiasm, personal connections, metrics or achievements.
- **Don't repeat the CV.** The cover letter explains WHY this role, not WHAT you did. The CV handles the what.
- **Show you researched the company.** Reference something specific about the company from the JD analysis (company research section). If the analysis records that no research was possible, work from the posting itself and do not imply research that was not done.

### Step 4: Present and iterate

Show the cover letter to the user. Ask: "How does this feel? Want me to adjust the tone, length, or emphasis?"

Iterate until they're satisfied.

### Step 5: Save

Save to `tailored-cvs/{Name}-cover-letter-{company}-{role-short}.md`, using the user's name from the encyclopedia and the same `{company}-{role-short}` as the role's CV and analysis. Create the folder if it is missing. If a letter with that name belongs to a different posting, add the job id or the date to the new name instead of overwriting it.

If the user wants a plain-text copy for pasting into an application form, also save it, without any markdown formatting, beside the first file under the same name with the other extension: `tailored-cvs/{Name}-cover-letter-{company}-{role-short}.txt`.

### Step 6: Note it in the pipeline

If `pipeline.md` exists (see the `/pipeline` skill) and the role has a row in the Queue, add the letter's file name as a note at the end of the row's `Recommendation` cell: `· letter: {Name}-cover-letter-{company}-{role-short}.md`. Leave the recommendation itself and every other cell as they are: the `Tailored CV` cell is for the CV only, because a file name there means "ready to send". Write through a temp file and move it into place. If the role has no Queue row, change nothing and say so.

When the user reports that they applied, `/pipeline` asks whether a letter went with the application and records it with the rest of what the company received.
