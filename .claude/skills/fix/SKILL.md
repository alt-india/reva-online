---
name: fix
description: Reproduce, prioritise, fix and verify a reported issue. Use for bug fixes of any size.
---

# /fix — Reproduce, fix, verify

## 1. Reproduce before touching anything
A bug that cannot be reproduced cannot be fixed or verified. Record the exact
steps, environment, viewport and URL. If it does not reproduce, say so and stop —
do not fix speculatively.

## 2. Classify
P0 production down · P1 major, no workaround · P2 workaround exists · P3 minor.
A P0 pre-empts everything else in the organisation.

## 3. Fix
- Branch from `main`, named for the issue.
- **Edit `build.py` / `home.html`, never a generated page.**
- Smallest change that fixes the cause, not the symptom.
- No unrelated refactoring in the diff.
- Add a test or CI check that would have caught it, where practical.

## 4. Verify independently
A different agent than the implementer confirms the fix against the original
reproduction — not against the implementer's description of it. If no independent
Claude agent is callable, use Codex: a genuinely separate runtime.

## 5. Ship
`/ship`. Close the issue only after production verification, with evidence.

## Three-attempt rule
Three failed attempts at the same failure → stop. Change approach, record the
blocker, or move to independent work. Never loop a fourth time.
