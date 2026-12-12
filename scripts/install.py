#!/usr/bin/env python3
"""Zero-dependency installer, hook manager, and rule exporter for agy-multi-model-playbook."""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import shlex
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "skills"
RULES_ROOT = REPO_ROOT / "rules"
CODEX_ROOT = REPO_ROOT / "codex"
HOOKS_ROOT = REPO_ROOT / "hooks"
SUPPORTED_LANGS = ("en", "zh-CN")

HOOK_KEY = "agy-clean-voice-guard"
HOOK_SUBDIR_NAME = "agy-multi-model-playbook"
HOOK_SCRIPT_NAME = "voice_guard.py"
HOOK_SCRIPT_SRC = HOOKS_ROOT / "clean-voice-guard" / HOOK_SCRIPT_NAME
HOOK_SCRIPT_REL = f"./hooks/{HOOK_SUBDIR_NAME}/{HOOK_SCRIPT_NAME}"
POST_TOOL_USE_MATCHER = "^(run_command|read_file|view_file|read_board)$"


def discover_items(lang: str) -> list[str]:
    skill_lang_dir = SKILLS_ROOT / lang
    rule_lang_dir = RULES_ROOT / lang
    items: set[str] = set()
    if skill_lang_dir.is_dir():
        for entry in skill_lang_dir.iterdir():
            if entry.is_dir() and (entry / "SKILL.md").is_file():
                items.add(entry.name)
    if rule_lang_dir.is_dir():
        for entry in rule_lang_dir.iterdir():
            if entry.is_file() and entry.suffix == ".md":
                items.add(entry.stem)
    return sorted(items)


def resolve_items(lang: str, requested: list[str] | None) -> list[str]:
    available = discover_items(lang)
    if not requested:
        return available
    unknown = [name for name in requested if name not in available]
    if unknown:
        raise SystemExit(
            f"Unknown item(s) for lang={lang}: {', '.join(unknown)}. "
            f"Available: {', '.join(available)}"
        )
    return requested


def default_config_dir() -> Path:
    return Path.home() / ".gemini" / "config"


def default_skills_dir() -> Path:
    return default_config_dir() / "skills"


def _no_duplicate_keys_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        obj[key] = value
    return obj


def _load_hooks_json(hooks_json_path: Path) -> dict[str, Any]:
    if not hooks_json_path.exists():
        return {}
    if not hooks_json_path.is_file():
        raise SystemExit(f"hooks.json path is not a regular file: {hooks_json_path}")
    try:
        raw = hooks_json_path.read_text(encoding="utf-8")
        data = json.loads(raw, object_pairs_hook=_no_duplicate_keys_hook)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Invalid hooks.json at {hooks_json_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"hooks.json root must be a JSON object: {hooks_json_path}")
    return data


def _write_json_atomic(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except Exception:
        with contextlib.suppress(OSError):
            tmp_path.unlink()
        raise


def _format_hook_command(
    python_exe: str,
    script_rel: str,
    lang: str,
    *,
    is_windows: bool | None = None,
) -> str:
    win = (os.name == "nt") if is_windows is None else is_windows
    parts = [python_exe, script_rel, "--lang", lang]
    if not win:
        return shlex.join(parts)
    quoted: list[str] = []
    for part in parts:
        if any(ch in part for ch in '\r\n"'):
            raise SystemExit(f"Unsupported character in Windows hook command argument: {part!r}")
        if not part or any(ch in part for ch in " \t&()[]{}^=;!+',`~"):
            quoted.append(f'"{part}"')
        else:
            quoted.append(part)
    return " ".join(quoted)


def _build_hook_entry(
    lang: str,
    *,
    enabled: bool = True,
    python_exe: str | None = None,
) -> dict[str, Any]:
    cmd = _format_hook_command(python_exe or sys.executable, HOOK_SCRIPT_REL, lang)
    entry: dict[str, Any] = {}
    if not enabled:
        entry["enabled"] = False
    entry["PostToolUse"] = [
        {
            "matcher": POST_TOOL_USE_MATCHER,
            "hooks": [
                {
                    "type": "command",
                    "command": cmd,
                    "timeout": 5,
                }
            ],
        }
    ]
    entry["PreInvocation"] = [
        {
            "type": "command",
            "command": cmd,
            "timeout": 5,
        }
    ]
    return entry


def cmd_list(_args: argparse.Namespace) -> int:
    print("Available playbook items:")
    for lang in SUPPORTED_LANGS:
        items = discover_items(lang)
        print(f"  [{lang}] {', '.join(items) if items else '(none)'}")
    print("Available Codex reporting defaults (export via print-rules --target codex):")
    for lang in SUPPORTED_LANGS:
        codex_file = CODEX_ROOT / lang / "AGENTS-reporting.md"
        status = "AGENTS-reporting.md" if codex_file.is_file() else "(none)"
        print(f"  [{lang}] {status}")
    print(f"Available AGY hooks:\n  {HOOK_KEY} (install via install-hooks)")
    return 0


def cmd_print_rules(args: argparse.Namespace) -> int:
    if args.target == "codex":
        if args.item:
            raise SystemExit(
                "--item is not supported with --target codex "
                "(Codex exports a single reporting defaults snippet)."
            )
        codex_path = CODEX_ROOT / args.lang / "AGENTS-reporting.md"
        if not codex_path.is_file():
            raise SystemExit(f"Codex reporting snippet not found: {codex_path}")
        output = codex_path.read_text(encoding="utf-8").strip() + "\n"
        sys.stdout.buffer.write(output.encode("utf-8"))
        return 0

    items = resolve_items(args.lang, args.item)
    blocks: list[str] = []
    for name in items:
        rule_path = RULES_ROOT / args.lang / f"{name}.md"
        if not rule_path.is_file():
            raise SystemExit(f"Rule file not found: {rule_path}")
        blocks.append(rule_path.read_text(encoding="utf-8").strip())
    output = "\n\n".join(blocks) + "\n"
    sys.stdout.buffer.write(output.encode("utf-8"))
    return 0


def _remove_target(target: Path) -> None:
    if target.is_symlink() or target.is_file():
        target.unlink()
    elif target.is_dir():
        shutil.rmtree(target)


def cmd_install_skills(args: argparse.Namespace) -> int:
    items = resolve_items(args.lang, args.item)
    dest_root = Path(args.skills_dir).expanduser().resolve()
    if not args.dry_run:
        dest_root.mkdir(parents=True, exist_ok=True)

    for name in items:
        src = (SKILLS_ROOT / args.lang / name).resolve()
        if not (src / "SKILL.md").is_file():
            raise SystemExit(f"Skill directory missing SKILL.md: {src}")
        dst = dest_root / name

        if dst.exists() or dst.is_symlink():
            if args.mode == "symlink" and dst.is_symlink() and dst.resolve() == src:
                print(f"[ok] already linked: {dst} -> {src}")
                continue
            if not args.force:
                raise SystemExit(
                    f"Target already exists: {dst} (re-run with --force to replace)"
                )
            if args.dry_run:
                print(f"[dry-run] replace {dst}")
            else:
                _remove_target(dst)

        if args.dry_run:
            verb = "symlink" if args.mode == "symlink" else "copy"
            print(f"[dry-run] {verb} {dst} <- {src}")
            continue

        if args.mode == "symlink":
            try:
                rel_or_abs = os.path.relpath(src, dest_root) if args.relative else str(src)
                os.symlink(rel_or_abs, dst, target_is_directory=True)
                print(f"[linked] {dst} -> {rel_or_abs}")
            except OSError as exc:
                raise SystemExit(
                    f"Failed to create symlink {dst} -> {src}: {exc}\n"
                    "Tip: retry with --mode copy on systems without symlink permissions."
                ) from exc
        else:
            shutil.copytree(src, dst)
            print(f"[copied] {dst} <- {src}")

    return 0


def cmd_uninstall_skills(args: argparse.Namespace) -> int:
    items = resolve_items(args.lang, args.item)
    dest_root = Path(args.skills_dir).expanduser().resolve()
    repo_skills = SKILLS_ROOT.resolve()

    for name in items:
        dst = dest_root / name
        if not (dst.exists() or dst.is_symlink()):
            print(f"[skip] not installed: {dst}")
            continue

        if dst.is_symlink():
            target = dst.resolve()
            is_ours = repo_skills in target.parents
            if not is_ours and not args.force:
                raise SystemExit(
                    f"Refusing to remove symlink pointing outside this repo: {dst} -> {target} "
                    "(pass --force to override)"
                )
        elif not args.force:
            raise SystemExit(
                f"Refusing to remove non-symlink directory: {dst} (pass --force to remove copied skill)"
            )

        if args.dry_run:
            print(f"[dry-run] remove {dst}")
        else:
            _remove_target(dst)
            print(f"[removed] {dst}")

    return 0


def _script_matches_source(dst_script: Path, src_script: Path, mode: str) -> bool:
    if mode == "symlink":
        return dst_script.is_symlink() and dst_script.resolve() == src_script.resolve()
    if dst_script.is_symlink() or not dst_script.is_file():
        return False
    try:
        return dst_script.read_bytes() == src_script.read_bytes()
    except OSError:
        return False


def _script_is_owned(dst_script: Path, src_script: Path) -> bool:
    if dst_script.is_symlink():
        return dst_script.resolve() == src_script.resolve()
    if dst_script.is_file():
        try:
            return dst_script.read_bytes() == src_script.read_bytes()
        except OSError:
            return False
    return False


def cmd_install_hooks(args: argparse.Namespace) -> int:
    src_script = HOOK_SCRIPT_SRC.resolve()
    if not src_script.is_file():
        raise SystemExit(f"Hook script not found in repository: {src_script}")

    config_dir = Path(args.config_dir).expanduser().resolve()
    hooks_json_path = config_dir / "hooks.json"
    hook_subdir = config_dir / "hooks" / HOOK_SUBDIR_NAME
    dst_script = hook_subdir / HOOK_SCRIPT_NAME

    # Pre-flight validation before touching disk.
    hooks_data = _load_hooks_json(hooks_json_path)

    existing_entry = hooks_data.get(HOOK_KEY)
    preserved_enabled = True
    if existing_entry is not None:
        if isinstance(existing_entry, dict):
            if existing_entry.get("enabled") is False:
                preserved_enabled = False
        elif not args.force:
            raise SystemExit(
                f"Existing hook entry {HOOK_KEY!r} in {hooks_json_path} is not a JSON object "
                "(re-run with --force to replace)"
            )

    new_entry = _build_hook_entry(args.lang, enabled=preserved_enabled)

    script_already_ok = _script_matches_source(dst_script, src_script, args.mode)
    script_exists = dst_script.exists() or dst_script.is_symlink()
    if script_exists and not script_already_ok and not args.force:
        raise SystemExit(
            f"Hook script target already exists: {dst_script} (re-run with --force to replace)"
        )

    entry_already_ok = existing_entry == new_entry
    if existing_entry is not None and not entry_already_ok and not args.force:
        raise SystemExit(
            f"Hook entry {HOOK_KEY!r} already exists in {hooks_json_path} with different settings "
            "(re-run with --force to update)"
        )

    if script_already_ok and entry_already_ok:
        print(f"[ok] hook already installed: {HOOK_KEY} ({hooks_json_path})")
        return 0

    if args.dry_run:
        if not script_already_ok:
            if script_exists:
                print(f"[dry-run] replace {dst_script}")
            verb = "symlink" if args.mode == "symlink" else "copy"
            print(f"[dry-run] {verb} {dst_script} <- {src_script}")
        if not entry_already_ok:
            action = "update" if HOOK_KEY in hooks_data else "merge"
            print(f"[dry-run] {action} {HOOK_KEY!r} in {hooks_json_path}")
        return 0

    # Snapshot prior script state so we can roll back if writing hooks.json fails.
    subdir_existed = hook_subdir.exists()
    prior_kind: str | None = None
    prior_link_target: str | None = None
    prior_bytes: bytes | None = None
    if dst_script.is_symlink():
        prior_kind = "symlink"
        prior_link_target = os.readlink(dst_script)
    elif dst_script.is_file():
        prior_kind = "file"
        prior_bytes = dst_script.read_bytes()

    script_changed = False
    try:
        if not script_already_ok:
            hook_subdir.mkdir(parents=True, exist_ok=True)
            if dst_script.is_dir() and not dst_script.is_symlink():
                shutil.rmtree(dst_script)
            if args.mode == "symlink":
                link_target = (
                    os.path.relpath(src_script, hook_subdir)
                    if args.relative
                    else str(src_script)
                )
                tmp_link = hook_subdir / f".{HOOK_SCRIPT_NAME}.tmp.{os.getpid()}"
                with contextlib.suppress(OSError):
                    tmp_link.unlink()
                try:
                    os.symlink(link_target, tmp_link)
                    os.replace(tmp_link, dst_script)
                except OSError as exc:
                    with contextlib.suppress(OSError):
                        tmp_link.unlink()
                    raise SystemExit(
                        f"Failed to create hook symlink {dst_script} -> {src_script}: {exc}\n"
                        "Tip: retry with --mode copy on systems without symlink permissions."
                    ) from exc
                print(f"[linked] {dst_script} -> {link_target}")
            else:
                fd, tmp_name = tempfile.mkstemp(
                    prefix=f".{HOOK_SCRIPT_NAME}.", suffix=".tmp", dir=str(hook_subdir)
                )
                os.close(fd)
                tmp_path = Path(tmp_name)
                try:
                    shutil.copy2(src_script, tmp_path)
                    os.replace(tmp_path, dst_script)
                except Exception:
                    with contextlib.suppress(OSError):
                        tmp_path.unlink()
                    raise
                print(f"[copied] {dst_script} <- {src_script}")
            script_changed = True

        updated_data = dict(hooks_data)
        updated_data[HOOK_KEY] = new_entry
        _write_json_atomic(hooks_json_path, updated_data)
        print(f"[updated] {hooks_json_path} ({HOOK_KEY})")
    except Exception:
        if script_changed:
            with contextlib.suppress(OSError):
                _remove_target(dst_script)
            if prior_kind == "symlink" and prior_link_target is not None:
                with contextlib.suppress(OSError):
                    os.symlink(prior_link_target, dst_script)
            elif prior_kind == "file" and prior_bytes is not None:
                with contextlib.suppress(OSError):
                    dst_script.write_bytes(prior_bytes)
            elif not subdir_existed:
                with contextlib.suppress(OSError):
                    hook_subdir.rmdir()
        raise

    return 0


def cmd_uninstall_hooks(args: argparse.Namespace) -> int:
    src_script = HOOK_SCRIPT_SRC.resolve()
    config_dir = Path(args.config_dir).expanduser().resolve()
    hooks_json_path = config_dir / "hooks.json"
    hook_subdir = config_dir / "hooks" / HOOK_SUBDIR_NAME
    dst_script = hook_subdir / HOOK_SCRIPT_NAME

    hooks_data = _load_hooks_json(hooks_json_path)
    has_entry = HOOK_KEY in hooks_data
    has_script = dst_script.exists() or dst_script.is_symlink()

    if not has_entry and not has_script:
        print(f"[skip] hook not installed: {HOOK_KEY} ({config_dir})")
        return 0

    # Verify script ownership before touching hooks.json or disk.
    if has_script and not _script_is_owned(dst_script, src_script) and not args.force:
        raise SystemExit(
            f"Refusing to remove modified or external hook script: {dst_script} "
            "(pass --force to override)"
        )

    if args.dry_run:
        if has_entry:
            remaining = {k: v for k, v in hooks_data.items() if k != HOOK_KEY}
            if remaining:
                print(f"[dry-run] remove {HOOK_KEY!r} from {hooks_json_path}")
            else:
                print(f"[dry-run] remove empty {hooks_json_path}")
        if has_script:
            print(f"[dry-run] remove {dst_script}")
        return 0

    # Update hooks.json first so AGY never invokes a missing script.
    if has_entry:
        remaining = {k: v for k, v in hooks_data.items() if k != HOOK_KEY}
        if remaining:
            _write_json_atomic(hooks_json_path, remaining)
            print(f"[updated] removed {HOOK_KEY!r} from {hooks_json_path}")
        else:
            hooks_json_path.unlink()
            print(f"[removed] {hooks_json_path} (no remaining hooks)")

    if has_script:
        _remove_target(dst_script)
        print(f"[removed] {dst_script}")
        # Only rmdir our dedicated subdirectory if completely empty; never touch shared hooks/.
        with contextlib.suppress(OSError):
            hook_subdir.rmdir()

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install skills/hooks or print GEMINI.md/AGENTS.md rule blocks."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List available playbook items, hooks, and languages.")
    p_list.set_defaults(func=cmd_list)

    p_rules = sub.add_parser(
        "print-rules",
        help="Print ready-to-paste rule snippets for GEMINI.md / AGENTS.md.",
    )
    p_rules.add_argument("--lang", choices=SUPPORTED_LANGS, default="en")
    p_rules.add_argument(
        "--target",
        choices=("agy", "codex"),
        default="agy",
        help="Target config format: 'agy' (GEMINI.md rules, default) or 'codex' (~/.codex/AGENTS.md).",
    )
    p_rules.add_argument(
        "--item",
        action="append",
        help="Specific playbook item to include for --target agy (repeatable; default: all).",
    )
    p_rules.set_defaults(func=cmd_print_rules)

    p_inst = sub.add_parser(
        "install-skills",
        help="Install standalone skills into an agent skills directory.",
    )
    p_inst.add_argument("--lang", choices=SUPPORTED_LANGS, default="en")
    p_inst.add_argument(
        "--item",
        action="append",
        help="Specific skill to install (repeatable; default: all).",
    )
    p_inst.add_argument(
        "--skills-dir",
        default=str(default_skills_dir()),
        help="Target skills directory (default: ~/.gemini/config/skills).",
    )
    p_inst.add_argument(
        "--mode",
        choices=("symlink", "copy"),
        default="symlink",
        help="Install via symlink (default) or full copy.",
    )
    p_inst.add_argument(
        "--relative",
        action="store_true",
        help="Use relative symlink paths instead of absolute paths.",
    )
    p_inst.add_argument("--force", action="store_true", help="Replace existing targets.")
    p_inst.add_argument("--dry-run", action="store_true", help="Preview without modifying files.")
    p_inst.set_defaults(func=cmd_install_skills)

    p_uninst = sub.add_parser(
        "uninstall-skills",
        help="Remove installed skills from an agent skills directory.",
    )
    p_uninst.add_argument("--lang", choices=SUPPORTED_LANGS, default="en")
    p_uninst.add_argument("--item", action="append", help="Specific skill to remove.")
    p_uninst.add_argument(
        "--skills-dir",
        default=str(default_skills_dir()),
        help="Target skills directory (default: ~/.gemini/config/skills).",
    )
    p_uninst.add_argument("--force", action="store_true", help="Allow removing copied or external targets.")
    p_uninst.add_argument("--dry-run", action="store_true", help="Preview without modifying files.")
    p_uninst.set_defaults(func=cmd_uninstall_skills)

    p_inst_hooks = sub.add_parser(
        "install-hooks",
        help="Install the AGY clean-voice recency hook and merge it into hooks.json.",
    )
    p_inst_hooks.add_argument("--lang", choices=SUPPORTED_LANGS, default="en")
    p_inst_hooks.add_argument(
        "--config-dir",
        default=str(default_config_dir()),
        help="Target AGY config directory containing hooks.json (default: ~/.gemini/config).",
    )
    p_inst_hooks.add_argument(
        "--mode",
        choices=("symlink", "copy"),
        default="symlink",
        help="Install hook script via symlink (default) or copy.",
    )
    p_inst_hooks.add_argument(
        "--relative",
        action="store_true",
        help="Use relative symlink path instead of absolute path.",
    )
    p_inst_hooks.add_argument("--force", action="store_true", help="Replace existing hook script or entry.")
    p_inst_hooks.add_argument("--dry-run", action="store_true", help="Preview without modifying files.")
    p_inst_hooks.set_defaults(func=cmd_install_hooks)

    p_uninst_hooks = sub.add_parser(
        "uninstall-hooks",
        help="Remove the AGY clean-voice recency hook without disturbing other hooks.",
    )
    p_uninst_hooks.add_argument(
        "--config-dir",
        default=str(default_config_dir()),
        help="Target AGY config directory containing hooks.json (default: ~/.gemini/config).",
    )
    p_uninst_hooks.add_argument(
        "--force",
        action="store_true",
        help="Allow removing a modified or external hook script.",
    )
    p_uninst_hooks.add_argument("--dry-run", action="store_true", help="Preview without modifying files.")
    p_uninst_hooks.set_defaults(func=cmd_uninstall_hooks)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
