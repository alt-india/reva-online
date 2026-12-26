# Project Status
**Last updated:** 2026-12-26 by chief-of-staff (bootstrap session)
**Keep this current as work proceeds, not at the end** — a session can stop at
its usage limit without warning.

> GitHub Issues are authoritative. If this file and the tracker disagree, the
> tracker is right and this file is stale. Fix it.

## Current objective
**M2 — First verified delivery** (due 2026-12-28 16:00). Website rework by the
CEO's deadline of 2026-12-28 16:00.

## Health
**Production is up.** `https://onlinereva.in` and `www` both return HTTP 200 and
serve byte-identical content to `main`. One P0 incident occurred during
bootstrap and is resolved with an unestablished root cause; an automated uptime
check now runs every six hours.

## Shipped and production-verified
| What | PR | Evidence |
|---|---|---|
| `build.py` no longer destroys live form features | [#4](https://github.com/alt-india/reva-online/pull/4) → `bd5b693` | Production hash matches `main`; all six preserved features confirmed live |
| CI quality gates and build integrity | `d4a27e1` | Negative test proved the gate fails on a hand-edited page in 7s |
| Uptime monitoring | `d4a27e1` | [Run passing](https://github.com/alt-india/reva-online/actions/runs/51926028954) |
| 32-agent organisation and governance | `77ce675` | All 32 validated; **delegation PROVEN** via `claude -p` spawned session |
| Consent fix, canonicals, robots.txt, sitemap.xml | [#10](https://github.com/alt-india/reva-online/pull/10) → `8bcc4fb` | All four verified live on production |

## In flight
Nothing is mid-implementation. No branch holds uncommitted work.

## Open and prioritised
| # | Issue | Priority | Blocked on |
|---|---|---|---|
| [#5](https://github.com/alt-india/reva-online/issues/5) | Unsourced "2.4x salary uplift" claim live on homepage | P1 | **CEO decision** — does a source exist? |
| [#3](https://github.com/alt-india/reva-online/issues/3) | Live lead endpoint exposed in public repo | P2 | Confirming where current leads are delivered before any change |
| [#2](https://github.com/alt-india/reva-online/issues/2) | Domain 404 incident | P0, resolved | Root cause not established; monitoring in place |

## Known gaps, not yet issues
- `robots.txt` and `sitemap.xml` both 404 in production.
- No canonical URLs on any of the five pages.
- No analytics of any kind — we have **zero** real user data. Every performance
  or conversion figure would be fabricated; none has been produced.
- Fee figures do not state whether they are total or per-year, or what is extra.
- No test framework, linter or type checking installed.
- Deployments are CLI pushes, not reproducible Git-integration builds.

## Blockers requiring the CEO
1. **Issue #5** — is there a real source for the 2.4x salary claim? If not it
   must come down. Positioning decision, explicitly not routine.
2. **GitHub Projects** — the token lacks `project` scope. Run
   `gh auth refresh -h github.com -s project,read:project` and enter the code.
   Until then, Issues + labels + milestones are the tracker.
3. **Vercel Hobby is non-commercial.** If REVA Online is commercial, this is a
   terms risk. Free alternatives permitting commercial use: Cloudflare Pages,
   GitHub Pages.
4. **Session restart** required before any of the 32 agents can be invoked.

## NEXT STEP
**Content verification is closed.** The CEO designated `online.reva.edu.in` as
the single source of truth; its content is taken as given and is not to be
fact-checked or queried. Fees are confirmed as total programme fees:
₹1,40,000 MBA/MCA, ₹1,30,000 BBA/BCA.

Remaining work is engineering and design, not research. Next: structured data
for the programme pages, then the mobile experience pass.
