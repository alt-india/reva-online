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
| [`company/github-views.md`](company/github-views.md) | Saved views standing in for GitHub Projects |

## Product and students
| Document | Contents |
|---|---|
| [`admissions/claims-register.md`](admissions/claims-register.md) | **Source of truth for every factual claim.** Nothing ships unsourced. |

## Engineering
| Document | Contents |
|---|---|
| [`engineering/handbook.md`](engineering/handbook.md) | How to work in this codebase |
| [`testing/strategy.md`](testing/strategy.md) | What to test, and what tooling does not exist yet |
| [`testing/gate-verification.md`](testing/gate-verification.md) | Proof each CI gate fails when it should |
| [`research/methodology.md`](research/methodology.md) | How researchers work and what they must record |

## Operations
| Document | Contents |
|---|---|
| [`runbooks/rollback.md`](runbooks/rollback.md) | How to reverse a release — **currently untested** |
| [`runbooks/incident-2026-12-26-domain-404.md`](runbooks/incident-2026-12-26-domain-404.md) | Production 404 incident; root cause not established |
| [`releases/reviews/`](releases/reviews/) | Independent review records, by PR |

## Directories reserved and currently empty
`product/` · `competitors/` · `brand/` · `design/` · `ux/` · `content/` ·
`aeo/` · `architecture/` · `decisions/` · `metrics/`

These are **deliberately empty**. The brief asks for documents to be concise,
useful and maintained, and explicitly not created for the sake of producing
files. Each will be written when there is something true to put in it — a
positioning document with evidence, a design system extracted from the real
`style.css`, a competitor analysis with dated observations. Empty is honest;
a placeholder full of plausible-sounding invention is not.

## Conventions
- Architectural decisions become ADRs in `decisions/`.
- Research goes in `research/`, with dated URLs and stated confidence.
- Reviews go in `releases/reviews/`, naming the commit SHA reviewed.
- Status goes in `company/project-status.md` — updated **as work proceeds**.
- Nothing is marked verified without the evidence beside it.
