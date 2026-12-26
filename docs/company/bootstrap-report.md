# Bootstrap Report
**Date:** 2026-12-26 · **To:** CEO · **From:** chief-of-staff
**Deadline:** 2026-12-28 16:00 · **Status at report time:** organisation operational except where marked BLOCKED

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
Fixed in PR #4, merged, production-verified. A CI gate now makes the defect class
unmergeable, and that gate was proven to fail on a hand-edited page before being
trusted.

## 2. Definition of success — §19, assessed honestly

| Requirement | Status | Evidence |
|---|---|---|
| All 32 permanent agents exist | **VERIFIED** | `ls .claude/agents/*.md` → 32 |
| Agent definitions validated | **VERIFIED** | Frontmatter, name-to-filename match, required keys, least-privilege tool grants all checked programmatically |
| Delegation works | **BLOCKED** | Registry loads at session start; agents created mid-session are not callable. Confirmed against official docs. **Restart required.** |
| Specialist/researcher handoffs work | **BLOCKED** | Same cause |
| GitHub contains the operating workspace | **VERIFIED** | 59 labels, 10 issue templates, PR template, 5 milestones |
| Issues can be created and tracked | **VERIFIED** | #1–#5 created, labelled, milestoned |
| Bugs can be reproduced and assigned | **VERIFIED** | #1 reproduced, fixed, verified, closed |
| Documentation maintained | **CONFIGURED** | 18 documents; empty directories deliberately left empty |
| Design specifications accessible | **BLOCKED** | Claude Design not exposed in this environment |
| CI/CD actually runs | **VERIFIED** | 6 workflow runs; links below |
| Independent reviews happen | **VERIFIED** | Codex reviewed PR #4 — separate runtime, found a real defect |
| Failed tests prevent release | **VERIFIED** | Negative test: gate failed in 7s on a tampered page |
| Eligible PRs merged autonomously | **VERIFIED** | PR #4 merged after full gate verification |
| Deployments verified | **VERIFIED** | Production hash matches `main` byte-for-byte |
| CEO intervention respected | **CONFIGURED** | 6 control labels exist; `ceo:hold` checked before merge. Never actually triggered — untested. |
| Existing work preserved | **VERIFIED** | Working tree was clean at clone; hand-edited pages restored after the destructive-build test |
| No additional expenditure | **VERIFIED** | ₹0. Public repo = unmetered Actions. Codex on subscription, not API key. |
| Future sessions can recover | **CONFIGURED** | `docs/company/session-recovery.md` + `/resume-work`. Not yet exercised by a real restart. |

## 3. Phases

| Phase | Status | Note |
|---|---|---|
| 0 Inspect and preserve | **VERIFIED** | Baseline + capability matrix committed before any change |
| 1 Governance | **VERIFIED** | `CLAUDE.md`, `AGENTS.md` |
| 2 32 agents | **CREATED + validated**, delegation **BLOCKED** | Restart required |
| 3 GitHub collaboration | **VERIFIED**, Projects **BLOCKED** | Issues/labels/milestones fallback implemented |
| 4 Research and documentation | **CONFIGURED** | Methodology written; no research conducted yet |
| 5 Design governance | **BLOCKED** | Claude Design unavailable; `docs/design/` is the fallback and is empty |
| 6 CI/CD and reviews | **VERIFIED** | Including the negative test |
| 7 Website audit | **PARTIAL** | Build system, claims, metadata, structure audited. Brand, UX, accessibility and performance audits not done — they need the agents. |
| 8 Roadmap | **PARTIAL** | 5 milestones, 4 open issues prioritised. Not a full backlog. |
| 9 Full delivery cycle | **VERIFIED** | Issue #1 → PR #4 → independent review → CI → merge → production verified |
| 10 Autonomous loop | **CONFIGURED** | `/operate` written. **Never executed — do not call it operational.** |

## 4. Evidence — real links

**Repository:** https://github.com/alt-india/reva-online
**Production:** https://onlinereva.in — HTTP 200, hash matches `main`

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

1. **Issue #5 — the "2.4x average salary uplift" claim.** Live twice on the
   homepage with no source, methodology, cohort or sample size. Three problems:
   it is the exact signal that triggers scepticism in this audience; quantified
   education outcome claims attract UGC and advertising-standards scrutiny; and
   it violates our own rules. **Does a real study exist?** If yes, publish the
   methodology — almost no competitor shows its working, so a sourced number is
   a genuine differentiator. If no, it must come down. Positioning decision,
   explicitly yours.

2. **Session restart** — one action unlocks all 32 agents. Nothing else does.

3. **GitHub Projects** — `gh auth refresh -h github.com -s project,read:project`

4. **Vercel Hobby is non-commercial.** If REVA Online is a commercial operation,
   the plan terms are implicated and Vercel can suspend the project. Free
   alternatives permitting commercial use: Cloudflare Pages, GitHub Pages.

## 6. What I will not claim
- The domain 404 incident root cause is **not established**. We did not prove we
  fixed it.
- `/operate`, `/feature` and most skills have **never been executed**.
- `static-checks`, `internal-links` and the uptime **failure** path have no
  negative test. They are CONFIGURED, not VERIFIED.
- Rollback is documented and **untested**.
- There is **no analytics of any kind**, therefore zero real user data. Every
  performance and conversion figure would be fabricated. None has been produced.
- Agent delegation and researcher handoffs have **never run**.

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
