---
name: feature
description: Take a feature from discovery through to verified production deployment using the full cross-functional workflow. Use for any significant new capability.
---

# /feature — Discovery to verified production

Run the nine-stage workflow in `docs/company/execution-workflow.md`. Do not skip
stages to save time; skipping review is how defects reach students.

| Stage | Who | Gate |
|---|---|---|
| 1 Discovery | `product-manager` + relevant researcher | Student problem stated in student terms |
| 2 Product definition | `product-manager` | PRD with testable acceptance criteria and a rejected alternative |
| 3 Cross-functional review | counsellor, marketing, brand, copy, AEO, UX, UI, engineering, QA | Failure scenarios identified **before** build |
| 4 Design | `ui-designer` → `design-director` | All states specified: desktop, mobile, tablet, loading, empty, error, success, hover, focus, accessibility, motion |
| 5 Implementation | `senior-developer` or `junior-developer` | Branch linked to issue; file ownership explicit; tests alongside |
| 6 Independent review | a **different** agent | Actual diff inspected at a named SHA |
| 7 QA | `qa-engineer` | Each criterion verified individually with evidence |
| 8 Release | `release-manager` | All gates pass; rollback documented |
| 9 Production verification | `release-manager` | Verified live before the issue closes |

## Hard rules
- Consider **at least two materially different approaches** for a major new
  experience, and write down why the chosen one is better.
- **Nobody reviews their own implementation.** If no independent Claude agent is
  callable, use Codex as the independent reviewer — it is a separate runtime.
- Edit `build.py` / `home.html`, never a generated page.
- Every factual claim traces to the claims register.
- Never submit to the live lead endpoint.
- Close the issue only after production verification.
