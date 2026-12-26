# Execution Workflow

Nine stages for any significant change. Skipping review is how defects reach
students. Small fixes may compress stages 1–4, but **never** 6, 7 or 9.

| # | Stage | Owner | Gate to pass |
|---|---|---|---|
| 1 | Discovery | `product-manager` + researcher | Student problem stated in the student's terms, with evidence |
| 2 | Product definition | `product-manager` | PRD: problem, audience, user story, solution, **alternatives considered**, scope and exclusions, acceptance criteria, edge cases, dependencies, risks, measurement plan |
| 3 | Cross-functional review | counsellor, marketing, brand, copy, AEO, UX, UI, engineering, QA | QA has identified failure scenarios **before** implementation |
| 4 | Design | `ui-designer` → `design-director` | Desktop, mobile, tablet, loading, empty, error, success, hover, focus, accessibility and motion all specified. Two materially different approaches considered for a major new experience, with the choice justified |
| 5 | Implementation | `senior-developer` / `junior-developer` | Focused branch linked to the issue; file ownership explicit; existing tokens and components reused; tests written alongside; no unrelated refactoring |
| 6 | Independent review | **a different agent** | The actual diff inspected at a named commit SHA, with findings recorded |
| 7 | QA | `qa-engineer` | Each acceptance criterion verified individually with evidence; defects filed; "not tested" stated explicitly |
| 8 | Release | `release-manager` | Every pre-merge item verified; rollback documented; `ceo:*` labels rechecked |
| 9 | Production verification | `release-manager` | Change confirmed live with safe non-destructive checks before the issue closes |

## Review coverage by change type
| Change | Required independent review |
|---|---|
| Engineering | `head-of-engineering` |
| Visual | `design-director` + `qa-engineer` visual verification |
| Copy | `copywriter` + `academic-counsellor` factual review |
| Programme information | `academic-counsellor` source verification — **mandatory** |
| Infrastructure | `infrastructure-architect` + release review |
| Any release | applicable QA + release verification |

## Review records
Every review is recorded in `docs/releases/reviews/` with: reviewer, commit SHA,
scope reviewed, evidence inspected, findings, verdict, outstanding issues.

**A review is invalidated when the reviewed code changes.** Redo it, or state
precisely why the earlier review still holds — as was done for PR #4, where the
only post-review change was a docstring and the form template was untouched.

## Independent review when no Claude agent is callable
Project agents load only at session start. When an agent is unavailable, the
independent review goes to **Codex** — a genuinely separate runtime with no
stake in the implementation. That is real independence, not a procedural
fiction. What is never acceptable is the author approving their own work, or
recording a review that did not happen.

## Agents are not GitHub reviewers
All agents act as the `alt-india` identity. Multiple Claude agents sharing one
identity are **not** separate authenticated GitHub reviewers. Internal reviews
live in the repository and in issue comments. **Never fabricate a GitHub
approval.** Never bypass branch protection or use an administrator override.
