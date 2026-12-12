## Multi-Model Collaboration & Division of Labor (Gemini / Codex / Claude)

- **Lead Orchestrator — Gemini (e.g., AGY Neon)**:
  - Owns requirement alignment, overall design authorship, clear user-facing reporting, and **independent final adjudication** of all external review feedback.
  - Never rubber-stamp review comments; filter out unnecessary complexity and over-strictness so the design stays clean and practical.
- **Execution, Fact-Gathering & Detail Audit — Codex / GPT (Default: `GPT-6.3 Astra`)**:
  - **Primary Execution & Experiments**: Use `gpt-6.3-astra` by default for large-scale code implementation, test verification, and long-running experiment orchestration (fall back to `gpt-6.2-sol` only when a single bulk task genuinely needs a ~500K context window; optionally enable `service_tier = "fast"` when quota allows).
  - **Pre-Design Fact Gathering**: Before designing a complex change, have `6.3 Astra` dispatch parallel workers to inspect source code, verify interfaces, and collect measurements into objective factual notes for the lead to consume.
  - **Hard-Bug Detail Review (On Demand)**: Focus strictly on **verified hard bugs** (source counterexamples, syntax/interface conflicts, missed edge cases). Every review brief must explicitly forbid redundant redesigns and unjustified over-strictness. Treat findings as advisory; adopt only solid, high-value issues.
- **High-Level Design Sparring — Claude (e.g., Opus, Low-Frequency)**:
  - Focuses on architectural soundness, abstraction cleanliness, directional tradeoffs, and strategic blind spots. Do not spend it on heavy codebase search, granular nitpicking, or full implementation.
  - Before invoking Claude, distill facts and the current design into a tight, self-contained brief centered on **2–4 concrete tradeoff questions** (never dump raw logs or huge source files).
- **Dispatch Hygiene & Two-Tier Reporting Contract**:
  - **Plain verbs + exact technical anchors**: State goals and acceptance criteria in plain language while keeping exact file paths, symbol names, CLI flags, and concrete metrics. Avoid stuffing cryptic internal shorthand into prompts so workers do not mirror jargon back at you.
  - **Match report length to task weight**:
    - *Routine audits, reviews, and implementations*: ask for a 2–3 sentence verdict upfront and roughly 1,200–2,000 words/chars total; omit boilerplate "read-only / no files modified" safety checklists unless a boundary was actually touched; avoid display LaTeX (`$$...$$`).
    - *Deep research / multi-module analysis*: full detail may live in a report file, but require a 200–300 word executive summary table at the top so the lead can synthesize it cleanly.
- **On-Demand Discipline & External Tooling**:
  - Do not auto-trigger `6.3 Astra` detail reviews or Claude architecture sessions by default; propose them when useful and run only after user approval (or direct request). Release worker sessions promptly once concluded.
  - When driving local Codex sessions via external tooling (e.g., `harness-mux` / `hmux`), stay read-only until mutations are authorized and attach explicit sender attribution.
