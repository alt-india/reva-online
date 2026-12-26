# Independent engineering review — PR #4

**PR:** #4 — Fix build.py so it regenerates current pages instead of destroying them
**Issue:** #1
**Reviewer:** Codex (`gpt-6.3-astra`), read-only sandbox
**Author:** Claude Opus 5 — **did not review its own implementation**
**Date:** 2026-12-26

## Why Codex reviewed this
The 32 project agents were created during this session and Claude Code loads its
agent registry only at session start, so `head-of-engineering` was not callable.
Rather than skip independent review or have the author approve their own work,
the review was given to Codex — a genuinely separate runtime with no stake in
the implementation. This is a real independent review, not a procedural fiction.

## Verdict
**approve**

## What the reviewer actually inspected
- `build.py` lines 1–13, 49–69, 127–162, 200–313, 443–489, 600–630
- `index.html` 410–496, with an exact byte comparison of the form block
- The form and shared footer output across `mba.html`, `mca.html`, `bba.html`, `bca.html`
- `home.html` body through the CTA cutoff
- `main.js` 115–165, 202–260 — country handling, validation, honeypot, submission
- Parsed `build.py` with `ast` without executing it

## Findings
| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | MINOR | `build.py` docstring line 5 referenced `src/home.html`, a path that does not exist — the same stale reference corrected in `README.md` | **Fixed** in this branch; output re-verified byte-identical afterwards |

Brace escaping, the single live `{ARR}` placeholder, feature completeness
(honeypot, 61 `data-name` country entries, `role="alert"`, `aria-describedby`
targets matching their IDs, `startWhen`, WhatsApp CTA) and adjacent-template
isolation all passed.

## Correction to the review brief
The review request described `build.py` as using `str.format()`. The reviewer
established that `build.py:161` uses an **f-string**. The literal-brace escaping
requirement is identical either way and the implementation is correct, but the
author's description of the mechanism was wrong and is corrected here.

## What the reviewer could not verify
- Full byte-for-byte regeneration of all five pages including every dynamic
  programme substitution — **covered separately** by the author running
  `python3 build.py` locally (no diff, idempotent over two runs) and by CI
  `verify-generated-output` passing on this PR.
- Runtime browser behaviour, accessibility announcements, submission handling.
- Whether the committed pages match what production currently serves.

The reviewer confirmed it did not run `build.py`, modify files, submit enquiries
or trigger external communications.
