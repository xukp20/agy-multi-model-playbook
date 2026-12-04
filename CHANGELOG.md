# Changelog

All notable changes to `agy-multi-model-playbook` are documented here.

## [0.1.0] - 2026-12-04

### Added

- **Module 1 — `multi-model-division`** (`en` + `zh-CN`): compact drop-in rule snippet (`rules/*/multi-model-division.md`) and standalone Agent Skill (`skills/*/multi-model-division/SKILL.md`) defining role boundaries across Gemini (AGY lead & adjudicator), Codex/GPT (Sol execution & Astra pre-design research / bounded hard-bug review), and Claude (Opus low-frequency architectural sparring).
- **Module 2 — `clean-voice-reporting`** (`en` + `zh-CN`): compact drop-in rule snippet (`rules/*/clean-voice-reporting.md`) and standalone Agent Skill (`skills/*/clean-voice-reporting/SKILL.md`) acting as a style firewall to protect the lead model's natural voice from GPT/Codex telegraphic style contamination.
- **Zero-dependency CLI helper** (`scripts/install.py`) + unit tests (`tests/test_install.py`) for listing items, printing ready-to-paste rule blocks, and installing/uninstalling skills by language.
