---
name: ai-career-coach
description: "AI career coach that finds jobs for you, analyzes job descriptions, maintains your professional profile, conducts gap interviews, generates tailored CVs, tracks every application and prepares you for interviews. Start with /setup to onboard, then /hunt to find jobs, /jd to analyze them, /cv to tailor a CV and /prep before the interview."
---

# AI Career Coach

Your long-term career positioning partner. This plugin helps you:

1. **Build a career encyclopedia** — a structured source of truth about your professional history (`/setup`)
2. **Define scoring dimensions** — customize how jobs are evaluated against your profile (`/dimensions`)
3. **Analyze job descriptions** — parse, score, get honest recommendations, and conduct gap interviews (`/jd`)
4. **Generate tailored CVs** — persona-based framing with markdown, HTML, and PDF output (`/cv`), and a short cover letter in your voice (`/cover-letter`)
5. **Grow your profile over time** — add new content from CVs, LinkedIn exports, or notes (`/add-to-encyclopedia`)
6. **Find jobs automatically** — a daily hunt over company career sites (and, opt-in, LinkedIn), filtered by your rules and screened against your profile (`/hunt`), with a morning briefing (`/brief`) and a quick manual pre-filter for links you find yourself (`/screen`)
7. **Never lose track** — one pipeline file with the decision queue, live applications and exactly what each company received (`/pipeline`)
8. **Fill the application form together** — in your own browser, from your encyclopedia, with every value shown for review; you give consent and click Submit (`/apply`, needs a browser-control tool such as Claude in Chrome)
9. **Prepare to speak, not just to answer** — an interview preparation document built for saying out loud, a record of every call (`/prep`), and a mock interview with measured feedback (`/rehearse`)

The plugin never submits an application and never contacts anyone: those are always your own acts.

## Getting Started

Open a dedicated career workspace and ask to set up the career coach: `/setup` creates your workspace and builds your career encyclopedia through an interactive interview. In Claude Code, invoke `/ai-career-coach:setup`; in Codex, invoke `$ai-career-coach:setup`. The same skills support both hosts and natural-language requests.

Setup writes its guidance to `CLAUDE.md` for Claude Code or `AGENTS.md` for Codex, inside a marked block, preserving existing instructions. Career files belong to the user's workspace, never the installed plugin directory. Read the relevant skill under `skills/` for its workflow.

One part differs between hosts: the screening step of the automated hunt is run by the hunt script through the Claude Code CLI. Without that CLI (a Codex-only setup), the hunt runs with screening off; see `skills/hunt/SKILL.md`.
