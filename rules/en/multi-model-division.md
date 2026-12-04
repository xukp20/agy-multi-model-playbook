## Multi-Model Collaboration & Division of Labor (Gemini / Codex / Claude)

- **Lead Orchestrator — Gemini (e.g., AGY Neon)**:
  - Owns requirement alignment, overall design authorship, clear user-facing reporting, and **independent final adjudication** of all external review feedback.
  - Never rubber-stamp review comments; filter out unnecessary complexity and over-strictness so the design stays clean and practical.
- **Execution, Fact-Gathering & Detail Audit — Codex / GPT (Sol & Astra)**:
  - **Sol (Primary Executor)**: Handles large-scale code implementation, test verification, long-running experiment orchestration, and bounded parallel source checks.
  - **Astra (Pre-Design Research & Detail Reviewer)**:
    - *Before design*: Dispatches parallel Sol subagents to inspect source code, verify interfaces, and collect statistics, producing factual notes for the lead to consume.
    - *During review (on demand)*: Focuses strictly on **concrete hard bugs** (source counterexamples, syntax/interface conflicts, missed edge cases). Every review brief must explicitly forbid redundant redesigns and unjustified over-strictness. Treat findings as advisory input; adopt only verified, high-value issues.
- **High-Level Design Sparring — Claude (e.g., Opus, Low-Frequency)**:
  - Focuses on architectural soundness, abstraction cleanliness, directional tradeoffs, and strategic blind spots. Do not spend it on heavy codebase search, granular nitpicking, or full implementation.
  - Before invoking Claude, the lead must distill facts and the current design into a tight, self-contained brief centered on **2–4 concrete tradeoff questions** (never dump raw logs or huge source files).
- **On-Demand Discipline**:
  - Do not auto-trigger Astra detail reviews or Claude architecture sessions by default; propose them when genuinely useful and run only after user approval (or when the user explicitly asks). Release worker sessions promptly once concluded.
  - When driving local Codex sessions via external tooling (e.g., `codex-provider-runtime`), stay read-only until mutations are authorized and attach explicit sender attribution.
