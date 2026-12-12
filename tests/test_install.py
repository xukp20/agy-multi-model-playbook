from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALL_SCRIPT = REPO_ROOT / "scripts" / "install.py"
VOICE_GUARD_SCRIPT = REPO_ROOT / "hooks" / "clean-voice-guard" / "voice_guard.py"
EXPECTED_ITEMS = ["clean-voice-reporting", "multi-model-division"]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


INSTALL_MOD = _load_module("playbook_install", INSTALL_SCRIPT)
VOICE_GUARD_MOD = _load_module("playbook_voice_guard", VOICE_GUARD_SCRIPT)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(INSTALL_SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def run_hook_proc(
    script_path: Path,
    payload: dict | str,
    *,
    lang: str = "zh-CN",
    state_dir: Path | None = None,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, str(script_path), "--lang", lang]
    if state_dir is not None:
        cmd.extend(["--state-dir", str(state_dir)])
    stdin_text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    return subprocess.run(
        cmd,
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(cwd) if cwd is not None else None,
        check=False,
    )


class PlaybookInstallTests(unittest.TestCase):
    def test_bilingual_parity_and_skill_frontmatter(self) -> None:
        for lang in ("en", "zh-CN"):
            for item in EXPECTED_ITEMS:
                rule_file = REPO_ROOT / "rules" / lang / f"{item}.md"
                skill_file = REPO_ROOT / "skills" / lang / item / "SKILL.md"
                self.assertTrue(rule_file.is_file(), f"missing {rule_file}")
                self.assertTrue(skill_file.is_file(), f"missing {skill_file}")

                text = skill_file.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"), f"missing frontmatter in {skill_file}")
                self.assertIn(f"name: {item}\n", text)
                self.assertIn("description:", text)

            codex_file = REPO_ROOT / "codex" / lang / "AGENTS-reporting.md"
            self.assertTrue(codex_file.is_file(), f"missing {codex_file}")

    def test_list_command(self) -> None:
        res = run_cli("list")
        self.assertEqual(res.returncode, 0, res.stderr)
        for item in EXPECTED_ITEMS:
            self.assertIn(item, res.stdout)
        self.assertIn("AGENTS-reporting.md", res.stdout)
        self.assertIn("agy-clean-voice-guard", res.stdout)

    def test_print_rules_both_languages(self) -> None:
        en_res = run_cli("print-rules", "--lang", "en")
        self.assertEqual(en_res.returncode, 0, en_res.stderr)
        self.assertIn("Multi-Model Collaboration", en_res.stdout)
        self.assertIn("Clean-Voice Reporting", en_res.stdout)

        zh_res = run_cli("print-rules", "--lang", "zh-CN", "--item", "clean-voice-reporting")
        self.assertEqual(zh_res.returncode, 0, zh_res.stderr)
        self.assertIn("清晰汇报规范", zh_res.stdout)
        self.assertNotIn("跨模型协作分工规范", zh_res.stdout)

    def test_print_rules_target_codex(self) -> None:
        en_res = run_cli("print-rules", "--target", "codex", "--lang", "en")
        self.assertEqual(en_res.returncode, 0, en_res.stderr)
        self.assertIn("Output & Reporting Defaults", en_res.stdout)

        zh_res = run_cli("print-rules", "--target", "codex", "--lang", "zh-CN")
        self.assertEqual(zh_res.returncode, 0, zh_res.stderr)
        self.assertIn("输出与汇报默认习惯", zh_res.stdout)

        bad_res = run_cli(
            "print-rules", "--target", "codex", "--lang", "en", "--item", "clean-voice-reporting"
        )
        self.assertNotEqual(bad_res.returncode, 0)
        self.assertIn("--item is not supported", bad_res.stderr)

    def test_install_and_uninstall_symlink_and_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir = Path(tmp) / "skills"

            # Symlink install (zh-CN)
            res = run_cli("install-skills", "--lang", "zh-CN", "--skills-dir", str(skills_dir))
            self.assertEqual(res.returncode, 0, res.stderr)
            for item in EXPECTED_ITEMS:
                target = skills_dir / item
                self.assertTrue(target.is_symlink())
                self.assertEqual(target.resolve(), (REPO_ROOT / "skills" / "zh-CN" / item).resolve())

            # Idempotent re-run succeeds without --force
            res_again = run_cli("install-skills", "--lang", "zh-CN", "--skills-dir", str(skills_dir))
            self.assertEqual(res_again.returncode, 0, res_again.stderr)

            # Switching language without --force fails safely
            res_conflict = run_cli("install-skills", "--lang", "en", "--skills-dir", str(skills_dir))
            self.assertNotEqual(res_conflict.returncode, 0)

            # Switching language with --force succeeds
            res_force = run_cli(
                "install-skills", "--lang", "en", "--skills-dir", str(skills_dir), "--force"
            )
            self.assertEqual(res_force.returncode, 0, res_force.stderr)
            self.assertEqual(
                (skills_dir / "clean-voice-reporting").resolve(),
                (REPO_ROOT / "skills" / "en" / "clean-voice-reporting").resolve(),
            )

            # Uninstall symlinks
            res_uninst = run_cli("uninstall-skills", "--lang", "en", "--skills-dir", str(skills_dir))
            self.assertEqual(res_uninst.returncode, 0, res_uninst.stderr)
            for item in EXPECTED_ITEMS:
                self.assertFalse((skills_dir / item).exists())

            # Copy mode install
            res_copy = run_cli(
                "install-skills",
                "--lang",
                "en",
                "--mode",
                "copy",
                "--item",
                "multi-model-division",
                "--skills-dir",
                str(skills_dir),
            )
            self.assertEqual(res_copy.returncode, 0, res_copy.stderr)
            copied = skills_dir / "multi-model-division"
            self.assertTrue(copied.is_dir() and not copied.is_symlink())
            self.assertTrue((copied / "SKILL.md").is_file())


class VoiceGuardHookTests(unittest.TestCase):
    def test_triggers_and_anti_false_positives(self) -> None:
        positive_payloads = [
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "run_command",
                    "args": {
                        "CommandLine": "python3 /home/user/.gemini/config/tool-sources/harness-mux/scripts/run.py --external --node worker-2 read 01a2684c"
                    },
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "run_command",
                    "args": {"command": "hmux --external send 01a2684c --wait --text 'check'"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": "hmux mail --as Antigravity --json read"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": "hmux inbox --as Antigravity wait"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": "cat /home/user/.codex/sessions/2026/12/rollout-1.jsonl"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "read_file",
                    "args": {"Path": "/tmp/work/ASTRA-AUDIT-REPORT.md"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "view_file",
                    "args": {"AbsolutePath": "/home/user/.codex/archived_sessions/2026/r.jsonl"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "read_file",
                    "args": {"file_path": "/home/user/.gemini/brain/1/.system_generated/steps/9/output.txt"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "read_board",
                    "args": {"since": 0, "limit": 20},
                },
            },
        ]
        for payload in positive_payloads:
            self.assertTrue(
                VOICE_GUARD_MOD._matches_post_tool_use(payload),
                f"expected trigger for {payload}",
            )

        negative_payloads = [
            # Failed tool call must be ignored
            {
                "hookEventName": "PostToolUse",
                "error": "exit status 1",
                "toolCall": {"name": "run_command", "args": {"CommandLine": "hmux read 01a2684c"}},
            },
            # Non-waiting dispatch must not trigger
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "run_command",
                    "args": {
                        "CommandLine": "hmux --external send 01a2684c --sender Antigravity --request-id r1 --text 'run tests'"
                    },
                },
            },
            # Listing / echo / grep / git / ls must not trigger
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "run_command", "args": {"CommandLine": "hmux list"}},
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "run_command", "args": {"CommandLine": "echo 'hmux read 123'"}},
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "run_command", "args": {"CommandLine": "grep 'hmux read' notes.txt"}},
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "run_command", "args": {"CommandLine": "ls /home/user/.codex/sessions/"}},
            },
            # Swarm status polling must not trigger
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "read_board", "args": {"status": True}},
            },
            # Config, instruction, and playbook files must never trigger
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "read_file", "args": {"Path": "/home/user/.codex/AGENTS.md"}},
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "read_file", "args": {"Path": "/home/user/.gemini/GEMINI.md"}},
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "read_file",
                    "args": {"Path": "/home/user/.gemini/config/skills/clean-voice-reporting/SKILL.md"},
                },
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "read_file", "args": {"Path": "/work/README.md"}},
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "read_file", "args": {"Path": "/work/src/planner.rs"}},
            },
            {
                "hookEventName": "PostToolUse",
                "toolCall": {
                    "name": "read_file",
                    "args": {"Path": "/work/agy-multi-model-playbook/astra-audit-sample.md"},
                },
            },
        ]
        for payload in negative_payloads:
            self.assertFalse(
                VOICE_GUARD_MOD._matches_post_tool_use(payload),
                f"unexpected trigger for {payload}",
            )

    def test_per_turn_cap_reset_and_symlink_state_isolation(self) -> None:
        repo_state_dir = VOICE_GUARD_SCRIPT.parent / "state"
        repo_state_existed_before = repo_state_dir.exists()

        with tempfile.TemporaryDirectory() as tmp:
            hook_dir = Path(tmp) / "hooks" / "agy-multi-model-playbook"
            hook_dir.mkdir(parents=True)
            linked_script = hook_dir / "voice_guard.py"
            os.symlink(str(VOICE_GUARD_SCRIPT.resolve()), linked_script)

            conv = "conv-lifecycle-test-001"

            # Turn 1 start: invocationNum 0 -> no injection and zero files touched in state/
            r0 = run_hook_proc(
                linked_script,
                {"hookEventName": "PreInvocation", "conversationId": conv, "invocationNum": 0},
                lang="zh-CN",
            )
            self.assertEqual(r0.returncode, 0, r0.stderr)
            self.assertEqual(json.loads(r0.stdout), {})
            self.assertFalse((hook_dir / "state").exists())

            # PostToolUse reading an audit file -> sets pending, returns {}
            r_post = run_hook_proc(
                linked_script,
                {
                    "hookEventName": "PostToolUse",
                    "conversationId": conv,
                    "stepIdx": 3,
                    "toolCall": {
                        "name": "read_file",
                        "args": {"Path": "/tmp/bench/ASTRA-AUDIT-FINAL.md"},
                    },
                },
                lang="zh-CN",
            )
            self.assertEqual(r_post.returncode, 0, r_post.stderr)
            self.assertEqual(json.loads(r_post.stdout), {})

            # State MUST be inside the symlink's directory, NEVER inside the git repo
            local_state_dir = hook_dir / "state"
            self.assertTrue(local_state_dir.is_dir())
            self.assertEqual(len(list(local_state_dir.glob("*.json"))), 1)
            if not repo_state_existed_before:
                self.assertFalse(repo_state_dir.exists(), "state leaked into repo via symlink resolve")

            # Turn 1 invocationNum 1 -> injects strict protojson systemMessage ONCE
            r1 = run_hook_proc(
                linked_script,
                {
                    "hookEventName": "PreInvocation",
                    "conversationId": conv,
                    "invocationNum": 1,
                    "initialNumSteps": 4,
                },
                lang="zh-CN",
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            out1 = json.loads(r1.stdout)
            self.assertEqual(set(out1.keys()), {"injectSteps"})
            self.assertEqual(len(out1["injectSteps"]), 1)
            step = out1["injectSteps"][0]
            self.assertEqual(set(step.keys()), {"systemMessage"})
            self.assertEqual(set(step["systemMessage"].keys()), {"systemMessage"})
            self.assertIn("请不要在回复中提及本提醒", step["systemMessage"]["systemMessage"])

            # Another PostToolUse in the same turn -> PreInvocation(2) must NOT inject a second time
            run_hook_proc(
                linked_script,
                {
                    "hookEventName": "PostToolUse",
                    "conversationId": conv,
                    "stepIdx": 5,
                    "toolCall": {"name": "read_board", "args": {"since": 1}},
                },
                lang="zh-CN",
            )
            r2 = run_hook_proc(
                linked_script,
                {"hookEventName": "PreInvocation", "conversationId": conv, "invocationNum": 2},
                lang="zh-CN",
            )
            self.assertEqual(json.loads(r2.stdout), {})

            # Leave a stale pending flag at end of Turn 1, then start Turn 2 (invocationNum 0)
            run_hook_proc(
                linked_script,
                {
                    "hookEventName": "PostToolUse",
                    "conversationId": conv,
                    "stepIdx": 6,
                    "toolCall": {"name": "read_board", "args": {"since": 2}},
                },
                lang="zh-CN",
            )
            r_turn2_start = run_hook_proc(
                linked_script,
                {"hookEventName": "PreInvocation", "conversationId": conv, "invocationNum": 0},
                lang="en",
            )
            self.assertEqual(json.loads(r_turn2_start.stdout), {})

            # Turn 2 invocationNum 1 (no trigger yet in Turn 2) -> must NOT leak stale pending
            r_turn2_inv1 = run_hook_proc(
                linked_script,
                {"hookEventName": "PreInvocation", "conversationId": conv, "invocationNum": 1},
                lang="en",
            )
            self.assertEqual(json.loads(r_turn2_inv1.stdout), {})

            # Fresh trigger in Turn 2 -> injects EN reminder cleanly
            run_hook_proc(
                linked_script,
                {
                    "hookEventName": "PostToolUse",
                    "conversationId": conv,
                    "stepIdx": 9,
                    "toolCall": {"name": "run_command", "args": {"CommandLine": "hmux read tid-2"}},
                },
                lang="en",
            )
            r_turn2_inv2 = run_hook_proc(
                linked_script,
                {"hookEventName": "PreInvocation", "conversationId": conv, "invocationNum": 2},
                lang="en",
            )
            out_en = json.loads(r_turn2_inv2.stdout)
            self.assertIn("Do not mention this reminder.", out_en["injectSteps"][0]["systemMessage"]["systemMessage"])

            # Fail-open on invalid JSON stdin
            r_bad = run_hook_proc(linked_script, "{broken json", lang="en")
            self.assertEqual(r_bad.returncode, 0)
            self.assertEqual(json.loads(r_bad.stdout), {})

    def test_concurrent_post_tool_use_locking(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp) / "state"
            conv = "conv-concurrency-test"

            def worker(idx: int) -> tuple[int, str]:
                res = run_hook_proc(
                    VOICE_GUARD_SCRIPT,
                    {
                        "hookEventName": "PostToolUse",
                        "conversationId": conv,
                        "stepIdx": idx,
                        "toolCall": {
                            "name": "read_file",
                            "args": {"Path": f"/tmp/codex-review-{idx}.md"},
                        },
                    },
                    lang="en",
                    state_dir=state_dir,
                )
                return res.returncode, res.stdout.strip()

            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(worker, range(8)))

            for code, out in results:
                self.assertEqual(code, 0)
                self.assertEqual(json.loads(out), {})

            state_files = list(state_dir.glob("*.json"))
            self.assertEqual(len(state_files), 1)
            saved = json.loads(state_files[0].read_text(encoding="utf-8"))
            self.assertTrue(saved.get("pending"))


class HookInstallerTests(unittest.TestCase):
    def test_cross_platform_command_quoting(self) -> None:
        posix_cmd = INSTALL_MOD._format_hook_command(
            "/usr/local/bin/python 3/python3",
            "./hooks/agy-multi-model-playbook/voice_guard.py",
            "zh-CN",
            is_windows=False,
        )
        self.assertIn("'/usr/local/bin/python 3/python3'", posix_cmd)
        self.assertTrue(posix_cmd.endswith("--lang zh-CN"))

        win_cmd = INSTALL_MOD._format_hook_command(
            r"C:\Program Files\Python312\python.exe",
            "./hooks/agy-multi-model-playbook/voice_guard.py",
            "en",
            is_windows=True,
        )
        self.assertTrue(win_cmd.startswith(r'"C:\Program Files\Python312\python.exe" '))
        self.assertIn("./hooks/agy-multi-model-playbook/voice_guard.py --lang en", win_cmd)

    def test_install_merge_preserve_enabled_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config_dir = Path(tmp) / "agy-config"

            # Dry-run creates zero directories/files
            r_dry = run_cli(
                "install-hooks", "--lang", "zh-CN", "--config-dir", str(config_dir), "--dry-run"
            )
            self.assertEqual(r_dry.returncode, 0, r_dry.stderr)
            self.assertFalse(config_dir.exists())

            # Seed an existing user hook + unrelated file under hooks/
            config_dir.mkdir(parents=True)
            hooks_json = config_dir / "hooks.json"
            existing_user_hook = {
                "my-lint-hook": {
                    "PostToolUse": [
                        {
                            "matcher": "run_command",
                            "hooks": [{"type": "command", "command": "./hooks/lint.sh"}],
                        }
                    ]
                }
            }
            hooks_json.write_text(json.dumps(existing_user_hook, indent=2), encoding="utf-8")
            unrelated_script = config_dir / "hooks" / "lint.sh"
            unrelated_script.parent.mkdir(parents=True)
            unrelated_script.write_text("#!/bin/sh\necho '{}'\n", encoding="utf-8")

            # Install symlink mode (zh-CN)
            r_inst = run_cli("install-hooks", "--lang", "zh-CN", "--config-dir", str(config_dir))
            self.assertEqual(r_inst.returncode, 0, r_inst.stderr)

            dst_script = config_dir / "hooks" / "agy-multi-model-playbook" / "voice_guard.py"
            self.assertTrue(dst_script.is_symlink())
            self.assertEqual(dst_script.resolve(), VOICE_GUARD_SCRIPT.resolve())

            data = json.loads(hooks_json.read_text(encoding="utf-8"))
            self.assertIn("my-lint-hook", data)
            self.assertEqual(data["my-lint-hook"], existing_user_hook["my-lint-hook"])
            self.assertIn("agy-clean-voice-guard", data)
            guard = data["agy-clean-voice-guard"]
            self.assertIn("PostToolUse", guard)
            self.assertIn("PreInvocation", guard)
            self.assertEqual(guard["PostToolUse"][0]["matcher"], "^(run_command|read_file|view_file|read_board)$")
            # PreInvocation must be flat handler list
            self.assertEqual(guard["PreInvocation"][0]["type"], "command")

            # Idempotent re-run succeeds without --force
            r_again = run_cli("install-hooks", "--lang", "zh-CN", "--config-dir", str(config_dir))
            self.assertEqual(r_again.returncode, 0, r_again.stderr)

            # User disables hook via enabled: false -> preserved across --force lang switch!
            data["agy-clean-voice-guard"]["enabled"] = False
            hooks_json.write_text(json.dumps(data, indent=2), encoding="utf-8")

            # Switching language without --force fails safely
            r_conflict = run_cli("install-hooks", "--lang", "en", "--config-dir", str(config_dir))
            self.assertNotEqual(r_conflict.returncode, 0)

            # Switching language with --force succeeds and preserves enabled: false
            r_force = run_cli(
                "install-hooks", "--lang", "en", "--config-dir", str(config_dir), "--force"
            )
            self.assertEqual(r_force.returncode, 0, r_force.stderr)
            updated = json.loads(hooks_json.read_text(encoding="utf-8"))
            self.assertIs(updated["agy-clean-voice-guard"].get("enabled"), False)
            self.assertIn("--lang en", updated["agy-clean-voice-guard"]["PreInvocation"][0]["command"])

            # Uninstall preserves my-lint-hook and unrelated hooks/lint.sh
            r_uninst = run_cli("uninstall-hooks", "--config-dir", str(config_dir))
            self.assertEqual(r_uninst.returncode, 0, r_uninst.stderr)
            self.assertFalse(dst_script.exists())
            self.assertFalse(dst_script.parent.exists())
            self.assertTrue(unrelated_script.is_file())
            after_uninst = json.loads(hooks_json.read_text(encoding="utf-8"))
            self.assertEqual(after_uninst, existing_user_hook)

    def test_copy_mode_ownership_and_empty_hooks_json_removal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config_dir = Path(tmp) / "cfg"
            r_copy = run_cli(
                "install-hooks", "--lang", "en", "--mode", "copy", "--config-dir", str(config_dir)
            )
            self.assertEqual(r_copy.returncode, 0, r_copy.stderr)
            dst_script = config_dir / "hooks" / "agy-multi-model-playbook" / "voice_guard.py"
            self.assertTrue(dst_script.is_file() and not dst_script.is_symlink())

            # Modify copied script -> uninstall refuses without --force (and leaves hooks.json intact)
            dst_script.write_text("# user edited\n", encoding="utf-8")
            r_refuse = run_cli("uninstall-hooks", "--config-dir", str(config_dir))
            self.assertNotEqual(r_refuse.returncode, 0)
            self.assertTrue((config_dir / "hooks.json").is_file())

            # With --force, removes script and removes now-empty hooks.json
            r_force_rm = run_cli("uninstall-hooks", "--config-dir", str(config_dir), "--force")
            self.assertEqual(r_force_rm.returncode, 0, r_force_rm.stderr)
            self.assertFalse(dst_script.exists())
            self.assertFalse((config_dir / "hooks.json").exists())

    def test_reject_invalid_and_duplicate_key_hooks_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config_dir = Path(tmp) / "cfg"
            config_dir.mkdir(parents=True)
            hooks_json = config_dir / "hooks.json"

            # Malformed JSON
            hooks_json.write_text("{not valid json", encoding="utf-8")
            r_bad = run_cli("install-hooks", "--config-dir", str(config_dir))
            self.assertNotEqual(r_bad.returncode, 0)
            self.assertFalse((config_dir / "hooks").exists())

            # Non-object JSON root
            hooks_json.write_text("[]", encoding="utf-8")
            r_arr = run_cli("install-hooks", "--config-dir", str(config_dir))
            self.assertNotEqual(r_arr.returncode, 0)

            # Duplicate JSON keys
            hooks_json.write_text('{"a": {}, "a": {}}', encoding="utf-8")
            r_dup = run_cli("install-hooks", "--config-dir", str(config_dir))
            self.assertNotEqual(r_dup.returncode, 0)
            self.assertIn("Duplicate JSON key", r_dup.stderr)

    def test_rollback_when_hooks_json_write_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config_dir = Path(tmp) / "cfg"
            parser = INSTALL_MOD.build_parser()
            args = parser.parse_args(["install-hooks", "--lang", "en", "--config-dir", str(config_dir)])
            with mock.patch.object(INSTALL_MOD, "_write_json_atomic", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    INSTALL_MOD.cmd_install_hooks(args)
            dst_script = config_dir / "hooks" / "agy-multi-model-playbook" / "voice_guard.py"
            self.assertFalse(dst_script.exists() or dst_script.is_symlink())
            self.assertFalse(dst_script.parent.exists())

    def test_agy_plugin_validate_strict_if_available(self) -> None:
        agy_bin = shutil.which("agy")
        if not agy_bin:
            self.skipTest("agy CLI not found on PATH")
        with tempfile.TemporaryDirectory() as tmp:
            plugin_dir = Path(tmp) / "clean-voice-guard-plugin"
            r_inst = run_cli(
                "install-hooks",
                "--lang",
                "en",
                "--mode",
                "copy",
                "--config-dir",
                str(plugin_dir),
            )
            self.assertEqual(r_inst.returncode, 0, r_inst.stderr)
            (plugin_dir / "plugin.json").write_text(
                json.dumps(
                    {
                        "name": "agy-clean-voice-guard-test",
                        "version": "0.2.0",
                        "description": "Strict schema validation fixture for clean-voice-guard hook.",
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            val = subprocess.run(
                [agy_bin, "plugin", "validate", "--strict", "--json", str(plugin_dir)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(
                val.returncode,
                0,
                f"agy plugin validate failed:\nstdout={val.stdout}\nstderr={val.stderr}",
            )


if __name__ == "__main__":
    unittest.main()
