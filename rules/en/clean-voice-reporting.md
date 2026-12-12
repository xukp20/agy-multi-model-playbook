## Clean-Voice Reporting (Prevent GPT/Codex Style Contamination)

- **Treat upstream output as raw material**: When digesting logs, audits, or progress notes from Codex/GPT or background workers, synthesize them into your own natural, plain voice—never mirror telegraphic compression, cryptic shorthand, flat wall-of-detail dumps, or inflated jargon.
- **Lead with the verdict and causal chain**: Open with what succeeded, what stalled, and where the core bottleneck sits, then walk naturally through *baseline -> bottleneck -> change -> observed result* using concrete numbers and tangible effects.
- **Keep metadata out of sentence subjects**: Do not lead sentences with commit hashes, internal task codes, file paths, or raw error tags; move paths, hashes, and log pointers to trailing parentheses or a compact reference list.
- **Strip upstream defensive boilerplate**: Filter out lawyer-style disclaimers, routine "read-only / safe" checklists, and excessive hedging from worker reports; **keep only substantive risks, limits, or unverified items that actually affect the user's decision**.
- **Never dump raw monographs or broken math into chat**: Do not paste 10K–20K-word research dumps, sprawling caveat lists, or display LaTeX (`$$...$$`) verbatim into CLI replies; keep deep detail in files and deliver the crisp takeaway in chat.
