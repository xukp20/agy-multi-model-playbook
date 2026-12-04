from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALL_SCRIPT = REPO_ROOT / "scripts" / "install.py"
EXPECTED_ITEMS = ["clean-voice-reporting", "multi-model-division"]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(INSTALL_SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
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

    def test_list_command(self) -> None:
        res = run_cli("list")
        self.assertEqual(res.returncode, 0, res.stderr)
        for item in EXPECTED_ITEMS:
            self.assertIn(item, res.stdout)

    def test_print_rules_both_languages(self) -> None:
        en_res = run_cli("print-rules", "--lang", "en")
        self.assertEqual(en_res.returncode, 0, en_res.stderr)
        self.assertIn("Multi-Model Collaboration", en_res.stdout)
        self.assertIn("Clean-Voice Reporting", en_res.stdout)

        zh_res = run_cli("print-rules", "--lang", "zh-CN", "--item", "clean-voice-reporting")
        self.assertEqual(zh_res.returncode, 0, zh_res.stderr)
        self.assertIn("清晰汇报规范", zh_res.stdout)
        self.assertNotIn("跨模型协作分工规范", zh_res.stdout)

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


if __name__ == "__main__":
    unittest.main()
