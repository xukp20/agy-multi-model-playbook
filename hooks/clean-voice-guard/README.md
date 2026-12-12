# `clean-voice-guard` AGY Lifecycle Hook

A lightweight, zero-dependency Antigravity (AGY) lifecycle hook that prevents long-session recency decay after the lead model reads Codex/GPT or swarm worker outputs.

## How It Works

1. **`PostToolUse`** (`^(run_command|read_file|view_file|read_board)$`):
   - Inspects completed tool calls (ignoring failed calls with non-empty `error`).
   - Sets a private per-conversation `pending` flag **only** when the call reads external agent outputs:
     - `hmux` / `harness-mux` / `codex-provider-runtime` `read`, `wait`, `watch`, `mail read/check/peek`, `inbox wait/peek/read/check`, or `send`/`create`/`fork`/`resume` with `--wait` (non-waiting dispatches do not trigger).
     - Swarm `read_board` (excluding `status: true`).
     - Reading `.codex/sessions/`, `.codex/archived_sessions/`, `.system_generated/steps/` or `tasks/` outputs, or explicit external-agent audit/review `.md`/`.txt` artifacts (explicitly excluding config/instruction files such as `.codex/AGENTS.md`, `GEMINI.md`, `SKILL.md`, and `README.md`).
   - Always outputs `{}` (never modifies tool output).
2. **`PreInvocation`**:
   - At `invocationNum == 0` (start of a new user turn), clears any stale `pending` flag and resets `injectedInTurn` so reminders never leak across turns.
   - At `invocationNum > 0`, if `pending` is set and the hook has not yet reminded during this user turn, injects a single fixed 3-line `systemMessage` reminder right before the model writes its response, and marks `injectedInTurn = true` (at most **once per user turn**).
   - Ordinary coding or chat turns incur **zero injected tokens**.

## Performance & Safety

- Pure Python 3.9+ standard library; measured startup + JSON round-trip on Linux is ~35–45 ms when invoked.
- State files live in `<hook_script_dir>/state/` (never inside user `artifactDirectoryPath/scratch/`), protected by per-conversation file locks and atomic temp-file replacement.
- Strictly fails open: any malformed stdin or I/O error logs to `stderr`, writes `{}` to `stdout`, and exits `0`.

## Install / Uninstall

```bash
# Preview installation into ~/.gemini/config/hooks.json
python3 scripts/install.py install-hooks --lang zh-CN --dry-run

# Install (safely merges the "agy-clean-voice-guard" key into hooks.json)
python3 scripts/install.py install-hooks --lang zh-CN

# Remove cleanly without touching other hooks
python3 scripts/install.py uninstall-hooks
```
