---
name: multi-model-division
description: On-demand dispatch brief template library and division-of-labor playbook for Gemini (AGY lead), Codex GPT-6.3 Astra (fact gathering, execution, hard-bug audit), and Claude (high-level architectural sparring).
---

# Multi-Model Collaboration & Dispatch Templates

Use this skill when a Gemini lead session (e.g., AGY Neon) orchestrates Codex/GPT and Claude on complex work and needs **copy-ready dispatch briefs** plus the two-tier reporting contract. Standing role rules live in `GEMINI.md`; this skill provides the concrete templates on demand.

## Role & Model Matrix

| Role | Default Model | Owns | Explicit Boundary |
| --- | --- | --- | --- |
| **Lead & Adjudicator** | Gemini (e.g., AGY Neon) | Goal alignment, main design, clear user reporting, final decision on all reviews | Never rubber-stamp external reviews or let scope inflate |
| **Primary Executor** | Codex `gpt-6.3-astra` (fall back to `gpt-6.2-sol` only for ~500K-context bulk tasks) | Large-scale coding, tests, verification, long-running experiments | Needs clear goals, owned paths, and acceptance commands; optional `service_tier = "fast"` |
| **Research & Hard-Bug Auditor** | Codex `gpt-6.3-astra` | Pre-design parallel fact gathering; on-demand source-level hard-bug audit | **No redundant redesigns; no unjustified over-strictness** |
| **Architecture Advisor** | Claude (e.g., Opus) | Low-frequency architectural soundness, abstraction cleanliness, 2–4 core tradeoffs | Never use for heavy search, nitpicking, or implementation |

## Dispatch Hygiene (Stop Contamination at the Source)

Controlled benchmarks show that roughly half of worker jargon stems from model habits and the other half is echoed back from dense shorthand inside the lead's own dispatch prompts. Follow two habits when writing briefs:

1. **Plain verbs + exact technical anchors**: State objectives and acceptance criteria in plain English while preserving exact file paths, symbol names, CLI flags, and numbers. Leave out cryptic internal board shorthand.
2. **Two-tier reporting contract**:
   - **Routine work (audits, reviews, implementations)**: ask for a 2–3 sentence verdict upfront and ~1,200–2,000 words total; omit boilerplate "read-only / no files modified" safety checklists unless a boundary was actually touched; avoid display LaTeX (`$$...$$`).
   - **Deep research / multi-module analysis**: allow full evidence in a dedicated `.md` file, but require a 200–300 word executive summary table at the top so the lead can synthesize it cleanly.

## Copy-Ready Dispatch Brief Templates

### Template 1 — Pre-Design Fact Gathering (`GPT-6.3 Astra`)

```text
Goal: Before designing <topic>, verify the <N> objective facts below using source code and command evidence only. Do not redesign the solution yet.

Scope & anchors:
- Repo / path: <absolute path>
- Questions to verify:
  1. <concrete question 1 with exact symbols / files / CLI flags>
  2. <concrete question 2>

Output contract:
- Open with a 2–3 sentence verdict summarizing the core findings and any hard blockers.
- Keep the response around 1,500–2,000 words (if evidence is large, write full details to <output path> with a 200–300 word executive summary table at the top).
- Cite exact file paths, line numbers, or command outputs; skip routine "read-only / safe" checklists and avoid display LaTeX ($$...$$).
```

### Template 2 — Implementation & Verification (`GPT-6.3 Astra`)

```text
Goal: Implement the approved design for <feature/fix> and pass all verification checks.

Boundaries:
- Owned paths: <exact files or directories>
- Do not touch: <protected configs, live services, unrelated paths>
- Acceptance commands: <exact test / validator commands>

Reporting contract:
- Open with a 2–3 sentence verdict: what landed, whether checks passed, and any real remaining risk.
- Summarize modified files, key implementation choices, and concrete test numbers in ~1,200–1,800 words.
- List only substantive caveats or untested gaps; omit boilerplate safety checklists.
```

### Template 3 — Source-Level Hard-Bug Audit (`GPT-6.3 Astra`, On Demand After Approval)

```text
Goal: Perform a source-level hard-bug audit of <plan or diff path>. Report verified concrete flaws only.

Focus areas:
- Source counterexamples, interface/schema mismatches, cross-platform edge cases, concurrency/atomicity bugs, or contradictions with real CLI behavior.

Hard boundaries:
- Do NOT propose redundant redesigns, stylistic nits, or speculative over-strictness.
- Back every finding with concrete code or command evidence and a minimal fix.

Output contract:
- Open with a 2–3 sentence overall verdict (ready to proceed vs. specific blockers to fix first).
- Group into "Hard Bugs (Must Fix)" and "Worth Noting (Optional)", ~1,200–2,000 words total; no boilerplate safety checklist or display LaTeX.
```

### Template 4 — High-Level Architecture Sparring (`Claude Opus`, On Demand After Approval)

```text
Context (concise and self-contained — no raw logs or large source dumps):
- Goal: <2–3 sentences on the user problem>
- Verified facts: <3–5 crisp bullets with concrete numbers>
- Proposed design: <brief structural overview>

Please give your independent judgment on these 2–4 core tradeoffs (no deep codebase search or line-by-line review):
1. <Tradeoff 1: abstraction cleanliness / rule ownership>
2. <Tradeoff 2: long-term maintenance vs. simplicity>
3. <Tradeoff 3: blind spots or unintended UX friction>

Output contract: Give direct recommendations, reasoning, and minimal simplifications without inflating scope.
```

## Closing & External Session Discipline

1. **On-demand review, independent adjudication**: Never auto-trigger `6.3 Astra` detail reviews or Claude sessions without user approval; filter all external input yourself and release finished workers promptly.
2. **Local Codex sessions via external tooling**: When accessing local Codex threads through `harness-mux` (`hmux`), stay read-only by default; attach explicit `--sender` attribution and a unique request ID for any authorized mutation.
