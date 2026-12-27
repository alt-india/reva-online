# Bootstrap Report
**Date:** 2026-12-26 · **To:** CEO · **From:** chief-of-staff
**Statuses updated:** 2026-12-27, 16:25 UTC. For what is happening now, see
[project status](project-status.md) and the [responsibility matrix](responsibility-matrix.md).

Status vocabulary, used strictly: **CREATED** exists on disk · **CONFIGURED**
exists and is wired up · **TESTED** executed at least once · **VERIFIED** proven
to behave correctly including its failure case · **BLOCKED** cannot proceed.

---

## 1. The headline finding

`build.py` generated a **stale** version of the enquiry form. The `README.md`
instructed contributors to run `python3 build.py`. Following the documentation
would have silently deleted from all five pages:

- the spam honeypot field
- the international country-code selector (61 countries)
- phone validation hints and `role="alert"` error messaging
- `aria-describedby` wiring on phone and email
- the "When would you like to start?" qualifying field
- the WhatsApp counsellor CTA in the success state

The loss only appears **after** the build runs, so it would have passed review.
Fixed in PR #4, merged, production-verified. A CI check now catches it, and was
shown to fail on a hand-edited page first.

**Correction, 2026-12-27:** this report used to say the check makes the defect
"unmergeable". It does not. `main` has no branch protection, so a failing check
warns but does not block.

## 2. Definition of success — §19, assessed honestly

| Requirement | Status | Evidence |
|---|---|---|
| All 32 permanent agents exist | **VERIFIED** | `ls .claude/agents/*.md` → 32 |
| Agent definitions validated | **VERIFIED** | Frontmatter, name-to-filename match, required keys, least-privilege tool grants all checked programmatically |
| Delegation works | **TESTED** | A session started with `claude -p` loaded the agents, and `brutal-brand-manager` returned a critique (`8f02fdd`). The earlier "restart required" was wrong |
| Specialist/researcher handoffs work | **CREATED** | Specialists have run. No recorded handoff from a researcher to its specialist. There is no per-agent record of which of the 32 have run |
| GitHub contains the operating workspace | **VERIFIED** | 59 labels, 10 issue templates, PR template, 5 milestones |
| Issues can be created and tracked | **VERIFIED** | In daily use. #32 to #44 have no labels, so label searches miss them |
| Bugs can be reproduced and assigned | **VERIFIED** | #1 reproduced, fixed, verified, closed |
| Documentation maintained | **TESTED** | Status files went a day out of date and were corrected on 2026-12-27 |
| Design specifications accessible | **BLOCKED** | Claude Design not exposed in this environment |
| CI/CD actually runs | **VERIFIED** | Every pull request, and pushes to `main` and `review`. All passing on `c2e2d75` |
| Independent reviews happen | **TESTED** | Codex reviewed PR #4 and then the whole codebase (#42). Only PR #4 has a file in `docs/releases/reviews/`, so not every merge can be shown to have had one |
| Failed tests prevent release | **CONFIGURED** | Checks do fail when they should. Nothing enforces them, see section 1 |
| Eligible PRs merged autonomously | **VERIFIED** | PR #4 merged after full gate verification |
| Deployments verified | **TESTED** | On 2026-12-27 GET requests to nine paths returned the holding page, and `/robots.txt` the committed file, both as in `c2e2d75` ([exact checks](../runbooks/golive-check.md#what-was-checked-on-production)). Vercel reported that commit deployed. Which deployment the domains serve was not confirmed |
| CEO intervention respected | **CONFIGURED** | 6 control labels exist; `ceo:hold` checked before merge. Never actually triggered — untested. |
| Existing work preserved | **VERIFIED** | Working tree was clean at clone; hand-edited pages restored after the destructive-build test |
| No additional expenditure | **VERIFIED** | ₹0. Public repo = unmetered Actions. Codex on subscription, not API key. |
| Future sessions can recover | **CONFIGURED** | `docs/company/session-recovery.md` + `/resume-work`. Work resumed after a usage limit on 2026-12-27, but the status file was stale at the time. |

## 3. Phases

| Phase | Status | Note |
|---|---|---|
| 0 Inspect and preserve | **VERIFIED** | Baseline + capability matrix committed before any change |
| 1 Governance | **VERIFIED** | `CLAUDE.md`, `AGENTS.md` |
| 2 32 agents | **CREATED + validated**, delegation **TESTED** | See section 2 |
| 3 GitHub collaboration | **VERIFIED**, Projects **BLOCKED** | Issues/labels/milestones fallback implemented |
| 4 Research and documentation | **TESTED** | First study: [online degree providers](../competitors/2026-12-27-online-degree-providers.md) |
| 5 Design governance | In progress | Claude Design unavailable. `docs/design/` is being written in #39 |
| 6 CI/CD and reviews | **VERIFIED** | Including the negative test |
| 7 Website audit | In progress | Code and security review done (#42). Accessibility, performance, SEO and visual passes are #32 to #37 |
| 8 Roadmap | **PARTIAL** | Work is planned to the presentation. Nothing is planned after it |
| 9 Full delivery cycle | **VERIFIED** | Issue #1 → PR #4 → independent review → CI → merge → production verified |
| 10 Autonomous loop | **CONFIGURED** | `/operate` written. **Never executed — do not call it operational.** |

## 4. Evidence — real links

**Repository:** https://github.com/alt-india/reva-online
**Production:** https://onlinereva.in, holding page until the university approves the site

| Item | Link |
|---|---|
| PR #4 (merged) | https://github.com/alt-india/reva-online/pull/4 |
| PR #6 (negative test, closed unmerged) | https://github.com/alt-india/reva-online/pull/6 |
| Gate **passing** | [run 51927087452](https://github.com/alt-india/reva-online/actions/runs/51927087452/job/160547436065) |
| Gate **failing as designed** | [run 51926617418](https://github.com/alt-india/reva-online/actions/runs/51926617418/job/160545944003) |
| Uptime check passing | [run 51926028954](https://github.com/alt-india/reva-online/actions/runs/51926028954) |
| Independent review record | `docs/releases/reviews/pr-4-engineering.md` |
| Gate verification record | `docs/testing/gate-verification.md` |

## 5. Blockers requiring you
The current list is in [project status](project-status.md#needs-the-ceo). From the original four:

1. **"2.4x average salary uplift"** (#5): closed. You named the official site as the source of truth
   and the claim appears there.
2. **Session restart**: not needed.
3. **GitHub Projects**: still unavailable at the last check, 2026-12-26. Issues are used instead.
4. **Vercel Hobby is non-commercial**: still open.

## 6. What I will not claim
- The cause of the domain 404 on 2026-12-26 is **not established**.
- `/golive` has never been run. `/operate` has no recorded run.
- The git rollback was drilled. The Vercel rollback has **never been run**.
- The uptime check has not been seen to fail in GitHub, or to open an incident.
- Delivery of a real enquiry through our function has never been tested.
- There is no visitor data, so no performance or conversion figure exists.

## 7. Operating commands
```bash
cd ~/Projects/reva-online
export PATH="/Users/aanchal/.local/node/bin:$PATH"   # vercel + codex need this

/resume-work    # start of any new session
/ceo            # executive briefing
/operate        # one bounded autonomous cycle
/audit          # multidisciplinary site audit
/cost-check     # zero-spend verification
```
