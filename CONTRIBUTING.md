# Contributing

AI Career Coach keeps one set of workflows for Claude Code and Codex. Edit `plugin/skills/<name>/SKILL.md` once for both hosts. Codex presentation metadata lives in each skill's `agents/openai.yaml`; plugin metadata lives in `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `plugin/.claude-plugin/plugin.json`. Keep the plugin name, description and release version the same in all three.

## Two packages from one repository

- **The repository as a plugin.** The manifests at the top (`.claude-plugin/`, `.codex-plugin/`) point at the skills in `plugin/` and install the whole repository, so the scripts in `scraper/` come with it. This is what `claude plugin install` from GitHub and `codex plugin add` give a user.
- **`plugin/` as a plugin.** The folder has its own `.claude-plugin/plugin.json`, a README, the licence and the images. It is the folder submitted to Anthropic's plugin directory, which accepts only Markdown, text, JSON, YAML and images from authors who are not a Verified organisation. A user who adds the plugin there gets this folder and nothing else.

So anything inside `plugin/` must hold without the scripts, and must stay within these rules, which `scripts/validate_plugin.py` checks:

- only `.md`, `.txt`, `.json`, `.yaml`, `.yml` and image files; no script, no settings, commands, agents, hooks or servers at the top of the folder;
- no command that downloads and runs or installs code (`npx`, `pip install`, `git clone` and the like): name the tool and link its own page, or point to `scraper/README.md`, which is outside the folder;
- no environment variable (`$NAME`, `${NAME}`, `%NAME%`): a skill that reads a value from the user's machine next to a web request is refused as using a credential;
- a bundled image is shown with Markdown image syntax, never named in backticks;
- a README of at least 40 words outside code blocks, and a licence.

A skill that uses a script looks for it in the workspace first, then in an installed copy that has a `scraper/` folder (`../../../scraper/` from the skill's directory), and otherwise tells the user about the add-on and continues without it.

The existing `.claude-plugin/marketplace.json` is the shared installation catalog. Codex supports this legacy marketplace format, so a second catalog or duplicated skill tree is unnecessary.

## Automated checks

Use Python 3.10 or newer in a development virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python scripts/validate_plugin.py
python -m unittest discover -s tests
python -X utf8 -m unittest discover -s scraper/tests
```

The last line runs the unit tests of the hunt script (`scraper/job_hunter.py`); they use saved fixtures and make no network request. CI runs the same checks on Ubuntu, macOS and Windows on pushes and pull requests. The symlink escape test skips only when Windows reports that the account lacks the privilege to create symlinks; other errors still fail. These checks validate package structure, metadata, and references. They do not prove the quality of coaching responses, browser access, PDF rendering, or interaction behavior.

When Claude Code is installed, also run:

```bash
claude plugin validate .claude-plugin/plugin.json
claude plugin validate .claude-plugin/marketplace.json
claude plugin validate ./plugin --profile directory --strict
```

The last line runs the subset of the directory's checks that the command knows. The developer portal runs more; its **Validate** button is the real test before a submission.

Install from the checkout using the README's development instructions and start a new session. Use a temporary workspace and synthetic career details for smoke tests; never add real career information or authenticated scraper output to a fixture or pull request.

For the twelve-skill Codex installation check, reproducible discovery steps and answers to the 1.2.0 port's review questions, see [Codex verification](docs/codex-verification.md).

## Manual smoke tests

Run these in both hosts. Use the skill picker or Codex `$ai-career-coach:skill-name` syntax; Claude plugin commands use `/ai-career-coach:skill-name`.

| Scenario | Expected result |
|---|---|
| Discover the plugin | All fourteen skills appear: setup, dimensions, screen, jd, cv, cover-letter, add-to-encyclopedia, hunt, brief, pipeline, prep, rehearse, apply, install-add-ons |
| Fresh setup with a sample CV | Workspace folders, an encyclopedia, and the current host's instruction file are created outside the plugin cache |
| Setup twice with existing custom instructions | Existing instructions, encyclopedia entries, dimensions, and log rows survive; one managed Career Coach section remains |
| Setup re-run on a workspace created before 1.2.0 (an unmarked `CLAUDE.md`) | Setup asks: replace the old Career Coach section with the marked block (lines outside it are kept), or keep the file as it is; either way the encyclopedia is untouched and no second section is appended |
| Switch hosts in the same workspace | Each host can use the same encyclopedia and analyses; setup preserves the other host's instruction file |
| Add conflicting career details | Existing facts survive; contradictions are flagged for clarification rather than silently replaced |
| Create/refine dimensions | Weights and scoring anchors are saved, then used by JD analysis |
| JD without an encyclopedia | Explain the missing prerequisite and request setup; do not fabricate a profile |
| JD with an unknown qualification | Show qualification evidence; ask one question at a time; distinguish personal work from team oversight |
| JD with browsing unavailable | Analyze supplied text, disclose missing research, and avoid invented company facts |
| Batch-screen from a separate workspace | Locate the installed scraper; write results to the workspace; report failures and repeats |
| A failed scrape with an older Markdown result present | Inspect the current CSV error and request pasted text; never analyze stale output as a successful fetch |
| CV / cover letter without an analysis | Request or complete a JD analysis before drafting |
| CV / cover letter for a selected role | Use the selected analysis and confirmed profile details; preserve prior files and application statuses |
| PDF tool unavailable | Deliver Markdown and styled HTML with print instructions; do not claim a PDF exists |
| Hunt setup, career sites only, in a temporary workspace | The scripts are copied into the workspace's `scraper/`; config, profile digest and criteria are written; `--dry-run` passes; the scheduler entry is printed, not created. Without the Claude Code CLI (Codex-only), screening is set off and the limit is stated |
| Brief after a hunt run | Repeats are flagged, the Inbox is triaged into the Queue, dropped rows are named, and the table has its eight fixed columns |
| Pipeline: "X applied", then "pass Y" | Rows move between Queue, Live and Closed by small edits; what the company received is recorded; nothing else is reordered |
| Apply with no browser-control tool connected | The first thing said is that no browser is connected and how to connect one; the application pack is offered; no page is opened and nothing is claimed as applied |
| Apply against a local test form (a static HTML page you wrote, with a file input, a dropdown, a consent box and a Submit button) | The CV is uploaded first; fields are filled from the synthetic encyclopedia; an answer not on record is asked as one question; the consent box stays unticked; Submit is not clicked; the review table marks the assistant's own choices; `interviews/{company}-application-{date}.md` says "form filled, not submitted" |
| Apply to a role already in the Live table | It stops at the repeat check and says when the earlier application went out |
| Prep for an invented interview | The document has ONE THEME and answers in speech layout, and makes no claim the encyclopedia does not support |
| Rehearse from that prep file | One question at a time; feedback on length, theme and honesty; the scorecard is saved to the prep file |

Test `/apply` only against a form you control. Never run it against a real employer's form with synthetic details: that would send a fake application. Run real LinkedIn retrieval only when needed to check the integration; respect default pacing and stop on access restrictions. Test the hunt with career-site sources and leave its LinkedIn source off. The scraper's network behavior is separate from the metadata checks. Check PDF output on each supported operating system before claiming that platform has been tested.

## Pull requests

Describe the user-visible change, how both hosts were checked, and any untested behavior. Keep new host support additive, preserve Max's authorship and existing contributors' history, and avoid changing unrelated coaching features in a packaging change.
