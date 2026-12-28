---
name: resume-work
description: Recover full context after an interruption or usage limit and continue where work stopped. Use at the start of any new session, or whenever context has been lost.
---

# /resume-work — Recover and continue

Work here is interrupted by usage limits. This recovers context at no cost but time.

## 1. Follow the recovery runbook
```bash
cd ~/Projects/reva-online
cat docs/company/session-recovery.md
```
Do what it says. It is the authoritative procedure and is kept current.

## 2. Check CEO intervention before anything else
```bash
gh issue list --label "ceo:hold" --state open
gh issue list --label "ceo:cancel" --state open
gh issue list --label "ceo:priority" --state open
```
These outrank the status file. Never merge while `ceo:hold` or `ceo:cancel` is present.

## 3. Reconcile status against reality
```bash
cat docs/company/project-status.md
gh issue list --state open --limit 30
gh pr list --state open
gh run list --limit 5
git status && git log --oneline -8
curl -sS -o /dev/null -w "production: %{http_code}\n" -L https://revaonline.in
```
**GitHub Issues are authoritative.** If the status file disagrees, the tracker is
right — correct the file before continuing.

## 4. Environment gotchas that waste time
- `export PATH="/Users/aanchal/.local/node/bin:$PATH"` — `vercel` and `codex` need it.
- Push 403 as another user → `gh auth setup-git`.
- Project agents not callable → the session started before they existed; restart.

## 5. Continue
Take the "NEXT STEP" from `project-status.md`, verify it still makes sense
against the tracker, and resume. Never discard an existing branch with
uncommitted work — inspect it and report what you found.

Then **update the status file as you work**, not at the end.
