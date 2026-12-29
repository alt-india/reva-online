# Session Recovery — read this first in any new session

Work here is interrupted by usage limits, not by choice. This file exists so an
interruption costs nothing but time. If you are a new session, start here.

## 1. Orient
```bash
cd ~/Projects/reva-online
cat CLAUDE.md                      # binding operating instructions
cat docs/company/project-status.md # what is actually in flight
git log --oneline -10
git status
```

## 2. Check for CEO intervention before doing anything
```bash
gh issue list --label "ceo:hold"     --state open
gh issue list --label "ceo:cancel"   --state open
gh issue list --label "ceo:priority" --state open
gh pr list --state open
```
A `ceo:hold` or `ceo:cancel` outranks anything written in the status file.
Never merge while either is present on the issue or its PR.

## 3. Check the real state of work
```bash
gh issue list --state open --limit 30
gh pr list --state open
gh run list --limit 5
curl -sS -o /dev/null -w "production: %{http_code}\n" -L https://revaonline.in
```
GitHub Issues are authoritative. If `project-status.md` and the issue tracker
disagree, **the tracker is right** and the status file is stale — fix it.

## 4. Environment facts that are easy to get wrong
- `vercel` and `codex` live in `~/.local/node/bin`, which is **not on PATH**.
  Prefix it: `export PATH="/Users/aanchal/.local/node/bin:$PATH"`.
- Git pushes need the `gh` credential helper — if a push 403s as a different
  user, run `gh auth setup-git`.
- **Project subagents in `.claude/agents/` only load at session start.** If they
  are not callable, the session began before they existed; restart to load them.

## 5. Delegating to Codex
```bash
codex exec --sandbox workspace-write --skip-git-repo-check \
  --config 'approval_policy="never"' -C ~/Projects/reva-online "<task>" < /dev/null
```
`< /dev/null` is required or it hangs waiting on stdin. Always verify its output;
never merge it unread. On a Codex usage limit, retry after the reset window or
do the work in Claude — and say which happened.

## 6. Hard rules that survive any interruption
1. **₹0 incremental spend.** No paid anything, ever, without explicit CEO approval.
2. **Never edit the generated pages** — `index.html`, `mba.html`, `mca.html`,
   `bba.html`, `bca.html`, `about.html`, `admissions.html`, `contact.html`. Edit `build.py`,
   `home.html` or `site_pages.py` and regenerate.
3. **Never submit to the live lead endpoint.** It receives real student enquiries.
4. **Never invent a fact.** Check `docs/admissions/claims-register.md`.
5. **Never fabricate** test results, reviews, approvals or sources.
6. **Nobody approves their own implementation.**

## 7. Resuming interrupted work
Read the "In flight" section of `project-status.md`. It names the branch, the
issue and the exact next step. Verify that against `git status` and the tracker
before continuing — the status file may have been written moments before the
session died, or minutes before.

If a branch exists with uncommitted work, **do not discard it**. Inspect it,
decide whether it is worth keeping, and say what you found.

## 8. Keep this current
Update `project-status.md` **as you work**, not at the end. A session that ends
at its usage limit does not get a chance to tidy up afterwards.
