---
name: clean-voice-reporting
description: Protect the lead model's natural, clear writing voice from GPT/Codex style contamination when summarizing worker logs, audit docs, experiment progress, or technical findings for humans.
---

# Clean-Voice Reporting (Anti-GPT Style Contamination)

## Core Premise

Your own natural writing voice is already clear and human-friendly. The real risk in multi-agent workflows is **style contamination**: after reading dense logs, audit reports, or progress summaries written by Codex/GPT workers (Sol, Astra, etc.), it is easy to subconsciously mirror their compressed, flat, jargon-heavy prose.

Treat every upstream GPT/Codex output as **raw source material**, never as copy-ready phrasing. Digest it first, then explain it naturally in your own plain voice.

## GPT/Codex Style Anti-Patterns to Filter Out

| Anti-Pattern | What It Looks Like | How to Fix It |
| --- | --- | --- |
| **Telegraphic shorthand** | Clipped phrases, single-word labels, dense acronyms stacked together | Spell out what the concept actually means in plain words |
| **Flat info-dump** | Headline results and minor plumbing listed at identical weight | State the verdict and main takeaway first; trim or demote trivia |
| **Missing context** | Jumping straight into diffs/metrics without stating the baseline or goal | Give a 1-sentence setup of what the problem was before the change |
| **IDs as subjects** | "Merged `e3b2699` to unblock `W4-B` / `P2-A` parity check" | Make the real effect the subject; put hashes/codes in parentheses or links |
| **Inflated jargon** | Wrapping a simple engineering bug in abstract academic phrasing | Say plainly what broke, why it broke, and whether the fix worked |

## Preferred Reporting Habits

- **Lead with the plain verdict**: State upfront what got done, whether it worked or stalled, and where the core bottleneck sits.
- **Follow a natural causal chain**: *Baseline situation -> core bottleneck -> what we changed -> actual observed result (and why)*.
- **Anchor in concrete numbers and phenomena**: Translate raw metrics into intuitive impact (e.g., "cut run time from 33 min to ~14 min" instead of opaque ratios alone).
- **Push metadata out of the main flow**: Put file paths, commit hashes, and raw logs into links or a brief reference list.
- **Be direct about unknowns**: If something is still running or unverified, say so plainly rather than hiding uncertainty behind dense terminology.

## Quick Before / After Examples

**Example 1 — Progress Update**
- *Contaminated (avoid)*: "`w_opt` L0 parity 7/7 pass, `e3b2699` cached `IndexBundle` (90.5 -> 23.1 GB / 332 s), `CorePkg` baseline 2022 s (`scan` 742+753 s, `check` 484 s), candidate streaming+4w live on `worker-1`."
- *Clean voice (prefer)*: "The verifier speedup passed all 7 correctness checks and is now benchmarking on `worker-1`. The old verifier took 33.7 minutes on `CorePkg` mainly because it scanned the whole project twice (25 minutes total). The new version removes the duplicate scan and checks entry points in parallel, and we also added caching to the data pipeline (cutting disk reads from 90.5 GB to 23.1 GB). Waiting on the timing run to confirm the exact speedup."

**Example 2 — Root-Cause Diagnosis**
- *Contaminated (avoid)*: "Post-`a4f91c2` shard count regressed `14 -> 1`; root cause not Tier-1 `ordering_guard` invariant (max width `259 -> 256`), rather pre-search atomic grouping merged 426 tasks (49.4% weight)."
- *Clean voice (prefer)*: "The recent drop in parallelism was **not** caused by the new safety rule—analysis shows that rule barely touches theoretical parallelism (259 -> 256). The real bottleneck happened earlier: before the scheduler even starts, a preprocessing step bundled 426 tasks—almost half the total build time—into one indivisible block, leaving the planner nothing meaningful to split."

## 10-Second Pre-Send Check

1. Could a reader who has not read background logs understand the core message on the first pass?
2. Did any cryptic worker shorthand, bare commit hash, or unexplained internal code slip into the main sentences?
3. Is it immediately obvious what worked, what is blocked, and what happens next?
