---
name: golive
description: Make REVA Online publicly visible after university approval, and verify it. Also used in reverse to take the site back down. Use when the CEO says the site is approved and should go live.
---

# /golive: publish the approved site, or take it down

**Only the CEO decides this.** Do not start until the CEO has said, in this
conversation or on the GitHub issue, that the university has approved the site
and it should go live. Approval of a design, a preview or a merge is not that.

## How the switch works
`build.py` has one line, `APPROVED_FOR_PUBLIC`. Changing it and rebuilding
changes three files.

| | `False`, held | `True`, public |
|---|---|---|
| `vercel.json` | Sends every path except `/robots.txt` to `holding.html` | **Deleted**. Do not add one back: it could change URLs that search engines know |
| `robots.txt` | Disallows everything | Allows everything and names the sitemap |
| `/api/lead` | Masked. No enquiry can be sent | Works |
| Analytics | Never emitted | Emitted only if `GA4_MEASUREMENT_ID` is set |

The real pages are deployed in both states. Vercel deploys `main` when it changes.
Domains stay attached and DNS is never touched.

## Before going live
- [ ] The CEO's go-live instruction is recorded on a GitHub issue.
- [ ] No open `ceo:hold` or `ceo:cancel`.
- [ ] Open P1 issues are fixed, or the CEO has accepted them by name:
      `gh issue list --label priority:P1 --state open`
- [ ] What the university approved on the review preview is what is on `main`.
      `git fetch origin && git diff --stat origin/main origin/review` should list only
      `build.py`, `robots.txt` and `vercel.json`, plus the six pages if an analytics ID is set.
- [ ] Someone who can open the lead spreadsheet is available. Our tests never send
      an enquiry, so the first real one is the first proof that delivery works.

## Go live
Run one step at a time. **If any command fails, stop and report it.** Do not
work around a failed check.

**1. Prepare the change.** This needs a clean checkout. It makes one local commit
on a new branch from the latest `main`, and stops if anything unexpected changed.
```bash
cd ~/Projects/reva-online
.claude/skills/golive/prepare.sh public
```

**2. Open a pull request.**
```bash
git push -u origin HEAD
gh pr create --base main --title "Approved for public release" \
  --body "CEO instruction: <link>. Takes the site out of the holding state."
```

**3. Get it reviewed** by someone who did not prepare it. They read the whole
diff and record the commit SHA they reviewed on the pull request.

**4. Require passing checks.** GitHub does not enforce this: `main` has no branch
protection. All of `static-checks`, `verify-generated-output` and `Vercel` must be
listed and passing.
```bash
gh pr checks --watch --fail-fast
```

**5. Merge exactly what was reviewed.** Recheck the control labels first. If `main`
has moved since step 1, start again from step 1.
```bash
gh issue list --label ceo:hold --state open; gh issue list --label ceo:cancel --state open
git fetch origin && git merge-base --is-ancestor origin/main HEAD && echo "main has not moved"
gh pr merge --squash --match-head-commit <reviewed-sha>
```

**6. Verify production.**
```bash
git fetch origin && git switch --detach origin/main
gh api repos/alt-india/reva-online/commits/$(git rev-parse HEAD)/status \
  --jq '.statuses[] | .context + " " + .state'     # Vercel success
.claude/skills/golive/verify.sh public
gh workflow run uptime.yml                          # then read the run
```
`verify.sh` sends only GET requests and tries for about five minutes. It passes only
if every page, the sitemap, `style.css` and `main.js` are byte-for-byte the files in
this commit, canonical URLs are right, a missing page returns 404, the enquiry
function is reachable, and the other five hosts redirect to `onlinereva.in`.
**Say the site is live only if it prints `VERIFIED`.** An error or a timeout is not
evidence either way.

**7. Look at it.** Open the homepage and each programme page on a phone. Open the
enquiry form and close it. Do not submit it.

### If verification fails
- Holding page still showing: check the Vercel status in step 6. If the project was
  rolled back earlier, new merges do not reach the domains. See
  [rollback](../../../docs/runbooks/rollback.md).
- Wrong or broken pages are public: take the site down, below, then investigate.

### Afterwards
- `CLAUDE.md` and the notice in all 32 agent files still say the site is not live.
  Correct them in a normal pull request, with `tools/check_agent_notices.py`.
- Search engines were told to stay away while the site was held. Returning to
  results can take days or weeks. If Search Console is set up, request indexing.
- Record the release in `docs/releases/`: UTC time, commit, checks and gaps.

## Take it down
The same steps with `holding` in place of `public`:
```bash
.claude/skills/golive/prepare.sh holding     # step 1
.claude/skills/golive/verify.sh holding      # step 6
```
In an emergency the CEO's instruction is enough to start and review can be brief,
but the checks and the verification still apply. For anything faster, see
[production takedown](../../../docs/runbooks/production-takedown.md).

## Never
- Run `vercel domains remove`, detach a domain or change DNS. The first removes the
  domain from the team, and none of them is needed.
- Push straight to `main`, or use `git add -A` on a checkout you have not checked.
- Send a test enquiry to production.
