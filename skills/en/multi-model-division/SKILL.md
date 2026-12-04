---
name: multi-model-division
description: Coordinate work across Gemini (AGY lead), Codex/GPT (Sol & Astra), and Claude (Opus) with clear ownership, concise briefs, on-demand review discipline, and independent final adjudication.
---

# Multi-Model Collaboration & Division of Labor

Use this workflow when a Gemini lead session (e.g., AGY Neon) orchestrates Codex/GPT workers and Claude for complex engineering or research tasks. Model names below are practical defaults and can be adapted to your environment.

## Role & Model Matrix

| Role | Default Model | Owns | Explicit Boundary |
| --- | --- | --- | --- |
| **Lead & Adjudicator** | Gemini (e.g., AGY Neon) | Goal alignment, main design, clear user reporting, final decision on all reviews | Never rubber-stamp external reviews or let scope inflate |
| **Executor** | Codex Sol | Large-scale coding, tests, verification, long-running experiments, parallel source lookups | Needs a concrete brief, owned paths, and acceptance checks |
| **Research & Detail Auditor** | Codex Astra | Pre-design fact gathering (via parallel Sol subagents); on-demand hard-bug code/spec review | **No redundant redesigns; no unjustified over-strictness** |
| **Architecture Advisor** | Claude (e.g., Opus) | Low-frequency high-level architecture, abstraction cleanliness, 2–4 core tradeoffs | Never use for heavy search, nitpicking, or implementation |

## Standard Collaboration Loop

1. **Pre-Design Fact Gathering (Optional, via Astra/Sol)**:
   - Before writing a complex plan, ask Astra to dispatch parallel Sol workers to inspect source files, verify interfaces, and collect measurements into factual notes.
   - Ask for objective evidence, not premature architectural rewrites.
2. **Design & Planning (Lead)**:
   - Synthesize the facts yourself, draft the plan, and align key goals directly with the user.
3. **On-Demand Cross-Review (Only When Approved)**:
   - Do not auto-spawn Astra detail reviews or Claude sessions by default. Propose them when the stakes justify the cost, run only after user approval (or direct request), and close/release worker sessions once finished.
   - **Briefing Astra (Detail Audit)**: Ask strictly for verified hard bugs (source counterexamples, interface/syntax mismatches, missed edge cases). Explicitly state: *"Do not redesign the overall approach or add defensive over-strictness."*
   - **Briefing Claude (High-Level Sparring)**: Distill facts and your current plan into a short, self-contained brief focused on **2–4 concrete design tradeoffs**. Never dump raw logs or large source files.
4. **Independent Adjudication & Execution**:
   - Filter all review feedback yourself: accept verified bugs and genuinely cleaner abstractions; reject theoretical edge-case bloat and low-ROI strictness.
   - Dispatch approved implementation and verification to Codex Sol with explicit scope and acceptance criteria. If driving local Codex via external tooling (e.g., `codex-provider-runtime`), stay read-only until mutations are authorized and attach explicit sender attribution.
