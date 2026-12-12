<div align="center">

# `agy-multi-model-playbook`

**Lightweight, battle-tested rules, an AGY lifecycle hook, Codex reporting defaults, and on-demand skills for orchestrating Gemini (AGY Neon), Codex / GPT (`GPT-6.3 Astra`), and Claude (Opus) together — without review bloat or style contamination.**

<p>
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

<p>
  <img src="https://img.shields.io/badge/version-0.2.0-3b82f6?style=flat-square" alt="Version 0.2.0" />
  <img src="https://img.shields.io/badge/agents-Gemini%20%7C%20Codex%20%7C%20Claude-0f766e?style=flat-square" alt="Gemini, Codex, Claude" />
  <img src="https://img.shields.io/badge/delivery-Rules%20%2B%20Hook%20%2B%20Skills-8b5cf6?style=flat-square" alt="Rules + Hook + Skills" />
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-f59e0b?style=flat-square" alt="EN and zh-CN" />
  <img src="https://img.shields.io/badge/license-MIT-64748b?style=flat-square" alt="MIT License" />
</p>

<p>
  <a href="#why-this-playbook">Why This Playbook</a> ·
  <a href="#four-layer-architecture">4-Layer Architecture</a> ·
  <a href="#playbook-modules">Modules</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#repository-layout">Layout</a> ·
  <a href="#related-projects">Related Projects</a>
</p>

</div>

<p align="center">
  <img src="assets/diagrams/en/overview.svg" alt="AGY Multi-Model Playbook Overview: 4-Layer Anti-Contamination Architecture" width="100%" />
</p>

---

## Why This Playbook

Running a daily multi-model workflow — **Gemini (AGY Neon)** as the lead session alongside **Codex / GPT (`GPT-6.3 Astra`)** for execution/auditing and **Claude (Opus)** for high-level architecture — solves single-model blind spots, but reliably triggers three recurring failure modes:

1. **Role blur & review bloat**: Without crisp boundaries, Codex reviewers propose redundant redesigns or defensive over-strictness, Claude burns quota reading raw logs, and the lead rubber-stamps conflicting feedback.
2. **Bidirectional style contamination**: Controlled benchmarks across `gpt-6.3-astra`, `gpt-6.2-astra`, and `gpt-6.2-sol` showed two distinct risks: older models compress prose into dense telegraphic jargon (often echoed from cryptic dispatch prompts), while newer `6.3 Astra` eliminates unreadable walls of text yet still tends to over-write 10K–20K monographs stuffed with lawyer-style disclaimers and display LaTeX (`$$...$$`).
3. **Long-session recency decay**: Even when anti-contamination rules sit in `GEMINI.md`, after dozens of tool calls reading worker logs and audit files, the lead model can lose recency focus on static top-of-context instructions unless nudged right before replying.

`v0.2.0` addresses all three with a **clean, single-source-of-truth 4-layer architecture** (no duplicated rules across layers), shipped in **English and Simplified Chinese** with a zero-dependency Python installer.

---

## Four-Layer Architecture

Unlike `v0.1.0` (where rules and skills overlapped), every layer in `v0.2.0` owns one distinct responsibility and works **together** cleanly:

| Layer | File / Target | Single Responsibility |
| --- | --- | --- |
| **1. Upstream Source Hygiene** | `codex/{en,zh-CN}/AGENTS-reporting.md` -> `~/.codex/AGENTS.md` | 4 soft Codex defaults: lead with verdict, scale length to task weight, substantive caveats only, avoid display LaTeX. Export-only (`print-rules --target codex`). |
| **2. Standing Lead Rules** | `rules/{en,zh-CN}/*.md` -> `~/.gemini/GEMINI.md` | Always-on division of labor (`GPT-6.3 Astra` default), plain-verb dispatch hygiene + two-tier output contract, and 5 authoritative lead-side reporting rules. |
| **3. Recency Guard Hook** | `hooks/clean-voice-guard/voice_guard.py` -> `~/.gemini/config/hooks.json` | Fires `PostToolUse` + `PreInvocation` only after reading external agent logs/audits/swarm posts; injects a fixed 3-line neutral reminder **at most once per user turn** (~35–45 ms when invoked; zero injected tokens on normal turns). |
| **4. On-Demand Skills** | `skills/{en,zh-CN}/*/SKILL.md` -> `~/.gemini/config/skills/` | Complementary on-demand tools: `multi-model-division` provides 4 copy-ready dispatch brief templates; `clean-voice-reporting` activates on `/clean-voice-reporting` or external/public/weekly writeups. |

---

## Playbook Modules

| Module | What It Provides | Standing Rule | On-Demand Skill |
| --- | --- | --- | --- |
| **`multi-model-division`** | Ownership across Gemini (lead & adjudicator), Codex `GPT-6.3 Astra` (execution, fact gathering, bounded hard-bug audit; `6.2 Sol` optional ~500K fallback), and Claude Opus (2–4 architectural tradeoffs), plus Dispatch Hygiene & Two-Tier Reporting Contract | [EN](rules/en/multi-model-division.md) · [中文](rules/zh-CN/multi-model-division.md) | [EN](skills/en/multi-model-division/SKILL.md) · [中文](skills/zh-CN/multi-model-division/SKILL.md) |
| **`clean-voice-reporting`** | 5-point lead-side style firewall (raw-material synthesis, causal chain, metadata out of subjects, strip defensive disclaimers, no raw monographs or `$$...$$`) + external/public de-internalization polish skill | [EN](rules/en/clean-voice-reporting.md) · [中文](rules/zh-CN/clean-voice-reporting.md) | [EN](skills/en/clean-voice-reporting/SKILL.md) · [中文](skills/zh-CN/clean-voice-reporting/SKILL.md) |
| **`codex/AGENTS-reporting`** | 4 soft upstream defaults for `~/.codex/AGENTS.md` (export-only, never auto-overwrites user config) | [EN](codex/en/AGENTS-reporting.md) · [中文](codex/zh-CN/AGENTS-reporting.md) | — |
| **`agy-clean-voice-guard`** | Zero-dependency AGY `hooks.json` recency guard (`PostToolUse` + `PreInvocation`), per-conversation file locking, once-per-turn cap, strict fail-open | [Hook README](hooks/clean-voice-guard/README.md) | — |

---

## Quick Start

Zero third-party dependencies (Python 3.9+):

```bash
git clone https://github.com/xukp20/agy-multi-model-playbook.git
cd agy-multi-model-playbook

# Inspect all modules, Codex defaults, and hooks
python3 scripts/install.py list
```

### 1. Export Standing Rules for `GEMINI.md` and `~/.codex/AGENTS.md`

```bash
# Print AGY GEMINI.md rules (use --lang zh-CN for Simplified Chinese)
python3 scripts/install.py print-rules --lang en

# Print a single AGY rule module
python3 scripts/install.py print-rules --lang en --item clean-voice-reporting

# Print Codex ~/.codex/AGENTS.md reporting defaults (export-only; paste manually)
python3 scripts/install.py print-rules --target codex --lang en
```

### 2. Install the AGY Recency Guard Hook (`~/.gemini/config/hooks.json`)

Safely merges only the `"agy-clean-voice-guard"` key into `~/.gemini/config/hooks.json` while preserving all existing user hooks (and any `"enabled": false` toggle):

```bash
# Preview without touching disk
python3 scripts/install.py install-hooks --lang en --dry-run

# Install (symlink by default; use --mode copy on Windows without symlink privileges)
python3 scripts/install.py install-hooks --lang en

# Uninstall cleanly without touching other hooks
python3 scripts/install.py uninstall-hooks
```

### 3. Install On-Demand Skills (`~/.gemini/config/skills/`)

```bash
# Symlink both complementary skills (dispatch brief templates + external writeup polish)
python3 scripts/install.py install-skills --lang en

# Switch language (requires --force) or uninstall cleanly
python3 scripts/install.py install-skills --lang zh-CN --force
python3 scripts/install.py uninstall-skills --lang zh-CN
```

---

## Repository Layout

```text
agy-multi-model-playbook/
├── README.md / README.zh-CN.md
├── CONTRIBUTING.md / CONTRIBUTING.zh-CN.md
├── CHANGELOG.md
├── LICENSE
├── assets/diagrams/{en,zh-CN}/overview.svg
├── codex/
│   ├── en/AGENTS-reporting.md
│   └── zh-CN/AGENTS-reporting.md
├── hooks/
│   └── clean-voice-guard/
│       ├── README.md
│       └── voice_guard.py
├── rules/
│   ├── en/{multi-model-division,clean-voice-reporting}.md
│   └── zh-CN/{multi-model-division,clean-voice-reporting}.md
├── skills/
│   ├── en/{multi-model-division,clean-voice-reporting}/SKILL.md
│   └── zh-CN/{multi-model-division,clean-voice-reporting}/SKILL.md
├── scripts/install.py
└── tests/test_install.py
```

### Verify Locally

```bash
python3 -m unittest discover -s tests -v
```

---

## Related Projects

This playbook pairs naturally with companion tools in the same multi-agent workflow:

- [`harness-mux`](https://github.com/xukp20/codex-provider-runtime) (formerly `codex-provider-runtime`) — Symmetric local/multi-node agent bus (`mail` + `inbox` doorbells) and native Codex/CLI session multiplexer for driving local or remote workers cleanly.
- [`agy-lens`](https://github.com/xukp20/agy-lens) — Local-first, strictly read-only telemetry sidecar for Antigravity Desktop & CLI (context breakdown, prompt cache diagnostics, quota alignment, cost & speed).

<p align="center">
  Released under the <a href="LICENSE">MIT License</a>.
</p>
