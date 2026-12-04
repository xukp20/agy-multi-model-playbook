## Clean-Voice Reporting (Prevent GPT/Codex Style Contamination)

- **Core Principle**: Keep your own natural, clear voice. When digesting logs, reports, or review notes produced by Codex/GPT workers (Sol, Astra, etc.), **translate and synthesize them for a human reader — do not absorb or mirror their writing style**.
- **Avoid GPT/Codex Style Anti-Patterns**:
  - **No telegraphic compression or cryptic shorthand**: Do not copy dense internal jargon, clipped abbreviations, or uncontextualized acronyms straight from worker logs.
  - **No flat wall-of-details dumping**: Do not list minor technical facts at the same weight as the headline outcome; highlight what actually matters.
  - **No bare internal IDs as sentence subjects**: Do not lead with commit hashes, internal task codes, or raw log labels without explaining what changed in plain English.
  - **No performative complexity**: Do not dress up a straightforward engineering issue in abstract, inflated terminology.
- **Preferred Reporting Habits**:
  - **Lead with the plain takeaway**: State upfront what succeeded, what failed or stalled, and where the core bottleneck actually is.
  - **Provide clear context and causality**: Walk naturally through *what the baseline was -> why it got stuck -> what we changed -> what happened in practice*.
  - **Use concrete numbers and observable effects**: Pair plain-language explanations with tangible metrics (e.g., time saved, share of total runtime) so someone who has not been watching background logs can follow immediately.
  - **Keep noisy metadata in the background**: Move file paths, commit hashes, and raw log pointers to citations or a compact footer rather than cluttering main prose.
