---
name: ship
description: Prepare, verify, merge and production-verify an eligible release. Use when a change is ready to go live.
---

# /ship — Release

Acts as `release-manager`. **You may not ship a change you authored** — if you
wrote it, the independent review must come from another agent or from Codex.

## Pre-merge verification — every item, every time
```bash
cd ~/Projects/reva-online
gh pr view <n> --json headRefOid,mergeable,mergeStateStatus,labels
gh pr checks <n>
gh issue list --label "ceo:hold" --state open
gh issue list --label "ceo:cancel" --state open
```

- [ ] Head SHA matches the SHA every review record refers to
- [ ] Reviews invalidated by later commits have been redone
- [ ] All required CI checks pass — **read the run**, do not assume
- [ ] Preview deployment loads and the change is visibly present
- [ ] All applicable internal reviews complete, recorded in `docs/releases/`
- [ ] No unresolved blocking finding
- [ ] No merge conflict; branch current with `main`
- [ ] **`ceo:hold` / `ceo:cancel` rechecked now**, not earlier
- [ ] No active human changes the merge would overwrite
- [ ] Rollback documented — `docs/runbooks/rollback.md`
- [ ] The implementer of this change is not me

## Merge
Use GitHub auto-merge where available, otherwise a normal authenticated squash
merge. **Never** bypass branch protection, required approvals or org rules.
**Never** use an administrator override. Never fabricate a GitHub approval —
agents share the `alt-india` identity and are not separate authenticated reviewers.

## After merge — Stage 9, not optional
```bash
curl -sS -L -o /tmp/prod.html -w "HTTP %{http_code}\n" https://onlinereva.in
shasum -a 256 /tmp/prod.html index.html   # should match
```
Verify the changed functionality live, with safe non-destructive checks only.
Write a release record to `docs/releases/`. Close the issue with the evidence.

If a confirmed serious regression appears, follow the rollback runbook using the
last known-good deployment.
