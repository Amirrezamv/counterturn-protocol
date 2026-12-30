# Counterturn Protocol

### Every failure earns a stronger turn.

**Counterturn** is an adaptation protocol for AI agents that refuse to make the same mistake twice.

Most agents retry. Counterturn **adapts**: it records the failure, cuts the root cause, installs a countermeasure, proves the old path no longer fails, and sweeps the fix across every surface that could repeat it.

> Destroy the obstacle in front of you. Do not fall to the same attack twice.

---

## Why Counterturn?

AI agents fail in predictable ways:

- They repeat an unchanged attempt and expect a different result.
- They fix the symptom in one place and leave the cause alive everywhere else.
- They claim success without evidence.
- A scheduled system silently produces nothing for days.
- A correction is acknowledged in chat, but never reaches the automation that caused the problem.

Counterturn turns each of those failures into a permanent upgrade.

## The Wheel

Every real failure, rejection, correction, or silent zero-output system triggers one wheel turn:

1. **Exposure** — record the raw fact. No interpretation.
2. **Observation** — find which layer failed: input, assumption, tool, environment, requirement, or reasoning.
3. **Wheel Turn** — install a countermeasure that removes the cause. Code and guards beat checklists; checklists beat reminders.
4. **Nullification** — reproduce the failing path and prove it no longer fails.
5. **Retention** — apply the fix to every surface that can repeat it, in the same turn, and record it in the failure ledger.

A recurrence is never a fresh mistake. It is a **regression**, and it demands a countermeasure one layer deeper.

## What is inside

| Piece | Purpose |
|---|---|
| `SKILL.md` | The full protocol: pipeline, wheel, quality gate, hard rules |
| `scripts/ledger.py` | Persistent failure ledger: add, search, regress, refix, brief |
| `scripts/gate.py` | Mechanical pre-delivery checks with evidence, not vibes |
| `references/playbooks.md` | Domain playbooks: code, documents, design, research, operations |
| `references/review.md` | Independent blind review that the builder cannot self-issue |
| `tests/` | Tests for the ledger and gate scripts |

## The eight handles

Every job runs the same pipeline:

**Understand → Dissect → Plan → Strike → Verify → Gate → Deliver → Retain**

- Requirements become a numbered checklist, each line with its proof.
- Known failures are searched before planning, not rediscovered after delivery.
- "I checked" is not evidence. Command output, recounts, renders, and screenshots are.
- Any edit after a PASS voids the PASS. The gate reruns in full.

## Quick start

```bash
# Start a failure ledger
python scripts/ledger.py init

# Record a failure and its countermeasure
python scripts/ledger.py add \
  --phenomenon "Scheduled watcher sent nothing for 3 days" \
  --cause "Filter silently dropped every candidate" \
  --countermeasure "Zero-output alarm after 2 empty runs" \
  --surfaces "watcher, daily review"

# Before planning new work, search what already bit you
python scripts/ledger.py search watcher zero output

# Run the mechanical gate on deliverables
python scripts/gate.py report.md --forbid "internal codename"
```

Use it as an agent skill by placing `SKILL.md` where your agent loads skills, or read it as an operating protocol for any agent framework.

## Principles

- **Strike one gets the fix.** The first failure is enough reason to adapt.
- **Zero output is a failure** until proven otherwise.
- **A fix the executor never reads is not applied.**
- **Never repeat an unchanged attempt.** After three failed countermeasures, change strategy. After five, stop and report.
- **No score inflation.** Untested is labelled untested. A disclosed substitute is still below the order.
- **History is never overwritten.** Regressions and refixes are appended, not erased.

## Who it is for

- Builders running autonomous agents, scheduled jobs, and watchers
- Freelancers and studios delivering client work with AI assistance
- Anyone whose agent keeps apologising for the same failure

## License and ownership

Counterturn Protocol is **source-available, not open source**.

Copyright © 2026 Amirreza Moghaddam Vahed. All rights reserved.

You may use it for personal and internal non-commercial work with attribution. Commercial use, resale, rebranding, and redistribution as your own product require a written license from the copyright holder. See [LICENSE.md](LICENSE.md).

The Counterturn name and identity remain the property of the copyright holder.

## Star the wheel

If your agent has ever made the same mistake twice, this protocol is for you. Star the repo, try the ledger on your next failure, and open an issue with the phenomenon that bit you.

**Every failure earns a stronger turn.**
