<div align="center">

# `agy-multi-model-playbook`

**Lightweight, battle-tested rules and standalone skills for orchestrating Gemini (AGY Neon), Codex / GPT (Sol & Astra), and Claude (Opus) together — without review bloat or GPT-style prose contamination.**

<p>
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

<p>
  <img src="https://img.shields.io/badge/version-0.1.0-3b82f6?style=flat-square" alt="Version 0.1.0" />
  <img src="https://img.shields.io/badge/agents-Gemini%20%7C%20Codex%20%7C%20Claude-0f766e?style=flat-square" alt="Gemini, Codex, Claude" />
  <img src="https://img.shields.io/badge/delivery-Rule%20Snippet%20%2B%20Skill-8b5cf6?style=flat-square" alt="Rule Snippet + Skill" />
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-f59e0b?style=flat-square" alt="EN and zh-CN" />
  <img src="https://img.shields.io/badge/license-MIT-64748b?style=flat-square" alt="MIT License" />
</p>

<p>
  <a href="#why-this-playbook">Why This Playbook</a> ·
  <a href="#playbook-modules">Modules</a> ·
  <a href="#rule-snippet-vs-standalone-skill">Rule vs Skill</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#repository-layout">Layout</a> ·
  <a href="#related-projects">Related Projects</a>
</p>

</div>

<p align="center">
  <img src="assets/diagrams/en/overview.svg" alt="AGY Multi-Model Playbook Overview: Division of Labor and Anti-GPT Style Firewall" width="100%" />
</p>

---

## Why This Playbook

Running a multi-model setup every day — using **Gemini (AGY Neon)** as the lead session alongside **Codex / GPT (Sol & Astra)** for coding/auditing and **Claude (Opus)** for high-level architecture — solves a lot of single-model weaknesses, but reliably introduces two new failure modes:

1. **Role blur and review bloat**: Without clear boundaries, Codex reviewers try to redesign the whole system or inject defensive over-strictness, Claude burns quota reading raw logs, and the lead session rubber-stamps conflicting feedback instead of adjudicating cleanly.
2. **Cross-model style contamination**: Gemini's own natural voice is already clear and readable. Yet when it continuously ingests Codex/GPT worker logs, progress notes, and audit docs, it subconsciously absorbs GPT's worst habits — telegraphic shorthand, dense single-word jargon, flat detail dumps, and bare commit hashes without context — turning user-facing updates hard to read.

This repository packages practical, compact playbooks for these recurring multi-model issues. Every item ships in **English and Simplified Chinese**, and in **two lightweight forms**: a drop-in rule snippet for `GEMINI.md` / `AGENTS.md` and a single-file standalone `SKILL.md`.

---

## Playbook Modules

| Module | What It Solves | Drop-in Rule | Standalone Skill |
| --- | --- | --- | --- |
| **`multi-model-division`** | Clear ownership across Gemini (lead & final adjudicator), Codex Sol (execution/experiments), Codex Astra (pre-design facts & bounded hard-bug review), and Claude Opus (low-frequency architecture tradeoffs), with strict on-demand discipline | [EN](rules/en/multi-model-division.md) · [中文](rules/zh-CN/multi-model-division.md) | [EN](skills/en/multi-model-division/SKILL.md) · [中文](skills/zh-CN/multi-model-division/SKILL.md) |
| **`clean-voice-reporting`** | Style firewall that protects the lead model's natural human voice from GPT/Codex telegraphic prose contamination when summarizing logs, progress, or technical findings | [EN](rules/en/clean-voice-reporting.md) · [中文](rules/zh-CN/clean-voice-reporting.md) | [EN](skills/en/clean-voice-reporting/SKILL.md) · [中文](skills/zh-CN/clean-voice-reporting/SKILL.md) |

### 1. `multi-model-division`

- **Lead & Adjudicator (Gemini / AGY Neon)**: Owns user alignment, main design authorship, clear reporting, and final filtering of all external review feedback.
- **Execution & Detail Audit (Codex Sol & Astra)**:
  - **Sol** handles large-scale coding, tests, and long-running experiments.
  - **Astra** coordinates pre-design fact gathering (dispatching parallel Sol subagents) and on-demand source-level hard-bug audits — explicitly constrained **not** to redesign the approach or add unjustified over-strictness.
- **High-Level Sparring (Claude Opus, Low-Frequency)**: Reserved for architectural soundness and abstraction cleanliness, fed only a distilled, self-contained brief with **2–4 concrete tradeoff questions**.
- **On-Demand Discipline**: Neither Astra reviews nor Claude sessions fire automatically; propose them when valuable, run on approval, and release workers promptly.

### 2. `clean-voice-reporting`

- **Don't over-script Gemini's personality**: Its baseline voice is already good. The goal is simply to stop it from imitating Codex/GPT worker outputs.
- **Filter out GPT/Codex anti-patterns**: Telegraphic compression, cryptic shorthand, flat detail dumps with no hierarchy, bare commit hashes/codes as sentence subjects, and performative jargon.
- **Reinforce readable habits**: Verdict first, clear causal chain (*baseline -> bottleneck -> change -> observed result*), tangible numbers, and noisy paths/hashes pushed to citations.

---

## Rule Snippet vs Standalone Skill

Both forms express the same principles and stay intentionally concise. **Pick one form per module rather than enabling both at the same time** — keeping a rule always-on in `GEMINI.md` while also installing the matching skill can cause the agent to make an extra `SKILL.md` read for guidance it already has in context.

| Form | Best For | Length & Behavior |
| --- | --- | --- |
| **Rule Snippet (`rules/`)** | Heavy daily multi-model users (`~/.gemini/GEMINI.md` or `AGENTS.md`) | ~15–20 lines; always active with minimal token overhead and zero extra tool calls |
| **Standalone Skill (`skills/`)** | Occasional use or keeping global rules minimal (`~/.gemini/config/skills/`) | Single compact `SKILL.md` (~35–50 lines) loaded on demand, with tables and before/after examples |

---

## Quick Start

### Option A: Copy Rules Directly into `GEMINI.md` / `AGENTS.md`

Print ready-to-paste rule blocks to stdout (zero third-party dependencies, Python 3.9+):

```bash
git clone https://github.com/xukp20/agy-multi-model-playbook.git
cd agy-multi-model-playbook

# Print all English rules (or use --lang zh-CN)
python3 scripts/install.py print-rules --lang en

# Print a single module
python3 scripts/install.py print-rules --lang en --item clean-voice-reporting
```

### Option B: Install Standalone Skills into AGY (`~/.gemini/config/skills/`)

```bash
# Symlink all English skills into ~/.gemini/config/skills/
python3 scripts/install.py install-skills --lang en

# Or install Simplified Chinese skills (use --force to switch language)
python3 scripts/install.py install-skills --lang zh-CN

# Copy mode (useful on Windows without symlink privileges, or custom skills dir)
python3 scripts/install.py install-skills --lang en --mode copy --skills-dir ~/.gemini/config/skills

# Preview without writing, or uninstall cleanly
python3 scripts/install.py install-skills --lang en --dry-run
python3 scripts/install.py uninstall-skills --lang en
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
├── rules/
│   ├── en/
│   │   ├── multi-model-division.md
│   │   └── clean-voice-reporting.md
│   └── zh-CN/
│       ├── multi-model-division.md
│       └── clean-voice-reporting.md
├── skills/
│   ├── en/
│   │   ├── multi-model-division/SKILL.md
│   │   └── clean-voice-reporting/SKILL.md
│   └── zh-CN/
│       ├── multi-model-division/SKILL.md
│       └── clean-voice-reporting/SKILL.md
├── scripts/install.py
└── tests/test_install.py
```

### Verify Locally

```bash
python3 -m unittest discover -s tests -v
```

---

## Related Projects

This playbook pairs naturally with two companion tools in the same workflow:

- [`codex-provider-runtime`](https://github.com/xukp20/codex-provider-runtime) — Symmetric local/multi-node agent bus (`mail` + `inbox` doorbells) and native Codex task runtime that lets Gemini/AGY or Claude drive local Codex sessions cleanly.
- [`agy-lens`](https://github.com/xukp20/agy-lens) — Local-first, strictly read-only telemetry sidecar for Antigravity Desktop & CLI (context breakdown, prompt cache diagnostics, quota alignment, cost & speed).

---

## Future Expansion

This repository is structured to grow organically as new multi-model lessons solidify — potential future modules include terminal-safe Markdown formatting rules for CLI agents, cross-session handoff checklists, and quota-aware subagent policies.

<p align="center">
  Released under the <a href="LICENSE">MIT License</a>.
</p>
