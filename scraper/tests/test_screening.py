"""Synthetic provider and recovery checks; no subprocesses, network or real profiles."""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import job_hunter as jh
import screening as sc


def row(jid="1", **changes):
    return dict({"id": jid, "verdict": "look", "line": "Review the role", "flags": []}, **changes)


class Adapters(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="screen-adapter-test-")
        self.addCleanup(self.temp.cleanup)
        self.cfg = {"screen_provider": "codex", "codex_path": "/synthetic/codex", "screen_timeout_seconds": 30}

    def codex(self, events=None, output=None, missing_output=False):
        def run(cmd, **kwargs):
            self.assertEqual(kwargs["input"].splitlines()[0], "Synthetic prompt")
            self.assertNotEqual(kwargs["cwd"], self.temp.name)
            self.assertNotIn("Synthetic prompt", cmd, "profile goes over stdin, never argv")
            self.assertEqual(kwargs["timeout"], 30)
            self.assertEqual(cmd[:2], ["/synthetic/codex", "exec"])
            for flag in ("--ignore-user-config", "--ephemeral", "--skip-git-repo-check", "--json"):
                self.assertIn(flag, cmd)
            self.assertEqual(cmd[cmd.index("--sandbox") + 1], "read-only")
            self.assertIn('approval_policy="never"', cmd)
            self.assertIn('web_search="disabled"', cmd)
            self.assertIn("agents.enabled=false", cmd)
            self.assertIn("project_doc_max_bytes=0", cmd)
            self.assertIn("memories.use_memories=false", cmd)
            self.assertEqual(cmd[-1], "-")
            for feature in ("shell_tool", "unified_exec", "hooks", "apps", "plugins", "browser_use", "computer_use"):
                self.assertIn(["--disable", feature], [cmd[i:i + 2] for i in range(len(cmd) - 1)])
            schema = json.loads(Path(cmd[cmd.index("--output-schema") + 1]).read_text())
            self.assertEqual(schema["required"], ["verdicts"])
            if not missing_output:
                Path(cmd[cmd.index("--output-last-message") + 1]).write_text(
                    json.dumps(output if output is not None else {"verdicts": [row()]}), encoding="utf-8")
            data = events if events is not None else [{"type": "turn.completed", "usage": {
                "input_tokens": 30, "output_tokens": 10, "cached_input_tokens": 5}}]
            return subprocess.CompletedProcess(cmd, 0, "\n".join(json.dumps(e) for e in data), "")
        return patch.object(sc.subprocess, "run", side_effect=run)

    def test_codex_structured_output_usage_and_unknown_cost(self):
        with self.codex():
            result = sc.run_provider("Synthetic prompt", self.cfg, self.temp.name)
        self.assertEqual(result.verdicts, [row()])
        self.assertEqual(result.usage["input_tokens"], 30)
        self.assertIsNone(result.cost_usd, "token usage is not a dollar price")

    def test_codex_rejects_failure_or_missing_completion(self):
        for events in ([], [{"type": "turn.failed"}], [{"type": "error", "message": "PRIVATE"}],
                       [{"type": "item.completed", "item": {"type": "command_execution"}}],
                       [{"type": "turn.completed", "usage": "invalid"}]):
            with self.subTest(events=events), self.codex(events=events), self.assertRaises(sc.ScreeningError) as err:
                sc.run_provider("Synthetic prompt", self.cfg, self.temp.name)
            self.assertNotIn("PRIVATE", str(err.exception))

    def test_codex_requires_output_file_and_exact_envelope(self):
        for output in ([], {"verdicts": "bad"}, {"verdicts": [], "extra": True}):
            with self.subTest(output=output), self.codex(output=output), self.assertRaises(sc.ScreeningError):
                sc.run_provider("Synthetic prompt", self.cfg, self.temp.name)
        with self.codex(missing_output=True), self.assertRaises(sc.ScreeningError):
            sc.run_provider("Synthetic prompt", self.cfg, self.temp.name)

    def test_claude_preserves_cli_contract_and_cost(self):
        cfg = {"claude_path": "/synthetic/claude", "screen_model": "test-model"}
        payload = {"result": '```json\n' + json.dumps([row()]) + '\n```', "total_cost_usd": 0.02}
        with patch.object(sc.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, json.dumps(payload))) as call:
            result = sc.run_provider("Synthetic prompt", cfg, self.temp.name)
        self.assertEqual(result.verdicts, [row()])
        self.assertEqual(result.cost_usd, 0.02)
        self.assertEqual(call.call_args.args[0], ["/synthetic/claude", "-p", "--output-format", "json",
                                               "--max-turns", "1", "--tools", "", "--model", "test-model"])

    def test_claude_cost_missing_or_invalid_is_unknown(self):
        for cost in (None, True, -1, "0", float("nan")):
            with self.subTest(cost=cost), patch.object(sc, "_call", return_value=json.dumps({
                    "result": json.dumps([row()]), "total_cost_usd": cost})):
                self.assertIsNone(sc.run_provider("Synthetic prompt", {}, self.temp.name).cost_usd)

    def test_claude_does_not_extract_json_from_unstructured_prose(self):
        for payload in ({"result": "Here you go: " + json.dumps([row()])},
                        {"result": "[]", "is_error": True}, {"result": {}}, []):
            with self.subTest(payload=payload), patch.object(sc, "_call", return_value=json.dumps(payload)), self.assertRaises(sc.ScreeningError):
                sc.run_provider("Synthetic prompt", {}, self.temp.name)

    def test_cli_errors_are_safe_and_never_switch_providers(self):
        errors = [FileNotFoundError("PRIVATE"), subprocess.TimeoutExpired("PRIVATE", 30), PermissionError("PRIVATE")]
        for error in errors:
            with self.subTest(error=type(error)), patch.object(sc.subprocess, "run", side_effect=error), patch.object(sc, "run_claude") as fallback:
                with self.assertRaises(sc.ScreeningError) as err:
                    sc.run_provider("PRIVATE", self.cfg, self.temp.name)
                self.assertNotIn("PRIVATE", str(err.exception))
                fallback.assert_not_called()
        with patch.object(sc.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "PRIVATE", "PRIVATE")):
            with self.assertRaises(sc.ScreeningError) as err:
                sc.run_provider("PRIVATE", self.cfg, self.temp.name)
            self.assertNotIn("PRIVATE", str(err.exception))

    def test_invalid_configuration_fails_before_process_start(self):
        for bad in ({"screen_provider": "other"}, {"screen_provider": None}, {"screen_timeout_seconds": 0},
                    {"screen_batch_size": True}, {"screen_max_prompt_chars": -5}, {"screen_model": []}):
            with self.subTest(bad=bad), patch.object(sc.subprocess, "run") as call:
                with self.assertRaises(ValueError):
                    sc.run_provider("Synthetic", bad, self.temp.name)
                call.assert_not_called()

    def test_missing_duplicate_unknown_and_malformed_ids(self):
        rows = [row("good"), row("duplicate"), row("duplicate"), row("unknown")]
        result = sc.validate_verdicts(rows, ["good", "duplicate", "missing"])
        self.assertEqual(result["good"]["verdict"], "look")
        self.assertNotIn("unknown", result)
        self.assertEqual(result["duplicate"]["verdict"], "unscreened")
        self.assertEqual(result["missing"]["verdict"], "unscreened")
        for bad in (row(verdict=[]), row(verdict="maybe"), row(line=None), row(line=" "), row(flags="x"),
                    row(flags=[1]), row(extra=True), {"id": "1"}, row(1), None):
            with self.subTest(bad=bad):
                self.assertEqual(sc.validate_verdicts([bad], ["1"])["1"]["verdict"], "unscreened")


class Recovery(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="hunt-recovery-test-")
        self.addCleanup(self.temp.cleanup)
        old_root, old_scraper = jh.ROOT, str(Path(jh.CONFIG_PATH).parent)
        self.addCleanup(jh.set_workspace, old_scraper, old_root)
        jh.set_workspace(str(Path(self.temp.name, "scraper")), self.temp.name)
        jh.wr(jh.PROFILE_PATH, "Synthetic operations manager")
        jh.wr(jh.CRITERIA_PATH, "Synthetic operations roles, remote only")
        self.logs = []
        log = patch.object(jh, "log", side_effect=self.logs.append)
        log.start()
        self.addCleanup(log.stop)
        self.cands = [{"job_id": str(i), "title": "Operations manager", "company": "Example",
                       "url": f"https://example.test/jobs/{i}", "description": "Invented role"} for i in range(3)]
        self.cfg = jh.apply_defaults({"screen_batch_size": 1})

    @staticmethod
    def model(prompt, cfg):
        ids = re.findall(r"(?m)^id: (\S+)$", prompt)
        return [row(jid) for jid in ids], 0.01

    def test_first_host_is_persisted_and_other_host_preserves_it(self):
        for host in sc.PROVIDERS:
            with self.subTest(host=host), contextlib.redirect_stdout(io.StringIO()):
                Path(jh.CONFIG_PATH).unlink(missing_ok=True)
                jh.init_config(host)
                before = Path(jh.CONFIG_PATH).read_bytes()
                self.assertEqual(jh.load_config()["screen_provider"], host)
                self.assertFalse(jh.load_config()["screen_enabled"])
                jh.init_config("claude" if host == "codex" else "codex")
                self.assertEqual(Path(jh.CONFIG_PATH).read_bytes(), before)

    def test_legacy_config_is_unchanged_and_stays_claude(self):
        original = '{"screen_enabled": true, "screen_model": "legacy-model", "custom": "keep"}\n'
        jh.wr(jh.CONFIG_PATH, original)
        with contextlib.redirect_stdout(io.StringIO()):
            jh.init_config("codex")
        self.assertEqual(jh.rd(jh.CONFIG_PATH), original)
        self.assertEqual(jh.load_config()["screen_provider"], "claude")

    def test_setup_cli_requires_host_and_cannot_override_a_run(self):
        for argv in (["--init-config"], ["--host", "codex"],
                     ["--init-config", "--host", "codex", "--screen"],
                     ["--init-config", "--host", "codex", "--force-unlock"]):
            with self.subTest(argv=argv), patch.object(sys, "argv", ["job_hunter.py", *argv]), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as err:
                    jh.main()
                self.assertEqual(err.exception.code, 2)
                self.assertFalse(Path(jh.CONFIG_PATH).exists())

    def test_initialization_race_never_replaces_an_existing_config(self):
        link = os.link
        def competing_writer(src, dest):
            Path(dest).write_text('{"screen_provider":"claude"}', encoding="utf-8")
            link(src, dest)
        with patch.object(os, "link", side_effect=competing_writer), contextlib.redirect_stdout(io.StringIO()):
            jh.init_config("codex")
        self.assertEqual(jh.load_config()["screen_provider"], "claude")
        self.assertEqual(list(Path(jh.CONFIG_PATH).parent.glob("*.tmp")), [])

    def test_interrupted_batch_resumes_only_unfinished_postings(self):
        with patch.object(jh, "run_provider", side_effect=[([row("0")], .01), KeyboardInterrupt()]):
            with self.assertRaises(KeyboardInterrupt):
                jh.screen(self.cands, self.cfg)
        with patch.object(jh, "run_provider", side_effect=self.model) as call:
            verdicts, cost = jh.screen(self.cands, self.cfg)
        self.assertEqual(call.call_count, 2)
        self.assertTrue(all(v["verdict"] == "look" for v in verdicts.values()))
        self.assertAlmostEqual(cost, .02)
        self.assertTrue(any("reused 1" in line for line in self.logs))

    def test_checkpoint_invalidated_by_source_profile_criteria_provider_or_model(self):
        for change in ("description", "profile", "criteria", "provider", "model"):
            with self.subTest(change=change):
                Path(jh.HUNT_DIR, "screen-checkpoints.json").unlink(missing_ok=True)
                cands, cfg = [dict(self.cands[0])], dict(self.cfg)
                with patch.object(jh, "run_provider", side_effect=self.model) as call:
                    jh.screen(cands, cfg)
                    jh.screen(cands, cfg)
                    self.assertEqual(call.call_count, 1)
                    if change == "description": cands[0]["description"] += " Changed"
                    elif change == "profile": jh.wr(jh.PROFILE_PATH, jh.rd(jh.PROFILE_PATH) + " Changed")
                    elif change == "criteria": jh.wr(jh.CRITERIA_PATH, jh.rd(jh.CRITERIA_PATH) + " Changed")
                    elif change == "provider": cfg["screen_provider"] = "codex"
                    else: cfg["screen_model"] = "another-model"
                    jh.screen(cands, cfg)
                    self.assertEqual(call.call_count, 2)

    def test_corrupt_checkpoint_is_recomputed(self):
        path = str(Path(jh.HUNT_DIR, "screen-checkpoints.json"))
        with patch.object(jh, "run_provider", side_effect=self.model) as call:
            for value in ("broken", "[]", '{"0":true}'):
                jh.wr(path, value)
                jh.screen(self.cands[:1], self.cfg)
            data = json.loads(jh.rd(path))
            data["0"]["result"] = ["bad"]
            jh.wr(path, json.dumps(data))
            jh.screen(self.cands[:1], self.cfg)
            self.assertEqual(call.call_count, 4)

    def test_input_budget_splits_batches_and_never_truncates(self):
        long = dict(self.cands[0], description="x" * 8000 + " IMPORTANT FINAL REQUIREMENT")
        limit = len(jh.build_prompt([long], self.cfg))
        cfg = dict(self.cfg, screen_batch_size=10, screen_max_prompt_chars=limit)
        with patch.object(jh, "run_provider", side_effect=self.model) as call:
            verdicts, _ = jh.screen([long, self.cands[1]], cfg)
        self.assertEqual(call.call_count, 2)
        self.assertIn("IMPORTANT FINAL REQUIREMENT", call.call_args_list[0].args[0])
        huge = dict(self.cands[2], description="x" * limit)
        with patch.object(jh, "run_provider") as call:
            verdicts, _ = jh.screen([huge], cfg)
            call.assert_not_called()
        self.assertEqual(verdicts["2"]["verdict"], "unscreened")
        self.assertIn("input-too-large", verdicts["2"]["flags"])

    def test_provider_failure_stops_remaining_calls_and_is_retryable(self):
        with patch.object(jh, "run_provider", side_effect=RuntimeError("PRIVATE")) as call:
            verdicts, cost = jh.screen(self.cands, self.cfg)
        self.assertEqual(call.call_count, 1)
        self.assertIsNone(cost)
        self.assertTrue(all(v["verdict"] == "unscreened" for v in verdicts.values()))
        self.assertNotIn("PRIVATE", json.dumps(verdicts) + str(self.logs))
        with patch.object(jh, "run_provider", side_effect=self.model) as call:
            jh.screen(self.cands, self.cfg)
        self.assertEqual(call.call_count, 3)

    def test_unknown_cost_survives_multiple_batches_and_digest(self):
        with patch.object(jh, "run_provider", side_effect=[([row("0")], None), ([row("1")], .01)]):
            verdicts, cost = jh.screen(self.cands[:2], self.cfg)
        self.assertIsNone(cost)
        day = "2026-01-15"
        jh.write_digest(day, "06:00", self.cands[:2], verdicts, {}, {}, cost)
        self.assertIn("model cost unavailable", jh.rd(str(Path(jh.DIGEST_DIR, day + ".md"))))

    def test_atomic_write_leaves_previous_file_intact_on_replace_failure(self):
        target = str(Path(self.temp.name, "state.json"))
        jh.wr(target, "previous")
        with patch.object(os, "replace", side_effect=OSError("synthetic failure")), self.assertRaises(OSError):
            jh.wr(target, "new")
        self.assertEqual(jh.rd(target), "previous")
        self.assertEqual(list(Path(self.temp.name).glob("*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
