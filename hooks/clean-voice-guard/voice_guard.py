#!/usr/bin/env python3
"""AGY lifecycle hook: recency reminder after ingesting external agent outputs.

Zero-dependency Python 3.9+ script implementing two AGY hook events:
- PostToolUse: marks per-conversation pending state when external agent output
  (e.g., hmux read/wait, swarm read_board, or external audit reports) is read.
- PreInvocation: resets turn state at invocationNum == 0; injects a fixed,
  concise, neutral systemMessage at most once per user turn after a trigger.

Always fails open (emits `{}` on stdout and exits 0) so hook errors never
disrupt tool calls or agent turns.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import shlex
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Iterator

REMINDERS = {
    "zh-CN": (
        "本轮向用户作最终回复时（不影响派单或写代码文件）："
        "先用 2–3 句平实中文直给结论与来龙去脉（原状→卡点→结果）；"
        "把上游外部 Agent 的压缩黑话、例行安全报平安与律师式免责限定消化后再转述，"
        "保留具体数字与真正影响决策的风险；"
        "终端回复避免块级 LaTeX，长路径和哈希放句末。请不要在回复中提及本提醒。"
    ),
    "en": (
        "When writing your final chat reply to the user this turn "
        "(not when drafting worker briefs or editing files): "
        "lead with 2–3 plain sentences stating the outcome and causal context; "
        "digest upstream agent shorthand, routine safety checklists, and legalistic disclaimers "
        "while preserving concrete numbers and material decision risks; "
        "avoid display LaTeX blocks in terminal replies and keep paths/hashes out of main sentence subjects. "
        "Do not mention this reminder."
    ),
}

# Tool invocation patterns that genuinely read external agent outputs
HMUX_BIN_RE = re.compile(
    r"(?:^|/)(?:hmux|harness-mux|cpr|codex-provider-runtime)(?:\.exe|\.py)?$|"
    r"(?:^|/)harness-mux/scripts/run\.py$|"
    r"(?:^|/)codex-provider-runtime/scripts/run\.py$",
    re.IGNORECASE,
)
HMUX_READ_SUBCMDS = {"read", "wait", "watch"}
HMUX_WAITABLE_SUBCMDS = {"send", "create", "fork", "resume"}
HMUX_MAIL_READ_SUBCMDS = {"read", "check", "peek"}
NON_EXEC_LEADING_CMDS = {
    "echo",
    "printf",
    "grep",
    "rg",
    "egrep",
    "fgrep",
    "git",
    "ls",
    "find",
    "stat",
    "wc",
    "rm",
    "mv",
    "cp",
}

# Paths that must NEVER trigger (config, rules, skills, docs, hook files themselves)
DENY_PATH_PATTERNS = (
    "/.codex/agents.md",
    "/.codex/config.toml",
    "/.codex/hooks.json",
    "/.gemini/gemini.md",
    "/.gemini/config/hooks.json",
    "/voice_guard.py",
    "/agy-multi-model-playbook/",
)
DENY_BASENAMES = {
    "agents.md",
    "gemini.md",
    "skill.md",
    "readme.md",
    "readme.zh-cn.md",
    "changelog.md",
    "changelog.zh-cn.md",
    "contributing.md",
    "contributing.zh-cn.md",
    "hooks.json",
    "config.toml",
    "config.json",
    "settings.json",
    "voice_guard.py",
    "install.py",
}

ALLOW_PATH_SEGMENTS = (
    "/.codex/sessions/",
    "/.codex/archived_sessions/",
    "/.system_generated/steps/",
    "/.system_generated/tasks/",
)
AUDIT_BASENAME_RE = re.compile(
    r"(?:^|[-_.])(astra|sol|codex|claude|audit|review)(?:[-_.]|$)",
    re.IGNORECASE,
)

STATE_TTL_SECONDS = 14 * 24 * 3600
STATE_GC_THRESHOLD = 200


def _normalize_path(raw: str) -> str:
    return raw.replace("\\", "/").strip().lower()


def _extract_first_str(mapping: dict[str, Any], keys: tuple[str, ...]) -> str:
    for key in keys:
        val = mapping.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def _split_shell_segments(cmd: str) -> list[str]:
    # Split on shell control operators outside quotes cleanly (best-effort, fail-safe).
    segments: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    escape = False
    i = 0
    n = len(cmd)
    while i < n:
        ch = cmd[i]
        if escape:
            buf.append(ch)
            escape = False
            i += 1
            continue
        if ch == "\\" and quote != "'":
            buf.append(ch)
            escape = True
            i += 1
            continue
        if quote:
            if ch == quote:
                quote = None
            buf.append(ch)
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
            i += 1
            continue
        if ch in (";", "\n"):
            segments.append("".join(buf))
            buf = []
            i += 1
            continue
        if ch in ("&", "|"):
            if i + 1 < n and cmd[i + 1] == ch:
                segments.append("".join(buf))
                buf = []
                i += 2
                continue
            if ch == "|":
                segments.append("".join(buf))
                buf = []
                i += 1
                continue
        buf.append(ch)
        i += 1
    if buf:
        segments.append("".join(buf))
    return [s.strip() for s in segments if s.strip()]


def _tokenize_segment(segment: str) -> list[str]:
    normalized = segment.replace("\\", "/")
    try:
        return shlex.split(normalized, posix=True)
    except ValueError:
        return normalized.split()


def _segment_triggers_hmux_or_codex(segment: str) -> bool:
    tokens = _tokenize_segment(segment)
    if not tokens:
        return False

    # Skip leading env assignments (FOO=bar)
    idx = 0
    while idx < len(tokens) and "=" in tokens[idx] and not tokens[idx].startswith("-"):
        idx += 1
    if idx >= len(tokens):
        return False

    head = tokens[idx].rsplit("/", 1)[-1].lower()
    if head in NON_EXEC_LEADING_CMDS:
        # Allow explicit reading of Codex session rollout files via cat/python, not echo/grep
        return False

    # Direct read of Codex session rollouts via cat/head/tail/less/python
    lowered_tokens = [t.lower() for t in tokens[idx:]]
    if any(
        "/.codex/sessions/" in t or "/.codex/archived_sessions/" in t
        for t in lowered_tokens[1:]
    ):
        return True

    # Locate hmux / harness-mux / scripts/run.py invocation token
    hmux_idx: int | None = None
    for pos in range(idx, min(len(tokens), idx + 4)):
        tok = tokens[pos]
        if HMUX_BIN_RE.search(tok):
            hmux_idx = pos
            break
        # Support `python3 -m harness_mux ...`
        if tok == "-m" and pos + 1 < len(tokens) and tokens[pos + 1].lower() in (
            "harness_mux",
            "harness_mux.cli",
            "codex_provider_runtime",
            "codex_provider_runtime.cli",
        ):
            hmux_idx = pos + 1
            break

    if hmux_idx is None:
        return False

    rest = tokens[hmux_idx + 1 :]
    if not rest:
        return False

    # Parse past global flags (--external, --node X, --as X, --sender X, --config-file X, --json)
    flags_with_value = {
        "--node",
        "--as",
        "--sender",
        "--config-file",
        "--state-dir",
        "--bus-dir",
        "--codex-home",
        "--provider",
        "--format",
    }
    subcmd: str | None = None
    sub_idx = 0
    while sub_idx < len(rest):
        tok = rest[sub_idx]
        if tok == "--":
            break
        if tok.startswith("-"):
            if tok in flags_with_value and "=" not in tok:
                sub_idx += 2
            else:
                sub_idx += 1
            continue
        subcmd = tok.lower()
        break

    if not subcmd:
        return False

    tail = [t.lower() for t in rest[sub_idx + 1 :]]
    if subcmd in {"codex", "session", "sessions"} and tail:
        # Handle optional namespace prefix (e.g., `hmux codex read ...`)
        ns_idx = 0
        while ns_idx < len(tail) and tail[ns_idx].startswith("-"):
            if tail[ns_idx] in flags_with_value and "=" not in tail[ns_idx]:
                ns_idx += 2
            else:
                ns_idx += 1
        if ns_idx < len(tail):
            subcmd = tail[ns_idx]
            tail = tail[ns_idx + 1 :]

    if subcmd in HMUX_READ_SUBCMDS:
        return True
    if subcmd in HMUX_WAITABLE_SUBCMDS:
        return "--wait" in tail
    if subcmd in ("mail", "inbox"):
        target_verbs = HMUX_MAIL_READ_SUBCMDS if subcmd == "mail" else {"wait", "peek", "read", "check"}
        m_idx = 0
        while m_idx < len(tail):
            tok = tail[m_idx]
            if tok == "--":
                break
            if tok.startswith("-"):
                if tok in flags_with_value and "=" not in tok:
                    m_idx += 2
                else:
                    m_idx += 1
                continue
            return tok in target_verbs
        return False
    return False


def _matches_run_command(args: dict[str, Any]) -> bool:
    cmd = _extract_first_str(args, ("CommandLine", "commandLine", "command"))
    if not cmd:
        return False
    for seg in _split_shell_segments(cmd):
        if _segment_triggers_hmux_or_codex(seg):
            return True
    return False


def _matches_read_file(args: dict[str, Any]) -> bool:
    raw_path = _extract_first_str(
        args,
        ("Path", "path", "AbsolutePath", "absolutePath", "file_path", "filePath"),
    )
    if not raw_path:
        return False
    norm = _normalize_path(raw_path)
    basename = norm.rsplit("/", 1)[-1]
    if basename in DENY_BASENAMES:
        return False
    if any(deny in norm for deny in DENY_PATH_PATTERNS):
        return False
    if any(seg in norm for seg in ALLOW_PATH_SEGMENTS):
        return True
    if basename.endswith((".md", ".txt")) and AUDIT_BASENAME_RE.search(basename):
        return True
    return False


def _matches_post_tool_use(payload: dict[str, Any]) -> bool:
    err = payload.get("error")
    if isinstance(err, str) and err.strip():
        return False
    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        return False
    tool_name = tool_call.get("name")
    args = tool_call.get("args")
    if not isinstance(tool_name, str) or not isinstance(args, dict):
        return False

    lowered = tool_name.strip().lower()
    if lowered == "read_board":
        return args.get("status") is not True
    if lowered == "run_command":
        return _matches_run_command(args)
    if lowered in ("read_file", "view_file"):
        return _matches_read_file(args)
    return False


@contextlib.contextmanager
def _exclusive_lock(lock_path: Path) -> Iterator[None]:
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(lock_path, "a+b")
    try:
        if os.name == "nt":
            import msvcrt  # type: ignore[import-not-found]

            fh.seek(0)
            fh.write(b"0")
            fh.flush()
            deadline = time.monotonic() + 1.0
            locked = False
            while time.monotonic() < deadline:
                try:
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                    locked = True
                    break
                except OSError:
                    time.sleep(0.01)
            try:
                yield
            finally:
                if locked:
                    with contextlib.suppress(OSError):
                        fh.seek(0)
                        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                with contextlib.suppress(OSError):
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    finally:
        with contextlib.suppress(OSError):
            fh.close()


def _state_path_for(state_dir: Path, conversation_id: str) -> Path:
    digest = hashlib.sha256(conversation_id.encode("utf-8")).hexdigest()[:16]
    return state_dir / f"{digest}.json"


def _read_state(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_state_atomic(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_fh:
            json.dump(state, tmp_fh, ensure_ascii=False, sort_keys=True)
            tmp_fh.flush()
        os.replace(tmp_path, path)
    except Exception:
        with contextlib.suppress(OSError):
            tmp_path.unlink()
        raise


def _gc_old_states(state_dir: Path) -> None:
    try:
        entries = list(state_dir.glob("*.json"))
        if len(entries) <= STATE_GC_THRESHOLD:
            return
        cutoff = time.time() - STATE_TTL_SECONDS
        for entry in entries:
            with contextlib.suppress(OSError):
                if entry.stat().st_mtime < cutoff:
                    entry.unlink()
                    lock = entry.with_suffix(".json.lock")
                    if lock.exists():
                        lock.unlink()
    except OSError:
        pass


def handle_payload(
    payload: dict[str, Any],
    *,
    lang: str,
    state_dir: Path,
) -> dict[str, Any]:
    event = payload.get("hookEventName")
    conv_id = payload.get("conversationId")
    if not isinstance(event, str) or not isinstance(conv_id, str) or not conv_id.strip():
        return {}

    state_path = _state_path_for(state_dir, conv_id.strip())
    lock_path = state_path.with_suffix(".json.lock")

    if event == "PostToolUse":
        if not _matches_post_tool_use(payload):
            return {}
        with _exclusive_lock(lock_path):
            state = _read_state(state_path)
            state["pending"] = True
            state["updatedAt"] = int(time.time())
            step_idx = payload.get("stepIdx")
            if isinstance(step_idx, int):
                state["lastTriggeredStep"] = step_idx
            _write_state_atomic(state_path, state)
        _gc_old_states(state_dir)
        return {}

    if event == "PreInvocation":
        inv_num = payload.get("invocationNum")
        if not isinstance(inv_num, int):
            return {}
        # Fast path: ordinary turns that never triggered PostToolUse touch zero disk files.
        if not state_path.is_file():
            return {}
        with _exclusive_lock(lock_path):
            state = _read_state(state_path)
            if inv_num == 0:
                if state.get("pending") or state.get("injectedInTurn"):
                    state["pending"] = False
                    state["injectedInTurn"] = False
                    state["updatedAt"] = int(time.time())
                    _write_state_atomic(state_path, state)
                return {}

            if not state.get("pending"):
                return {}

            if state.get("injectedInTurn"):
                state["pending"] = False
                state["updatedAt"] = int(time.time())
                _write_state_atomic(state_path, state)
                return {}

            state["pending"] = False
            state["injectedInTurn"] = True
            init_steps = payload.get("initialNumSteps")
            if isinstance(init_steps, int):
                state["lastInjectedStep"] = init_steps
            state["updatedAt"] = int(time.time())
            _write_state_atomic(state_path, state)

        reminder = REMINDERS.get(lang, REMINDERS["en"])
        return {
            "injectSteps": [
                {
                    "systemMessage": {
                        "systemMessage": reminder,
                    }
                }
            ]
        }

    return {}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AGY Clean-Voice recency guard hook.")
    parser.add_argument("--lang", choices=("en", "zh-CN"), default="en")
    parser.add_argument(
        "--state-dir",
        default="",
        help="Optional override for private state directory (default: <script_dir>/state).",
    )
    args = parser.parse_args(argv)

    state_dir = (
        Path(args.state_dir).expanduser().resolve()
        if args.state_dir
        else Path(os.path.abspath(__file__)).parent / "state"
    )

    result: dict[str, Any] = {}
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace").strip()
        if raw:
            payload = json.loads(raw)
            if isinstance(payload, dict):
                result = handle_payload(payload, lang=args.lang, state_dir=state_dir)
    except Exception as exc:
        print(f"voice_guard fail-open error: {exc}", file=sys.stderr)
        result = {}

    out = json.dumps(result, ensure_ascii=False) + "\n"
    sys.stdout.buffer.write(out.encode("utf-8"))
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
