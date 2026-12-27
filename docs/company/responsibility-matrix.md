# Responsibility matrix

**As of:** 2026-12-27, 16:25 UTC, `main` at `c2e2d75`. Task state lives in GitHub Issues.

**CREATED** exists · **CONFIGURED** wired up · **TESTED** run at least once ·
**VERIFIED** shown to work, including its failure case · **BLOCKED** cannot proceed.

## Who decides
| Decision | Who | Not delegated because |
|---|---|---|
| Go live, or take the site down | CEO | Needs the university's approval |
| Any spending | CEO | [ADR 0005](../decisions/0005-free-tiers-only.md) |
| Programme facts | The university, through `online.reva.edu.in` | Nobody here can supply them |
| Positioning, and claims the official site does not answer | CEO | |
| Everything else | The role below | |

Nobody approves their own work. All agents share one GitHub account, so GitHub cannot show who
reviewed what. The reviewer has to write it down.

## Areas
| Area | Does the work | Reviews it | Status | Evidence, or what is missing |
|---|---|---|---|---|
| Page generation | senior-developer | head-of-engineering | **VERIFIED** | CI rebuilds and compares ten outputs. Failed on a hand-edited page (PR #6) |
| Holding state | infrastructure-architect | release-manager | **VERIFIED** | GET checks passed on production ([exact list](../runbooks/golive-check.md#what-was-checked-on-production)). Enquiries are blocked by the routes in `vercel.json`; no POST was sent. A deliberately broken route fails the smoke tests |
| Go live | release-manager | CEO decides | **CONFIGURED** | Scripts tested on a made-up repository and server. Never run for real |
| Rollback, git | release-manager | infrastructure-architect | **TESTED** | Drilled locally, not deployed ([runbook](../runbooks/rollback.md)) |
| Rollback, Vercel | release-manager | infrastructure-architect | **CREATED** | Never run ([#25](https://github.com/alt-india/reva-online/issues/25)) |
| Enquiry checks | senior-developer | qa-engineer | **TESTED** | `dryRun` cases passed on production 2026-12-26. Offline tests in CI: 40 passed, 6 marked to do |
| Enquiry delivery | Owner of the Google script | CEO | **CREATED** | Never tested through our function. The first real enquiry will be the test |
| CI | infrastructure-architect | qa-engineer | **VERIFIED**, not enforced | Failure cases in [gate verification](../testing/gate-verification.md). `main` has no branch protection |
| Uptime check | infrastructure-architect | release-manager | **TESTED** | Passed 16:18 UTC. Failure cases tried locally; it has not been seen to open an incident |
| Claims | academic-counsellor | copywriter | **TESTED** | [Claims register](../admissions/claims-register.md). Second pass in #38 |
| Student questions | academic-counsellor | CEO | **BLOCKED** | Needs the university ([#31](https://github.com/alt-india/reva-online/issues/31)) |
| Accessibility | ux-designer | qa-engineer | In progress | #36 |
| SEO and AEO | aeo-expert | head-of-engineering | In progress | #35 |
| Performance | senior-developer | qa-engineer | In progress | #37. No Lighthouse baseline on `main` |
| Visual quality | ui-designer | design-director | In progress | #32, #33. Emulated phones only, no real device |
| Analytics | product-manager | senior-developer | **BLOCKED** | Code is built. Needs a GA4 ID from the CEO's Google account |
| Competitor research | product-manager-researcher | product-manager | **CREATED** | [2026-12-27](../competitors/2026-12-27-online-degree-providers.md), not yet reviewed |

The two role columns show who should do each job, not proof that the agent ran.

## Workstreams for the presentation
| Issue | Work | State at 16:25 UTC |
|---|---|---|
| #32 to #39 | WS1 to WS8 | Commits on branches, none merged |
| #40 | WS9 research and documents | This branch |
| #41 | WS10 API tests, by Codex | Merged (PR #45), closed |
| #42 | WS11 whole-code review, by Codex | Posted on the issue. Fixes are spread across the other streams |
| #44 | WS12 CI gates and holding route, by Codex, reviewed by Claude | Merged (PR #45), issue still open |

The orchestrator merges, after someone other than the author has reviewed the branch.
