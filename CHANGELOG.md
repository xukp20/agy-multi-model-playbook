# Changelog

All notable changes to `agy-multi-model-playbook` are documented here.

## [0.2.0] - 2026-12-12

### Added

- **Layer 1 — Codex Upstream Reporting Defaults** (`codex/{en,zh-CN}/AGENTS-reporting.md`): 4 soft, export-only defaults for `~/.codex/AGENTS.md` (verdict first, scale length to task weight, substantive caveats only, avoid display LaTeX). Accessible via `python3 scripts/install.py print-rules --target codex`.
- **Layer 3 — AGY Clean-Voice Recency Guard Hook** (`hooks/clean-voice-guard/voice_guard.py` + `README.md`): zero-dependency `PostToolUse` + `PreInvocation` lifecycle hook that detects reads of Codex/GPT outputs, audit docs, or swarm boards and injects a fixed, neutral 3-line reminder at most once per user turn, with private per-conversation file locking and strict fail-open semantics.
- **Safe Hook Lifecycle Management in `scripts/install.py`**: added `install-hooks` and `uninstall-hooks` with strict JSON parsing (rejecting malformed files and duplicate keys), safe merging that preserves unrelated user hooks and `"enabled": false`, cross-platform command quoting, atomic writes, rollback on failure, and ownership-verified uninstall.
- **On-Demand Dispatch Brief Templates** in `skills/{en,zh-CN}/multi-model-division/SKILL.md`: 4 copy-ready prompt templates (Pre-Design Fact Gathering, Implementation & Verification, Hard-Bug Audit, Claude Architecture Sparring).

### Changed

- **Default Codex Worker Model Updated to `GPT-6.3 Astra`**: updated bilingual rules, skills, READMEs, and SVG overview diagrams from the Sol/Astra split to `gpt-6.3-astra` as primary default (keeping `gpt-6.2-sol` as optional ~500K-context bulk fallback) and updated external tooling references to `harness-mux` (`hmux`).
- **Dispatch Hygiene & Two-Tier Reporting Contract**: added plain-verb + exact-anchor prompt hygiene and routine (1,200–2,000 chars/words) vs. deep research (200–300 summary table) output contracts to `rules/*/multi-model-division.md`.
- **Single-Source-of-Truth Layering**: slimmed `rules/*/clean-voice-reporting.md` to 5 authoritative lead-side rules (explicitly filtering upstream defensive disclaimers and raw monograph / display-LaTeX dumps) and narrowed `skills/*/clean-voice-reporting/SKILL.md` to explicit `/clean-voice-reporting` invocations and external/public/weekly writeups so rules, hooks, and skills complement each other cleanly.

## [0.1.0] - 2026-12-04

### Added

- **Module 1 — `multi-model-division`** (`en` + `zh-CN`): compact drop-in rule snippet (`rules/*/multi-model-division.md`) and standalone Agent Skill (`skills/*/multi-model-division/SKILL.md`) defining role boundaries across Gemini (AGY lead & adjudicator), Codex/GPT (Sol execution & Astra pre-design research / bounded hard-bug review), and Claude (Opus low-frequency architectural sparring).
- **Module 2 — `clean-voice-reporting`** (`en` + `zh-CN`): compact drop-in rule snippet (`rules/*/clean-voice-reporting.md`) and standalone Agent Skill (`skills/*/clean-voice-reporting/SKILL.md`) acting as a style firewall to protect the lead model's natural voice from GPT/Codex telegraphic style contamination.
- **Zero-dependency CLI helper** (`scripts/install.py`) + unit tests (`tests/test_install.py`) for listing items, printing ready-to-paste rule blocks, and installing/uninstalling skills by language.
