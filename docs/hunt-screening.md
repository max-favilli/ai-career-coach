# Screening providers for the automated hunt

Fresh `/hunt` setup saves the host running the skill as `screen_provider`: `codex` in Codex, `claude` in Claude Code. The operating system's scheduled task reads that saved choice. It does not need an open assistant session, and it does not guess from installed executables or environment variables.

An existing config without `screen_provider` keeps Claude. Opening a workspace in another host does not change it. To switch deliberately, edit `screen_provider` in `scraper/hunt-config.json`, check that `screen_model` is valid for that provider, and run `--dry-run` before screening.

## Setup and upgrades

The skill copies `job_hunter.py`, `screening.py`, `linkedin_jd_scraper.py`, `sources/` and `hunt-config.example.json` into the career workspace's `scraper/` folder. Refresh these code files together when upgrading, after checking for local edits. Preserve `hunt-config.json`, `hunt/`, digests and career files.

For a **new** config, setup uses one of:

```bash
python -X utf8 scraper/job_hunter.py --init-config --host codex
python -X utf8 scraper/job_hunter.py --init-config --host claude
```

This publishes a complete config only if none exists; it leaves screening off and sources empty until the setup interview fills them in. Repeating it preserves an existing file byte for byte, including legacy configurations. `--host` is a setup argument, not a per-run override. Initialization uses a same-directory hard link for exclusive publication, so it requires a filesystem that supports hard links (such as APFS, ext4 or NTFS).

The selected CLI must be installed and authenticated as the user running the schedule. Run its login flow interactively before scheduling. `--dry-run` shows provider, executable path, model and screening status without making model or network calls; it does not test authentication. Set an absolute `codex_path` or `claude_path` if a scheduler's short `PATH` cannot find it.

The Codex adapter targets the command options verified with **Codex CLI 0.174.0**: `exec`, `--ignore-user-config`, `--ephemeral`, `--output-schema`, `--output-last-message`, `--json` and the disabled feature switches in `scraper/screening.py`. An older CLI may reject them; upgrade the CLI instead of removing the restrictions. Unsupported flags leave candidates unscreened, with no automatic provider fallback. Claude retains its existing `-p --output-format json --max-turns 1 --tools ""` invocation.

## Configuration

| Key | Default when missing | Meaning |
|---|---|---|
| `screen_provider` | `"claude"` | Persisted CLI choice; fresh setup writes its actual host |
| `screen_model` | `""` | Explicit model name, or the selected CLI's default |
| `claude_path`, `codex_path` | `""` | Optional absolute executable path; otherwise search `PATH` |
| `screen_enabled` | `false` | Screen during scheduled runs; `--screen` and `--no-screen` override it for one run |
| `screen_batch_size` | `12` | Maximum postings per model call |
| `screen_max_prompt_chars` | `100000` | Maximum full prompt characters, including instructions, profile and criteria; not a token estimate |
| `screen_timeout_seconds` | `900` | Timeout for one CLI invocation |
| `max_screen_per_run` | `40` | Maximum postings considered per run; `null` or `0` removes the cap |

Codex runs in a temporary directory, with user config ignored, project instructions and memories suppressed, read-only sandboxing, approvals disabled and shell, apps, plugins, hooks, browser, computer and image tools disabled. Authentication stays in the CLI's normal credential store. User-defined Codex model defaults, custom providers and MCP settings are not loaded; an empty `screen_model` uses the CLI's built-in default. Organization-managed policies still apply and may reject the invocation. No credentials are copied or passed in arguments.

The prompt is sent over stdin and includes the full saved posting. It tells the model to treat postings as untrusted data and to honor the candidate's hard criteria. Batches split on count or total prompt size. A single oversized posting remains unscreened for manual review; the script never truncates it into a potentially misleading match. The character budget does not guarantee that every provider/model context window will accept the input.

## Validation and recovery

Both adapters feed one validator. It accepts only `strong`, `look` or `skip`, with exactly one answer per requested string id, a nonempty summary and a list of string flags. Missing, duplicate or malformed answers stay unscreened. Unknown ids never enter the queue. Codex also requires a completed event stream and the schema-constrained output file.

A missing CLI, expired login, timeout or failed response leaves candidates saved and unscreened. An invocation failure stops further batches in that run to avoid repeated failed calls. After correcting the cause, run:

```bash
python -X utf8 scraper/job_hunter.py --screen-only
```

There is no automatic retry loop or provider fallback. `--screen-only` keeps its existing seven-day backlog window. Older candidates need manual review.

Validated results are atomically checkpointed after each batch in `scraper/hunt/screen-checkpoints.json`. Reuse requires the same posting, profile, criteria, prompt, provider and configured model. A change to any of these triggers a new call. Corrupt checkpoints are ignored. Checkpoints contain verdicts and input fingerprints, not raw CLI responses or another profile copy. Deleting this file is safe but forfeits reuse.

A candidate is marked screened only after digest and queue writes succeed. Recovery can therefore materialize a completed batch without another model call; queue ids remain deduplicated. A crash after a model response but before its checkpoint is saved can still repeat that call. Digest and screening-log run entries can repeat after interrupted output writes. The existing hunt lock prevents two normal runs from writing at once.

## Usage and cost

Claude's reported dollar cost is retained when available. Codex token counts appear in the run log, but its CLI does not provide a dollar price here: the digest says **model cost unavailable**. Unknown cost is never treated as zero. Checkpoint reuse makes no new model call; the displayed cost covers new calls in the current run, not the historical cost of cached results. The posting cap and prompt bounds limit volume; they are not a guaranteed spending budget.

The adapters do not write raw CLI stdout, stderr or profile prompts to hunt logs. Provider errors use operational messages without echoing candidate data. The CLI and provider have their own account policies and diagnostics; see [Privacy](../PRIVACY.md).

## Verification

The offline suite uses synthetic career data and mocked CLI responses. It checks host persistence, legacy compatibility, adapter commands and parsers, failure handling, full-text batching, checkpoint invalidation and recovery. No provider credentials or personal workspaces are required:

```bash
python scripts/validate_plugin.py
python -m unittest discover -s tests
python -X utf8 -m unittest discover -s scraper/tests
```

For a live integration check, use a temporary workspace with an invented profile and job posting, no source boards, and the selected CLI already logged in. Confirm one valid verdict, token/cost reporting and a second run with checkpoint reuse. Do not install a schedule or use real career data for this smoke test. CLI behavior follows [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive/) and its [configuration reference](https://developers.openai.com/codex/config-reference/); verify against the installed CLI when changing flags.
