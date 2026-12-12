---
name: clean-voice-reporting
description: Use when the user explicitly invokes /clean-voice-reporting or asks to turn multi-model logs, audits, or experiment findings into external-facing writeups, weekly reports, stakeholder briefs, or public posts. (Routine chat anti-contamination is already handled automatically by GEMINI.md plus the recency hook.)
---

# Clean-Voice Reporting & External Writeup Polish

## When to Activate This Skill

Routine anti-contamination during day-to-day chat is already covered by `GEMINI.md` and the AGY recency hook (`agy-clean-voice-guard`). Invoke this skill for deeper rewriting and structural polish when:

- The user explicitly calls `/clean-voice-reporting`;
- You are turning internal logs, multi-model benchmarks, or audit reports into **weekly status updates, stakeholder briefs, blog posts, or public community writeups**;
- An upstream worker produced a 10K–20K-word monograph or dense raw log that needs thorough de-internalization and synthesis.

## 6 Upstream Style Anti-Patterns to Filter Out

| Anti-Pattern | What It Looks Like | How to Fix It |
| --- | --- | --- |
| **Telegraphic shorthand** | Clipped phrases, single-word labels, dense acronyms stacked together | Spell out what the concept actually means in plain words |
| **Flat info-dump** | Headline results and minor plumbing listed at identical weight | State the verdict and main takeaway first; trim or demote trivia |
| **Missing context** | Jumping straight into diffs/metrics without stating the baseline or goal | Give a 1-sentence setup of what the problem was before the change |
| **IDs as subjects** | "Merged `e3b2699` to unblock `W4-B` / `P2-A` parity check" | Make the real effect the subject; put hashes/codes in parentheses or links |
| **Defensive disclaimers & boilerplate** | Repeated "read-only / no files modified" safety checklists or lawyer-style hedging | Strip boilerplate; **keep only substantive risks or unknowns that affect decisions** |
| **Monograph dumps & broken math** | Pasting 20K-word worker essays, `$$...$$` display LaTeX, or wide tables into chat | Distill into scannable sections, compact tables (<= 4 cols), and single-line inline math |

## Guidelines for High-Stakes & External Writeups

1. **Verdict first, clear causal chain**: Open with a 2–3 sentence plain takeaway (what succeeded, what failed/stalled, key insight), then flow naturally from *baseline -> bottleneck -> change -> observed result*.
2. **De-internalize thoroughly (essential for public/external pieces)**:
   - Translate private task codes, internal hostnames, temporary branch names, and repo shorthand into standard engineering terms;
   - Present comparisons in **compact tables (<= 4 columns, short cells)** that clearly state the setup and metrics so readers can scan or screenshot them directly;
   - Define any specialized metric in one plain sentence the first time it appears.
3. **Keep noisy metadata in the background**: Move file paths, commit hashes, and log links to trailing parentheses or a dedicated reference list.
4. **State real limits honestly**: Replace performative hedging with one clear line stating actual sample limits, unverified areas, or follow-up checks.

## Quick Before / After Examples

**Example 1 — Progress Update**
- *Contaminated (avoid)*: "`w_opt` L0 parity 7/7 pass, `e3b2699` cached `IndexBundle` (90.5 -> 23.1 GB / 332 s), `CorePkg` baseline 2022 s (`scan` 742+753 s, `check` 484 s), candidate streaming+4w live on `worker-1`. Read-only check; no workspace files modified."
- *Clean voice (prefer)*: "The verifier speedup passed all 7 correctness checks and is now benchmarking on `worker-1`. The old verifier took 33.7 minutes on `CorePkg` mainly because it scanned the whole project twice (25 minutes total). The new version removes the duplicate scan and checks entry points in parallel, and we also added caching to the data pipeline (cutting disk reads from 90.5 GB to 23.1 GB). Waiting on the timing run to confirm the exact speedup."

**Example 2 — Hedged Audit Finding**
- *Contaminated (avoid)*: "Based on static read-only inspection (no restricted directories touched; not a full performance guarantee; valid only for current commit/topology), `a4f91c2` shard regression `14 -> 1` is not Tier-1 `ordering_guard`, rather pre-search atomic grouping of 426 tasks (49.4%)."
- *Clean voice (prefer)*: "The recent drop in parallelism was **not** caused by the new safety rule—analysis shows it barely touches theoretical parallelism (259 -> 256). The real bottleneck happened earlier: before the scheduler even starts, a preprocessing step bundled 426 tasks (nearly half the build time) into one indivisible block. Note: this is from static graph analysis on the current commit and still needs a live build run to confirm."

## 10-Second Pre-Send Check

1. Could a reader who has neither watched background logs nor memorized repo jargon grasp the headline immediately?
2. Did any cryptic shorthand, bare commit hash, or internal code slip into sentence subjects?
3. Are routine safety checklists, lawyer-style disclaimers, dense walls of text, and display LaTeX (`$$...$$`) completely cleaned out?
4. Are tables compact (<= 4 columns) and is it obvious what worked, why, and what happens next?
