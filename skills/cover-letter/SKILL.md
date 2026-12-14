---
name: cover-letter
description: "Generate a tailored cover letter for a specific role after JD analysis. Use when: user says 'cover letter', 'write a cover letter', 'application letter', 'letter of motivation'."
---

# Cover Letter — Generate Tailored Cover Letter

Generate a short, compelling cover letter for a specific role after `/jd` analysis.

**Argument (optional):** a company or role name, as in `/cover-letter Northwind`. It selects the analysis. Without an argument the command behaves as described in Step 1.

## Instructions

### Step 1: Load context

1. Read `encyclopedia/career-encyclopedia.md`. If missing, tell the user to run `/setup` first.
2. List JD analyses in `jd-analysis/`.
   - **If the user gave a company or role name** ($ARGUMENTS, or in their words), match it against the file names and the headers of the analyses, ignoring case, partial matches allowed. One match: use it. Several matches: ask which, with only the matches as options. No match: say so, list what exists, and ask.
   - With no name: if only one exists, use it.
   - If multiple exist, ask the user which one (use AskUserQuestion with the available analyses as options).
   - If none exist, tell the user to run `/jd` first.
3. Read the selected JD analysis.

### Step 2: Determine the tone

Ask the user ONE question using AskUserQuestion:

"What tone should the cover letter have?"
- Options: "Direct and confident" / "Conversational and personal" / "Formal and professional" / "Short and punchy (3-4 sentences)"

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
- **Never fabricate.** Only reference experience that's in the encyclopedia.
- **Don't repeat the CV.** The cover letter explains WHY this role, not WHAT you did. The CV handles the what.
- **Show you researched the company.** Reference something specific about the company from the JD analysis (company research section).

### Step 4: Present and iterate

Show the cover letter to the user. Ask: "How does this feel? Want me to adjust the tone, length, or emphasis?"

Iterate until they're satisfied.

### Step 5: Save

Save to `tailored-cvs/{Name}-cover-letter-{company}-{role-short}.md`, using the user's name from the encyclopedia and the same `{company}-{role-short}` as the role's CV and analysis.

If the user wants a plain-text copy for pasting into an application form, also save it, without any markdown formatting, beside the first file under the same name with the other extension: `tailored-cvs/{Name}-cover-letter-{company}-{role-short}.txt`.

### Step 6: Note it in the pipeline

If `pipeline.md` exists (see the `/pipeline` skill) and the role has a row in the Queue, add the letter's file name as a note at the end of the row's `Recommendation` cell: `· letter: {Name}-cover-letter-{company}-{role-short}.md`. Leave the recommendation itself and every other cell as they are: the `Tailored CV` cell is for the CV only, because a file name there means "ready to send". Write through a temp file and move it into place. If the role has no Queue row, change nothing and say so.

When the user reports that they applied, `/pipeline` asks whether a letter went with the application and records it with the rest of what the company received.
