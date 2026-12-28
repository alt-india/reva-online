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

## The domain
The site goes live on `revaonline.in` (CEO, 2026-12-28, issue #49). On that date Vercel still
redirected it to `onlinereva.in`. This has to be reversed once, before going live, in the
Vercel project under Settings, Domains, in this order so that there is never a loop:
1. `revaonline.in`: serve production, no redirect.
2. `onlinereva.in`, `www.onlinereva.in`, `onlinereva.com`, `revaonlinemba.in` and
   `revaonlinemba.com`: redirect to `revaonline.in`.

The old redirect is sent with `max-age=0, must-revalidate`, so browsers do not keep it.
`www.revaonline.in` already redirects to `revaonline.in`. Until this is done, `verify.sh` fails
and `merge.sh public` stops. To check the holding page meanwhile:
`BASE_URL=https://onlinereva.in .claude/skills/golive/verify.sh holding`

## Before going live
- [ ] The CEO's go-live instruction is recorded on a GitHub issue.
- [ ] No open `ceo:hold` or `ceo:cancel`.
- [ ] Open P1 issues are fixed, or the CEO has accepted them by name:
      `gh issue list --label priority:P1 --state open`
- [ ] The full SHA of the preview commit the university approved is recorded on that
      issue. It is the `review` commit that was on the preview when they looked at it.
- [ ] `revaonline.in` is the main domain: `.claude/skills/golive/verify.sh holding` prints `VERIFIED`.
- [ ] Someone who can open the lead spreadsheet is available. Our tests never send
      an enquiry, so the first real one is the first proof that delivery works.

## Go live
Run one step at a time. **If any command fails, stop and report it.** Do not
work around a failed check.

**1. Prepare the change.** This needs a clean checkout. It makes one local commit
on a new branch from the latest `main`. It stops unless the contents of every file the
site is built from or serves, `build.py` included, are identical to the approved commit.
```bash
cd ~/Projects/reva-online
.claude/skills/golive/prepare.sh public <approved-preview-sha>
```
If it reports a difference, `main` is not what was approved. Do not edit around it:
get the current preview approved, or take the extra change out of `main`.

**2. Open a pull request.**
```bash
git push -u origin HEAD
gh pr create --base main --title "Approved for public release" \
  --body "CEO instruction: <link>. Approved preview: <approved-preview-sha>."
```

**3. Get it reviewed** by someone who did not prepare it. They read the whole diff,
check the approved SHA against the CEO's issue, and record the commit SHA they
reviewed on the pull request. Ask everyone to stop merging to `main` until step 5 is done.

**4. Merge. This puts the site live.**
```bash
.claude/skills/golive/merge.sh public <pr-number> <reviewed-sha> <approved-preview-sha>
```
It waits for the checks, then merges only if `static-checks`, `verify-generated-output`
and `Vercel` passed, there is no open `ceo:hold` or `ceo:cancel`, `main` has not moved,
and the reviewed commit is the approved site. GitHub cannot lock `main` during a merge,
so it then compares the merged result too, and prints the exact merge SHA. **Exit code 3 means the merge may already be
live and is not confirmed:** look at once, and take the site down if anything unapproved
is public.

**5. Verify production**, using the merge SHA that step 4 printed. Never look it up
from `main`: by then `main` may hold something newer that nobody approved.
```bash
.claude/skills/golive/verify.sh public <merge-sha>
gh workflow run uptime.yml                          # then read the run
```
`verify.sh` sends only GET requests and tries for about five minutes. It passes only if
every page, the sitemap, `style.css`, `main.js` and the share images are byte-for-byte
the files in `<merge-sha>`, canonical URLs are right, a missing page returns 404, a GET to the
enquiry function is refused with 405, and the other six hosts redirect to `revaonline.in`.

It refuses to run without the SHA, and stops if `main` is anything else at the start or
after any round of checks.

It cannot see which deployment is serving. Check that separately: in Vercel, the
**Production Deployment** tile must show the same `<merge-sha>`.
**Say the site is live only if `verify.sh` prints `VERIFIED` and the commit matches.**

**6. Look at it.** Open the homepage and each programme page on a phone. Open the
enquiry form and close it. Do not submit it.

### If verification fails
- `main` is not the merge SHA: something landed after the merge and may be live. **Do not
  rerun with the newer SHA.** Run `git diff <merge-sha> origin/main`. If it touches anything
  outside `docs`, `.claude`, `.github`, `tools` or `.md` files, take the site down. If not,
  the newer SHA may be used once someone else has read that diff and recorded it on the
  pull request.
- Holding page still showing: check the Production Deployment tile. If the project was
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
The same steps with `holding`, which needs no approved SHA:
```bash
.claude/skills/golive/prepare.sh holding                                # step 1
.claude/skills/golive/merge.sh holding <pr-number> <reviewed-sha>       # step 4
.claude/skills/golive/verify.sh holding                                 # step 5
```
In an emergency the CEO's instruction is enough to start and review can be brief,
but the checks and the verification still apply. For anything faster, see
[production takedown](../../../docs/runbooks/production-takedown.md).

## Never
- Run `vercel domains remove`, detach a domain or change DNS. The first removes the
  domain from the team, and none of them is needed.
- Push straight to `main`, or use `git add -A` on a checkout you have not checked.
- Send a test enquiry to production.
