# Codex verification for 1.2.0

Checked on macOS on 2026-12-16 with Python 3.12, Codex CLI 0.174.0 and Claude Code 2.1.143. The starting point was the port in PR #3 (`ff048b4`), which already includes upstream `main` (`52fec44`). Max's twelve skills, numeric weights, descriptions, pipeline workflow and PDF conversion order are retained.

## Installation and discovery

Use a temporary Codex configuration and a separate empty career workspace so the check does not alter a real installation. In bash or zsh, from the plugin checkout:

```bash
codex_test_home="$(mktemp -d)"
career_test_workspace="$(mktemp -d)"
env CODEX_HOME="$codex_test_home" codex plugin marketplace add "$PWD" --json
env CODEX_HOME="$codex_test_home" codex plugin add ai-career-coach@ai-career-coach-marketplace --json
env CODEX_HOME="$codex_test_home" codex plugin marketplace list --json
env CODEX_HOME="$codex_test_home" codex plugin list --json
```

All four commands succeeded. Codex accepted the existing `.claude-plugin/marketplace.json`, selected `.codex-plugin/plugin.json`, and enabled version 1.2.0. No second marketplace or duplicated skills directory is needed. Repeating `codex plugin add` also refreshed edited files at the same version in a temporary source copy.

To inspect discovery without making a model call, start `env CODEX_HOME="$codex_test_home" codex app-server --stdio`. Send newline-delimited JSON: wait for the `initialize` response, send the `initialized` notification (which has no response), then send `skills/list` and wait for its response:

```json
{"id":1,"method":"initialize","params":{"clientInfo":{"name":"career_coach_verification","version":"1.0"},"capabilities":{"experimentalApi":true}}}
{"method":"initialized"}
{"id":2,"method":"skills/list","params":{"cwds":["<absolute-career-test-workspace>"],"forceReload":true}}
```

Replace the placeholder with `career_test_workspace`. The response contained zero discovery errors and exactly twelve enabled skills with `pluginId` equal to `ai-career-coach@ai-career-coach-marketplace`:

`setup`, `dimensions`, `screen`, `jd`, `cv`, `cover-letter`, `add-to-encyclopedia`, `hunt`, `brief`, `pipeline`, `prep`, `rehearse`.

Each skill had a namespaced name such as `ai-career-coach:hunt` and nonempty `displayName`, `shortDescription` and `defaultPrompt`. The prompts use `$ai-career-coach:skill-name`. This checks how Codex loads the package; it does not exercise a model's response to a prompt.

## Port review questions

**Does the installed scraper stay at `../../scraper/` relative to a skill directory?** Yes. For `hunt`, `jd` and `screen`, the installed paths returned by `skills/list` resolved to the bundled scraper directory. Both Python scripts, the `sources/` directory and `hunt-config.example.json` were present. Both scripts' `--help` commands succeeded from the separate career workspace. File-search fallbacks also allow tools such as `rg --files` where Glob is unavailable.

**Can the question instructions name both hosts?** The skills retain `AskUserQuestion` for Claude Code and use Codex's input tool only when it is available in the current mode. They defer to that tool's option limits and otherwise ask in chat. For example, a tool that accepts only two or three options must not receive four. Free text remains possible without requiring a literal "Other" option. These instructions were reviewed against the active tool schema; a complete interactive coaching session has not been run as part of this check.

**Can the old `.claude/settings.json` allowances stay removed?** Yes. They only pre-approved `npx md-to-pdf` and `npx marked` inside a repository clone; the latter is no longer used by the CV skill. PDF conversion follows the host's execution and approval rules. Users can approve the converter through their own host settings. The documented conversion order is unchanged, and a PDF is reported only after verifying the output file.

## Original packaging check: hunt in a Codex-only workspace

Copied the scripts, sources and example configuration from the installed plugin into a separate temporary workspace, as `/hunt` instructs. Added a synthetic profile and screening criteria, kept LinkedIn and screening disabled, and used no company boards. With `claude` absent from the child process's `PATH`, this command passed:

```bash
python -B -X utf8 scraper/job_hunter.py --dry-run --no-screen
```

It reported `profile: ok`, `criteria: ok`, `claude: NOT FOUND` and `screening without a flag: off`. A before/after comparison confirmed that it changed no files. The dry run makes no network requests or model calls. That packaging-only revision required the Claude Code CLI for automated screening. The later provider implementation is documented in [Hunt screening](hunt-screening.md); this paragraph records the earlier check, not the current limitation.

## Other checks and limits

- `python scripts/validate_plugin.py`: passed, twelve shared skills.
- `python -m unittest discover -s tests -v`: 18 passed, including the symlink escape check on macOS.
- `python -X utf8 -m unittest discover -s scraper/tests`: 105 passed.
- Claude Code native validation: both plugin and marketplace manifests passed.
- CI runs the validator and both test suites on Ubuntu, macOS and Windows. Windows may skip the symlink check only when the operating system reports missing symlink privileges.

No live job retrieval, real career data, model calls, scheduler installation or PDF generation was used. Full interactive coaching, real retrieval and PDF rendering on each platform remain manual smoke tests in `CONTRIBUTING.md`.

## Screening provider feature — 2026-12-20

Checked the provider implementation on macOS with Python 3.12.1, Codex CLI 0.174.0 and Claude Code 2.1.143:

- Package validator and both native Claude manifest validators passed.
- 18 package tests and 126 scraper tests passed (144 total), using synthetic data and mocked CLI responses. Coverage includes legacy configuration, both adapter contracts, malformed answers, timeouts, missing executables, full-input budgets, interrupted batches and recovery after output writes without duplicate queue rows.
- Copied the documented bundle into a temporary workspace. Fresh Codex initialization saved `codex`; initialization from Claude preserved the file byte for byte. The dry run found the synthetic profile/criteria and made no model call.
- A live synthetic Codex batch returned a validated verdict and token usage with unknown dollar cost. Repeating the same batch reused its checkpoint without another provider call.
- Live Claude screening returned CLI exit 1 and an error result under the local authenticated account. Its unchanged command arguments and response/error handling pass the mocked tests; successful live Claude screening is **not verified** by this check.

No real career profile, job retrieval, application, scheduler installation or user-workspace migration was used. Linux and Windows behavior is covered by the repository's CI matrix, not by these local smoke tests. Full interactive setup in both hosts remains a manual check. See [Hunt screening](hunt-screening.md) for CLI requirements and recovery limits.
