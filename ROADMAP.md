# AI Career Coach — Roadmap

## Phase 1: Core Plugin (MVP)

- [x] Project structure and folders
- [x] `/setup` — onboarding wizard (creates workspace, CLAUDE.md, encyclopedia interview)
- [x] `/dimensions` — define/refine scoring criteria
- [x] `/jd` — analyze job descriptions (parse, score, gap interview, log)
- [x] `/cv` — tailored CV generation (markdown, styled HTML, PDF)
- [x] `/add-to-encyclopedia` — import/add career content
- [x] CLAUDE.md template with behavioral instructions (interactive questions, table scoring)
- [x] JD log tracking (`jd-log.md`)
- [x] Cross-platform PDF generation (npx md-to-pdf → browser headless → manual fallback)
- [x] `.claude/settings.json` with permission allowlist
- [x] `.claude-plugin/plugin.json` — plugin metadata with schema, validated
- [x] Plugin directory structure (`skills/` at root with YAML frontmatter)
- [x] Root `SKILL.md` with plugin overview
- [x] README.md
- [x] MIT License
- [x] ROADMAP.md
- [x] Git repo initialized
- [x] Published to GitHub (`max-favilli/ai-career-coach`)

## Phase 2: Testing & Polish

- [ ] Test `/setup` end-to-end in a fresh workspace
- [ ] Test `/add-to-encyclopedia` with existing encyclopedia import
- [ ] Test `/jd` → `/cv` full workflow
- [ ] Test PDF generation on Windows
- [ ] Test PDF generation on Mac
- [ ] Test PDF generation on Linux
- [ ] Test `/dimensions` create and refine flows
- [ ] Edge case: `/jd` without encyclopedia → clear error message
- [ ] Edge case: `/cv` without JD analysis → clear error message
- [ ] Edge case: `/setup` run twice → graceful handling
- [ ] Review all skill instructions for clarity and completeness

## Phase 3: Enhancements

- [x] `/cover-letter` — generate tailored cover letter based on JD analysis
- [x] `/jd` company research — quick web search before scoring for better context
- [x] Scoring anchors — calibration rules to prevent over-optimistic scoring (default to 5)
- [x] `/status` — delivered as the overview of `/pipeline` (v1.1.0)
- [x] `/jd` auto-detect duplicate JDs — the repeat check now gates every analysis (v1.1.0)
- [ ] `/cv` support multiple CV styles/templates
- [x] Outcome tracking — the Live and Closed tables of `pipeline.md` (v1.1.0)
- [ ] Encyclopedia: technology skills auto-suggest from parsed CVs
- [ ] Dimensions: pre-built dimension sets for common profiles (engineer, director, product manager)
- [x] `marketplace.json` for self-hosted marketplace distribution (`.claude-plugin/marketplace.json`)

## Phase 3b: Job hunt, pipeline and interview prep (v1.1.0)

- [x] `scraper/job_hunter.py` — daily discovery: sources, dedupe, rule filters, model screening, digest; nothing personal in the code
- [x] Career-site sources: Greenhouse, Lever, Ashby, Workable public job-board APIs (default)
- [x] LinkedIn source as an explicit opt-in with a terms-of-service warning
- [x] `/hunt` — setup interview (titles, locations, languages, floors, sources, screening model and cost cap, schedule), run, tune, status, check open
- [x] `/brief` — morning briefing: repeat check, Inbox triage, stale-CV and closed-posting flags
- [x] `/pipeline` — one `pipeline.md` with Queue, Live and Closed tables; "X applied", "pass X", "closed X"
- [x] `/jd` batch mode — several postings in parallel, gap interview deferred, open questions asked afterwards
- [x] `/jd` reads postings the hunt already saved; `/cv` and `/screen` write to the pipeline
- [x] `--check-open` — are the postings in the queue still open?
- [x] `--dry-run` and unit tests for the hunt script (`python -X utf8 -m unittest discover -s scraper/tests`)
- [x] `/prep` — interview preparation written for speaking, and the record of each call
- [x] `/rehearse` — mock interview with measured feedback
- [ ] Test `/hunt` setup end-to-end in a fresh workspace on Windows, macOS and Linux (scheduler entries)
- [ ] Test `/prep` and `/rehearse` with a first-time user

## Phase 3c: Next for the hunt

- [ ] More career-site sources (SmartRecruiters, Teamtailor, Personio, Workday where a public feed exists)
- [ ] Discover a company's board automatically from its careers URL
- [ ] Apply-delay warnings in `/brief` driven by `--check-open` history
- [ ] Optional read-only mailbox reconciliation: close rows on rejections, surface invitations
- [ ] Weekly summary: funnel numbers (found, screened, analysed, applied, interviews) and what the filters are costing

## Phase 4: Community & Distribution

- [x] Submit to official Claude Code marketplace (Anthropic review) — submitted 2026-06-05, awaiting review
- [x] Write a blog post about the approach
- [x] Marketing plan with Reddit/HN calendar (kept outside the repository)
- [x] r/ClaudeAI post
- [ ] Hacker News Show HN post
- [ ] r/ExperiencedDevs post
- [ ] r/jobsearch post
- [ ] r/resumes post
- [ ] r/careerguidance post
- [ ] r/ChatGPTCoding post
- [ ] Add screenshots/examples to README
- [ ] Gather community feedback
