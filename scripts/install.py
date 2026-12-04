#!/usr/bin/env python3
"""Zero-dependency installer and rule exporter for agy-multi-model-playbook."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "skills"
RULES_ROOT = REPO_ROOT / "rules"
SUPPORTED_LANGS = ("en", "zh-CN")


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


def default_skills_dir() -> Path:
    return Path.home() / ".gemini" / "config" / "skills"


def cmd_list(_args: argparse.Namespace) -> int:
    print("Available playbook items:")
    for lang in SUPPORTED_LANGS:
        items = discover_items(lang)
        print(f"  [{lang}] {', '.join(items) if items else '(none)'}")
    return 0


def cmd_print_rules(args: argparse.Namespace) -> int:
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install standalone skills or print GEMINI.md/AGENTS.md rule blocks."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List available playbook items and languages.")
    p_list.set_defaults(func=cmd_list)

    p_rules = sub.add_parser(
        "print-rules",
        help="Print ready-to-paste rule snippets for GEMINI.md / AGENTS.md.",
    )
    p_rules.add_argument("--lang", choices=SUPPORTED_LANGS, default="en")
    p_rules.add_argument(
        "--item",
        action="append",
        help="Specific playbook item to include (repeatable; default: all).",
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

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
