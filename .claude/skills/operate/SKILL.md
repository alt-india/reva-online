---
name: operate
description: Run one complete bounded autonomous operating cycle — check interventions, triage, select the highest-priority ready task, execute, review, test, merge and verify. Use to advance the project without specific instruction.
---

# /operate — One bounded operating cycle

**One cycle. Then stop and report.** Do not chain cycles. Do not create work to
stay busy.

## 1. CEO interventions first
```bash
gh issue list --label "ceo:hold" --state open
gh issue list --label "ceo:cancel" --state open
gh issue list --label "ceo:priority" --state open
gh issue list --label "ceo:resume" --state open
```
Honour these before anything else. They outrank the roadmap.

## 2. Assess
```bash
gh issue list --state open --limit 30 --json number,title,labels,milestone
gh pr list --state open --json number,title,statusCheckRollup
gh run list --limit 5
curl -sS -o /dev/null -w "production: %{http_code}\n" -L https://onlinereva.in
cat docs/company/project-status.md
```

## 3. Act, in this order
1. **Production down** → incident response, pre-empts everything.
2. **PR with passing gates** → `/ship` it.
3. **PR with failing CI** → fix it.
4. **P0/P1 bug** → `/fix`.
5. **Resolvable blocker** → resolve it.
6. **Otherwise** → highest-priority `state:ready` issue.
7. **Nothing actionable** → **say so and stop.** This is a correct outcome.

## 4. Execute
Activate only the agents the task needs — **maximum three concurrent**. Push
volume work to Codex, whose quota is a separate pool. Follow `/feature` or
`/fix` as appropriate. Review independently. Test. Merge only through `/ship`.

## 5. Record before you finish
Update `docs/company/project-status.md` **as you go**, not at the end — this
session may hit a usage limit without warning. Update the issue. Then report
concisely.

## Guardrails
- Three failed attempts at the same failure → change approach, record the
  blocker, or move on. Never a fourth.
- Exponential backoff on repeated infrastructure failures.
- **Never regenerate an audit or document without new information.**
- Never stall the organisation because one task is blocked.
- Never promise persistent background execution beyond what this environment
  actually does — it stops when the session stops.
