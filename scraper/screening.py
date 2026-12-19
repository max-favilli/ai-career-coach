"""CLI screening adapters. No fetching, workspace writes, or provider fallback."""
import json
import math
import shutil
import subprocess
import tempfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

PROVIDERS = ("claude", "codex")
VERDICTS = {"strong", "look", "skip"}
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {"verdicts": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "properties": {
            "id": {"type": "string"},
            "verdict": {"type": "string", "enum": sorted(VERDICTS)},
            "line": {"type": "string"},
            "flags": {"type": "array", "items": {"type": "string"}},
        }, "required": ["id", "verdict", "line", "flags"],
    }}}, "required": ["verdicts"],
}


class ScreeningError(RuntimeError):
    """Safe operational message; never include CLI output containing profile text."""


@dataclass
class BatchResult:
    verdicts: list
    cost_usd: float = None
    usage: dict = field(default_factory=dict)


def provider(cfg):
    name = cfg.get("screen_provider", "claude")
    if name not in PROVIDERS:
        raise ValueError("screen_provider must be 'claude' or 'codex'")
    return name


def validate_config(cfg):
    provider(cfg)
    for key, default in (("screen_timeout_seconds", 900), ("screen_batch_size", 12),
                         ("screen_max_prompt_chars", 100000)):
        value = cfg.get(key, default)
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{key} must be a positive integer")
    for key in ("screen_model", "claude_path", "codex_path"):
        if not isinstance(cfg.get(key, ""), str):
            raise ValueError(f"{key} must be a string")


def executable(cfg):
    name = provider(cfg)
    return cfg.get(name + "_path") or shutil.which(name)


def _call(cmd, prompt, cfg, cwd):
    try:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True,
                           encoding="utf-8", cwd=cwd,
                           timeout=cfg.get("screen_timeout_seconds", 900))
    except FileNotFoundError as e:
        raise ScreeningError(f"{provider(cfg)} CLI not found; configure {provider(cfg)}_path") from e
    except subprocess.TimeoutExpired as e:
        raise ScreeningError(f"{provider(cfg)} screening timed out; candidates remain unscreened") from e
    except OSError as e:
        raise ScreeningError(f"Cannot start {provider(cfg)} CLI; check its path and permissions") from e
    if r.returncode:
        raise ScreeningError(f"{provider(cfg)} exited {r.returncode}; check CLI login, model and supported flags")
    return r.stdout


def _json(text):
    text = text.strip()
    if text.startswith("```json\n") and text.endswith("```"):
        text = text[8:-3].strip()
    elif text.startswith("```\n") and text.endswith("```"):
        text = text[4:-3].strip()
    try:
        return json.loads(text)
    except (ValueError, TypeError) as e:
        raise ScreeningError("Model returned invalid JSON; candidates remain unscreened") from e


def _cost(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if math.isfinite(value) and value >= 0 else None


def run_claude(prompt, cfg, cwd):
    cmd = [executable(cfg) or "claude", "-p", "--output-format", "json",
           "--max-turns", "1", "--tools", ""]
    if cfg.get("screen_model"):
        cmd += ["--model", cfg["screen_model"]]
    payload = _json(_call(cmd, prompt, cfg, cwd))
    if not isinstance(payload, dict) or payload.get("is_error"):
        raise ScreeningError("Claude returned no successful screening result")
    result = payload.get("result")
    if not isinstance(result, str):
        raise ScreeningError("Claude returned no screening text")
    arr = _json(result)
    if not isinstance(arr, list):
        raise ScreeningError("Claude screening result must be a JSON array")
    return BatchResult(arr, _cost(payload.get("total_cost_usd")))


def run_codex(prompt, cfg, cwd):
    # Do not inherit the career workspace's AGENTS.md, hooks, plugins or MCP servers.
    # Auth remains in the normal CLI credential store; never copy it into this directory.
    with tempfile.TemporaryDirectory(prefix="career-screen-") as temp:
        schema = Path(temp, "schema.json")
        output = Path(temp, "verdicts.json")
        schema.write_text(json.dumps(SCHEMA), encoding="utf-8")
        cmd = [executable(cfg) or "codex", "exec", "--ignore-user-config", "--ephemeral",
               "--skip-git-repo-check", "--sandbox", "read-only", "--json",
               "--output-schema", str(schema), "--output-last-message", str(output),
               "-c", 'web_search="disabled"', "-c", 'approval_policy="never"',
               "-c", "project_doc_max_bytes=0", "-c", "memories.use_memories=false",
               "-c", "skills.include_instructions=false", "-c", "agents.enabled=false"]
        for feature in ("shell_tool", "unified_exec", "apps", "plugins", "hooks",
                        "browser_use", "computer_use", "image_generation"):
            cmd += ["--disable", feature]
        if cfg.get("screen_model"):
            cmd += ["--model", cfg["screen_model"]]
        cmd.append("-")
        text = _call(cmd, prompt, cfg, temp)
        usage = {}
        completed = False
        for line in text.splitlines():
            if not line.strip():
                continue
            event = _json(line)
            if not isinstance(event, dict):
                raise ScreeningError("Codex returned an invalid event stream")
            if event.get("type") in ("error", "turn.failed"):
                raise ScreeningError("Codex screening failed; candidates remain unscreened")
            if event.get("type") == "item.completed":
                item = event.get("item") or {}
                if not isinstance(item, dict):
                    raise ScreeningError("Codex returned an invalid item")
                if item.get("type") in ("command_execution", "mcp_tool_call", "web_search", "file_change"):
                    raise ScreeningError("Codex attempted a tool action during text-only screening")
            if event.get("type") == "turn.completed":
                completed = True
                tokens = event.get("usage") or {}
                if not isinstance(tokens, dict):
                    raise ScreeningError("Codex returned invalid usage metadata")
                for key, value in tokens.items():
                    if key.endswith("tokens") and type(value) is int and value >= 0:
                        usage[key] = value
        if not completed or not output.is_file():
            raise ScreeningError("Codex did not complete screening")
        envelope = _json(output.read_text(encoding="utf-8"))
        if not isinstance(envelope, dict) or set(envelope) != {"verdicts"} or not isinstance(envelope["verdicts"], list):
            raise ScreeningError("Codex returned an invalid verdict envelope")
        return BatchResult(envelope["verdicts"], None, usage)


def run_provider(prompt, cfg, cwd):
    validate_config(cfg)
    return {"claude": run_claude, "codex": run_codex}[provider(cfg)](prompt, cfg, cwd)


def validate_verdicts(rows, ids):
    """Keep valid answers; missing, duplicate and malformed answers stay unscreened."""
    if not isinstance(rows, list):
        raise ScreeningError("Screening result must be a list")
    counts = Counter(v.get("id") for v in rows if isinstance(v, dict) and isinstance(v.get("id"), str))
    by_id = {v["id"]: v for v in rows if isinstance(v, dict) and isinstance(v.get("id"), str)}
    result = {}
    for jid in ids:
        v = by_id.get(jid)
        reason = None
        if v is None:
            reason = "the model returned no verdict for this posting; run --screen-only to screen it"
        elif counts[jid] != 1:
            reason = "the model returned duplicate verdicts for this posting"
        elif not isinstance(v.get("verdict"), str) or v["verdict"] not in VERDICTS:
            reason = "the model returned an unsupported or missing verdict"
        elif (set(v) != {"id", "verdict", "line", "flags"} or
              not isinstance(v.get("line"), str) or not v["line"].strip() or
              not isinstance(v.get("flags"), list) or
              not all(isinstance(flag, str) for flag in v["flags"])):
            reason = "the model returned malformed verdict fields"
        result[jid] = ({"verdict": "unscreened", "line": reason, "flags": []} if reason else
                       {k: v[k] for k in ("verdict", "line", "flags")})
    return result
