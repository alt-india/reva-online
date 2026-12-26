---
name: standup
description: Generate a short factual progress update. Use for a quick status check without the full executive briefing.
---

# /standup

Short. Factual. No padding. If nothing moved, say nothing moved.

```bash
cd ~/Projects/reva-online
git log --oneline --since="1 day ago"
gh issue list --state open --limit 15 --json number,title,labels
gh pr list --state open
gh run list --limit 5
curl -sS -o /dev/null -w "production: %{http_code}\n" -L https://onlinereva.in
```

## Format
- **Shipped:** what merged and was production-verified, with links
- **In flight:** issue, agent, stage
- **Blocked:** the exact blocker, and what continues regardless
- **Next:** the single next action

## Rules
Never invent activity, progress percentages or agent work. "No progress since
yesterday" is a valid and useful standup. Do not pad it into something that
sounds busier.
