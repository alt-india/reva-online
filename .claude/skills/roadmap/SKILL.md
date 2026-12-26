---
name: roadmap
description: Show prioritised product initiatives, dependencies and milestones. Use for planning and sequencing decisions.
---

# /roadmap

```bash
cd ~/Projects/reva-online
gh api repos/alt-india/reva-online/milestones --jq '.[] | "\(.title) — due \(.due_on[:10]) — open \(.open_issues) / closed \(.closed_issues)"'
gh issue list --state open --limit 40 --json number,title,labels,milestone
cat docs/product/roadmap.md 2>/dev/null
```

GitHub milestones and issues are **authoritative**. The roadmap document
explains sequencing and reasoning; it does not duplicate the task list.

## Present
- Milestones with due dates and real open/closed counts
- Ordered priorities with the dependency that gates each
- What is blocked and on what specifically
- Explicit exclusions — what we have decided **not** to do, and why

## Prioritisation basis
Student impact first, then evidence strength, then effort. The 2,000 annual
admissions figure is an **internal planning target to be validated by funnel
analysis** — never publish it, never treat it as achieved, never derive a
fabricated conversion rate from it.
