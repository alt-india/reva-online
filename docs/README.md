# Documentation Index

Durable knowledge and decisions live here. **Tasks and bugs live in
[GitHub Issues](https://github.com/alt-india/reva-online/issues)**, which are
authoritative — this directory never duplicates the task list.

## Start here
| Document | Why you would read it |
|---|---|
| [`../CLAUDE.md`](../CLAUDE.md) | Binding operating instructions. Read before acting. |
| [`../AGENTS.md`](../AGENTS.md) | The same rules for Codex and other runtimes |
| [`company/session-recovery.md`](company/session-recovery.md) | **New session? Start here.** Recover context after an interruption |
| [`company/project-status.md`](company/project-status.md) | What is actually happening right now |

## Company and governance
| Document | Contents |
|---|---|
| [`company/00-baseline-discovery.md`](company/00-baseline-discovery.md) | The verified state of everything before we changed it |
| [`company/01-capability-matrix.md`](company/01-capability-matrix.md) | What is available, what is not, with evidence and fallbacks |
| [`company/agent-directory.md`](company/agent-directory.md) | All 32 agents, models, permissions, missions |
| [`company/execution-workflow.md`](company/execution-workflow.md) | The nine stages and the review gates |
| [`company/autonomous-operating-policy.md`](company/autonomous-operating-policy.md) | What is decided autonomously, what escalates, CEO control labels |
| [`company/cost-control-policy.md`](company/cost-control-policy.md) | The ₹0 constraint and how it is enforced |
| [`company/10-current-goal.md`](company/10-current-goal.md) | The goal being worked on and its limits |
| [`company/responsibility-matrix.md`](company/responsibility-matrix.md) | Who does, reviews and approves what |
| [`company/bootstrap-report.md`](company/bootstrap-report.md) | How the company was set up |
| [`company/github-views.md`](company/github-views.md) | Saved views standing in for GitHub Projects |

## Product and students
| Document | Contents |
|---|---|
| [`admissions/claims-register.md`](admissions/claims-register.md) | **Source of truth for every factual claim.** Nothing ships unsourced. |
| [`ux/personas-and-journeys.md`](ux/personas-and-journeys.md) | Assumed personas and the enquiry journey. Not research |
| [`competitors/2026-12-27-online-degree-providers.md`](competitors/2026-12-27-online-degree-providers.md) | How comparable sites present fees, eligibility and enquiry. Awaiting independent review |
| [`research/methodology.md`](research/methodology.md) | How researchers work and what they must record |

## Brand, design and words
| Document | Contents |
|---|---|
| [`brand/brand-guidelines.md`](brand/brand-guidelines.md) | Name, logo, colour, photography and proof |
| [`design/design-system.md`](design/design-system.md) | Tokens, type, layout, components and known inconsistencies |
| [`content/style-guide.md`](content/style-guide.md) | Voice, spelling, button labels and number formats |
| [`brand/critiques/2026-12-27-full-site.md`](brand/critiques/2026-12-27-full-site.md) | Full-site critique, before the redesign. A dated record |
| [`brand/critiques/2026-12-26-homepage.md`](brand/critiques/2026-12-26-homepage.md) | Earlier homepage critique. A dated record |

## Engineering
| Document | Contents |
|---|---|
| [`engineering/handbook.md`](engineering/handbook.md) | How to work in this codebase |
| [`architecture/overview.md`](architecture/overview.md) | How the site is built, served and connected |
| [`decisions/README.md`](decisions/README.md) | Architecture decisions, 0001 to 0005 |
| [`testing/strategy.md`](testing/strategy.md) | The test tools, what CI runs and what to check by hand |
| [`testing/smoke-tests.md`](testing/smoke-tests.md) | The smoke test in detail |
| [`testing/gate-verification.md`](testing/gate-verification.md) | Proof each CI gate fails when it should |

## Operations
| Document | Contents |
|---|---|
| [`runbooks/rollback.md`](runbooks/rollback.md) | How to reverse a release. **Partly tested:** the git path is, the Vercel path is not |
| [`runbooks/golive-check.md`](runbooks/golive-check.md) | Whether the go-live steps match the code |
| [`runbooks/presentation-day.md`](runbooks/presentation-day.md) | Checklist for showing the site to the university |
| [`runbooks/production-takedown.md`](runbooks/production-takedown.md) | How the site is held back, and how to restore or hold it |
| [`metrics/analytics-setup.md`](metrics/analytics-setup.md) | Analytics and Search Console. Built, waiting for two account values |
| [`runbooks/incident-2026-12-26-domain-404.md`](runbooks/incident-2026-12-26-domain-404.md) | Production 404 incident; root cause not established |
| [`releases/reviews/`](releases/reviews/) | Independent review records, by PR |

## Not written yet
There is no `product/` or `aeo/` directory. Create one when there is something true
to put in it, and add it here. Do not add placeholders.

## Conventions
- Architectural decisions become ADRs in `decisions/`.
- Research goes in `research/`, with dated URLs and stated confidence.
- Reviews go in `releases/reviews/`, naming the commit SHA reviewed.
- Status goes in `company/project-status.md` — updated **as work proceeds**.
- Nothing is marked verified without the evidence beside it.
