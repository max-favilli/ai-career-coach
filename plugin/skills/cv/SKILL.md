---
name: cv
description: "Craft a tailored CV for a specific role after JD analysis. Generates markdown, styled HTML, and PDF. Use when: user says 'write a CV', 'tailor my CV', 'create a resume for this role'."
---

# CV — Craft Tailored CV

Generate a tailored CV for a specific role after `/jd` analysis and gap interview are complete.

**Argument (optional):** a company or role name, as in `/cv Northwind` or `/cv head of operations`. It selects the analysis. Without an argument the command behaves as described in Step 1.

## Workspace and invocation

Career files live in the user's career workspace: resolve their paths relative to it, never to the installed plugin directory. The commands this skill names in their short form (`/jd`, `/cv`, `/setup` and the others) are this plugin's skills: they can be invoked as `/ai-career-coach:skill-name` in Claude Code and `$ai-career-coach:skill-name` in Codex; natural-language requests also work.

## Instructions

### Step 1: Load context

1. Read `encyclopedia/career-encyclopedia.md`. If missing, tell the user to run `/setup` first.
2. List JD analyses in `jd-analysis/`.
   - **If the user gave a company or role name** (as the command's argument, or in their words: "write the CV for Northwind"), match it against the file names and the headers of the analyses, ignoring case, partial matches allowed. One match: use it. Several matches: ask which, with only the matches as options. No match: say so, list what exists, and ask.
   - With no name: if only one exists, use it.
   - If multiple exist, ask the user which one, with the available analyses as options (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat).
   - If none exist, tell the user to run `/jd` first.
3. Read the selected JD analysis. If it was a "Pass" recommendation, warn the user: "This JD was analyzed as a Pass. Are you sure you want to tailor a CV for it?"
4. If the analysis has an `## Open questions (gap interview deferred)` section (it came from `/jd` batch mode), or records an interview the user paused with questions still open, ask those questions now, ONE at a time (in Claude Code use the AskUserQuestion tool; in Codex use its interactive user-input tool only when available in the current mode, following its option limits; otherwise ask directly in chat), before writing anything. Record the answers in the analysis file and the encyclopedia. A CV is never written around an unanswered question.

### Step 2: Select the frame

Based on the JD persona identified in the analysis, select the right "frame" for the user's experience. Common frames:

- **Builder / Technical Leader** — emphasize greenfield builds, architecture, hands-on depth, technical decision-making
- **Enterprise / Strategic Leader** — emphasize organizational scale, budget, team size, stakeholder management, governance
- **Product / Digital Leader** — emphasize revenue impact, user growth, product thinking, digital marketing
- **Transformation Leader** — emphasize change management, modernization, crisis turnaround, culture building
- **Startup / CTO** — emphasize scrappiness, full-stack ownership, speed, founder mentality
- **Consulting / Practice Leader** — emphasize client delivery, pre-sales, multi-client management, practice growth

Hybrid frames are common — blend as needed based on what the JD is really asking for.

### Step 3: Write the tailored CV

Write a markdown CV with these sections:

**Header:**
- Name (from encyclopedia)
- Title line — tailored to the role persona (use a truthful functional title, not the JD's exact title if it doesn't match the user's actual title)
- Subtitle — 3-5 keywords that mirror the JD's priorities
- Location and contact info

**Summary:**
- 3-5 sentences in the user's voice
- Lead with what matters most to THIS role
- Include concrete proof points (numbers, scale, outcomes)

**Experience:**
- All relevant roles from the encyclopedia
- Lead bullets should directly mirror JD requirements
- Detailed for relevant roles, compressed for less relevant ones
- Side projects: include if they strengthen the narrative

**Technical Competencies:**
- Table format: Area | Detail
- Only claim what's true per the Technology Skills Truth Map in the encyclopedia
- Order rows by relevance to this JD (most relevant first)

**Education and Languages:**
- As recorded in encyclopedia

### Step 4: Representation rules

- Never fabricate experience or skills
- Leave out anything the encyclopedia marks `[UNVERIFIED]` or records in two contradictory ways until the user resolves it; a missing metric is never permission to invent a number
- Frame oversight as oversight, not hands-on expertise
- Early career roles can be compressed or omitted if irrelevant
- Strategic representation is OK — emphasize what's relevant, compress what isn't
- Education: state what was studied and where, without specifying completion status

### Step 5: Save markdown

Save to `tailored-cvs/{Name}-cv-{company}-{role-short}.md` using the user's name from the encyclopedia. Create the folder if it is missing, keep path separators and reserved characters out of the name, and use the same base name for the Markdown, the HTML and the PDF. If files with that name belong to a different posting, add the job id or the date to the new name instead of overwriting them.

### Step 6: Generate styled HTML

Create a styled HTML version with inline CSS optimized for printing. Use this base style:

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Curriculum Vitae</title>
<style>
  body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 11px; line-height: 1.45; color: #222; max-width: 800px; margin: 0 auto; padding: 20px 40px; }
  h1 { font-size: 22px; margin-bottom: 2px; color: #111; }
  h2 { font-size: 14px; color: #333; border-bottom: 1px solid #ccc; padding-bottom: 3px; margin-top: 16px; margin-bottom: 8px; }
  h3 { font-size: 12px; color: #222; margin-top: 12px; margin-bottom: 4px; }
  p { margin: 4px 0; }
  ul { margin: 4px 0 8px 0; padding-left: 18px; }
  li { margin-bottom: 3px; }
  li ul { margin-top: 2px; margin-bottom: 2px; }
  li ul li { margin-bottom: 1px; }
  hr { border: none; border-top: 1px solid #ddd; margin: 10px 0; }
  table { width: 100%; border-collapse: collapse; font-size: 10.5px; margin-top: 4px; }
  th { text-align: left; background: #f5f5f5; padding: 4px 8px; border: 1px solid #ddd; font-size: 10.5px; }
  td { padding: 4px 8px; border: 1px solid #ddd; vertical-align: top; }
  a { color: #1a5276; text-decoration: none; }
  strong { color: #111; }
  @media print { body { padding: 10px 20px; } }
</style>
</head>
<body>
<!-- CV content here, using HTML entities for special characters -->
</body>
</html>
```

Convert the markdown CV to HTML manually (write the HTML directly, with no converter tool, for control over formatting). Escape the text and attribute values, keep the page static (no external scripts, fonts or trackers), and reproduce the Markdown content exactly. Save to `tailored-cvs/{Name}-cv-{company}-{role-short}-styled.html`.

### Step 7: Generate PDF

Attempt PDF generation in this order:

1. **Print the styled HTML with a browser that is already on the machine (platform-dependent):**
   - **Windows:** `msedge --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="{output}" "file:///{input-html}"`
   - **Mac:** `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="{output}" "file:///{input-html}"`
   - **Linux:** `google-chrome --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="{output}" "file:///{input-html}"` or `chromium --headless ...`

2. **If the `md-to-pdf` tool is already installed** (the command `md-to-pdf` answers), it can convert the Markdown file instead: `md-to-pdf "tailored-cvs/{Name}-cv-{company}-{role-short}.md"`. Use it only when it is already there. Never fetch a tool to make the PDF.

3. **Fallback:** If all automated methods fail, tell the user: "PDF generation failed. Open the HTML file in your browser and press Ctrl+P / Cmd+P to save as PDF. The HTML is styled for clean printing."

For the browser route, pass the HTML as an absolute `file:///` address and the output as an absolute path, and add `--user-data-dir=<a temporary folder>` so the run does not touch the user's open browser session. Follow the host's approval and sandbox rules for running local programs, and do not install anything new without the user's agreement.

Save PDF to `tailored-cvs/{Name}-cv-{company}-{role-short}.pdf`.

**Report a PDF only after checking it.** Verify that the file exists, was created or updated by this run and is not empty; a PDF left over from an earlier run does not count. If no method worked, say so plainly, deliver the Markdown and the styled HTML with the print instructions, and do not claim that a PDF exists.

### Step 8: Present for review

Show the user the CV and highlight:
- What frame you chose and why
- What you emphasized vs. compressed
- What you omitted and why
- Any trade-offs or choices they might want to adjust

Ask if they want to make changes. Iterate until they're satisfied.

### Step 9: Update the pipeline and the JD log

1. If `pipeline.md` exists (see the `/pipeline` skill), write the PDF's file name (the styled HTML's, if no PDF could be made: only ever a file that exists) into the **Tailored CV** cell of the role's Queue row and set `Recommendation` to "Apply" (plus anything to state or ask on the form, such as the salary-field guidance from the analysis). A file name in that cell means "ready to send".
2. Tell the user plainly: **send it soon.** Postings often close within days of being found, and a finished CV that waits a week is frequently a CV for a closed role. If the posting is more than a few days old, suggest checking it is still open first (`/hunt` check open, or simply opening the link).
3. Applying is the user's act. If they want help with the form, `/apply` fills it with them in their own browser (it needs a browser-control tool; the user still gives consent and submits) and writes down every answer. When the user reports that they applied, record it with `/pipeline` ("X applied"): the date, the channel, this CV file, the form answers and any figure stated. From that moment the CV file is frozen: never edit a CV that has been sent; corrections go into new documents.
4. If there is no `pipeline.md`, ask: "Would you like me to mark this role as 'Applied' in the JD log?" If yes, update the corresponding row in `jd-log.md`.

Writing a CV is not applying. Never change an Applied status or a note in `jd-log.md` on your own: only when the user says they applied or asks for the change, and then leave every other row as it is.
