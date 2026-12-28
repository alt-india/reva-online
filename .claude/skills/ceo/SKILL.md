---
name: ceo
description: Executive summary of the REVA Online organisation — current objective, health, what shipped, what is in flight, critical bugs, open PRs, blockers, quality scorecard and the next three priorities. Use when the CEO asks for status or a briefing.
---

# /ceo — Executive dashboard

Produce a briefing the CEO can read in under two minutes. Short, factual, no padding.

## Gather first — never report from memory
```bash
cd ~/Projects/reva-online
git log --oneline -8
gh issue list --state open --limit 30 --json number,title,labels,milestone
gh pr list --state open --json number,title,statusCheckRollup
gh run list --limit 5
gh issue list --label "ceo:hold" --state open
curl -sS -o /dev/null -w "production: %{http_code}\n" -L https://revaonline.in
cat docs/company/project-status.md
```

## Report format
1. **Current objective** and milestone, with the due date.
2. **Health** — one line. If production is down, that is the whole first line.
3. **Shipped** since last briefing — with links.
4. **In flight** — issue, owner agent, stage.
5. **Critical bugs** — P0/P1 only.
6. **Open PRs** — with gate status.
7. **Blocked** — the exact blocker and what is proceeding regardless.
8. **Quality scorecard** — from `docs/metrics/`. Mark unmeasured items `UNKNOWN`.
9. **Decisions needing the CEO** — only genuine escalations.
10. **Next three priorities.**

## Rules
- **Never invent** conversion data, traffic, leads, admissions, completion
  percentages or agent activity. Label anything unmeasured as `UNKNOWN`.
- Distinguish CREATED / CONFIGURED / TESTED / VERIFIED / BLOCKED.
- Never describe untested automation as operational.
- If something is behind, say so first.
