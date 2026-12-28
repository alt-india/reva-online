# Rolling back a REVA Online release

**Status — PARTIALLY TESTED, 2026-12-27.** The git path is verified. The
Vercel path is not. See the drill results below for which is which. Reading these
steps does not count as a test.

## Before any Vercel rollback: two risks

1. **It can expose the unapproved site.** A rollback restores the old deployment's
   routing as well as its pages. While the site is held, check that the target is
   also held. A deployment from before `f6dfd2b` (2026-12-27, 13:13 UTC) has no holding
   page. One from before `c2e2d75` leaves `/api/lead` open.
2. **It stops later merges reaching the domains.** Vercel turns off automatic
   assignment of production domains after a rollback, so a later fix, go-live or
   takedown on `main` has no public effect until someone promotes a deployment.
   Vercel calls that "undoing" the rollback, and you choose which deployment. Promote the
   corrected one, **never the one you rolled back from**.

Source: [Vercel, Instant Rollback](https://vercel.com/docs/instant-rollback), read
2026-12-27. Neither has been exercised here.

## Decide whether to roll back

Use rollback when a release introduced serious harm and a known good version
removes it. Examples include broken programme navigation across phones or a
newly published incorrect admissions claim. Check that the previous version
is still safe, including its claims, scripts and enquiry destination.

Record the symptom, affected URLs, UTC time, current production deployment ID,
previous deployment ID and associated revisions where known. Pause competing
releases. Identify the authorised releaser, independent of the implementer.
Compare the deployment URL with both production domains before changing traffic.

If the deployment works but the domains fail, investigate domain assignment,
DNS and routing first. See the [domain incident](incident-2026-12-26-domain-404.md).
A rollback cannot repair an external lead service, retract sent data or revoke
exposed credentials. Escalate those incidents separately. Prefer a reviewed
forward fix for a minor defect or when reverting would restore a worse problem.

## Restore production

Production is on Vercel Hobby, at `onlinereva.in` until `revaonline.in` takes over
([the domain](../../.claude/skills/golive/SKILL.md#the-domain)). Merging to `main` deploys it: Vercel
reports a deployment on each merge commit. So a merged revert does change
live traffic, unless a Vercel rollback is in force. A Vercel rollback leaves the
repository unchanged. Track both actions in the incident.

Hobby allows Instant Rollback only to the immediately previous production
deployment. If that target is unsafe or unavailable, prepare a corrected
release through normal review and merge. Never upgrade
the plan. Choose **one** of the following routes for an eligible target.

### Dashboard

Open the correct Vercel account and the `reva-online` project overview.
On the Production Deployment tile choose **Instant Rollback**. Match the
current and target IDs to the incident record. Review the affected domains
and configuration, then confirm only if they match. Wait for completion.
The restored deployment retains its original build configuration.

### CLI

Use an authenticated Vercel CLI from a directory already linked to the correct
team and project. Confirm the scope and target in the dashboard. Replace
`PREVIOUS_ID` with the verified previous production deployment ID.

```sh
vercel rollback PREVIOUS_ID
vercel rollback status
```

Review the prompt before confirming. If the command times out, check status
before retrying. A job can continue after the client stops waiting. If the
target differs or the operation fails, stop and record the error without secrets.

## Verify production immediately

Confirm the active deployment and its commit on the Production Deployment tile in Vercel.
Then check what is served against **that commit**, because `main` still has the bad release:

```sh
.claude/skills/golive/verify.sh holding <commit-of-the-restored-deployment>
```

The rollback worked only if the tile shows that commit and this prints `VERIFIED`. The
`NOT FINISHED` line under it means `main` still differs: the incident stays open until
the section on closing, below, is done.

This works only for a rollback to the holding page. `verify.sh public` always requires
`main` to be the commit it checks, so a rollback to an older public version is checked by
eye, below, until the correction is merged and promoted.

If the site should be public, also check it by eye. In a fresh session check HTTPS on both
`revaonline.in` and `www.revaonline.in`. Follow redirects and verify the final
host, HTTP 200 and recognisable restored content. Compare a specific changed
heading or asset with the intended deployment to detect stale or incorrect HTML.

Visit the homepage and all four programme pages. Check CSS, images, JavaScript,
mobile navigation and the original failing steps. Open and dismiss the enquiry
form without submitting. Never contact the live endpoint or follow communication
links. Test submission only in an [isolated mock](../testing/strategy.md).
If symptoms persist, keep the incident open and investigate routing, caching
or external dependencies. Do not wait for the six-hour uptime check.

## Reconcile the repository before the next release

Identify the offending merge from release evidence. On a clean recovery branch
based on the current release branch, inspect the parents in order. Substitute
the actual merge SHA below. Run the second command only if parent one is the
pre-merge history to preserve.

```sh
git show --no-patch --format='%H %P %s' MERGE_SHA
git revert -m 1 MERGE_SHA
```

The mainline number selects the parent to keep. For an ordinary single-parent
squash commit use `git revert COMMIT_SHA` instead. If conflicts make the result
uncertain, use `git revert --abort` during the revert and reassess. Preserve
unrelated later work. Resolve template changes in `build.py` or `home.html`,
run `python3 build.py` and include regenerated changes with their sources.
Never hand-edit generated pages or rewrite shared history.

Require CI, independent review and QA before merging the recovery change.

If the rollback took a public site back to the holding page, the correction is the
takedown commit: `prepare.sh holding`, review, then `merge.sh holding`, as in
[`/golive`](../../.claude/skills/golive/SKILL.md). Without it `main` still says public, and
the next promotion puts the site back up.

## Close the incident: all four, in order

1. The correction is merged to `main`.
2. **The corrected deployment is promoted.** After a Vercel rollback the merge alone does
   not reach the domains. On the Production Deployment tile choose **Manage**, select the
   deployment built from the current `main` commit, and confirm. This also turns automatic
   domain assignment back on.
3. The tile shows the current `main` commit, and `verify.sh holding` with no commit,
   or `verify.sh public <merge-sha>` with the correction's merge SHA, prints `VERIFIED`.
4. The issue records the operator, UTC times, deployment IDs, correction, checks,
   failures and remaining gaps.

Mark only routes actually exercised and verified as tested, with dated evidence.

Consult Vercel’s [Instant Rollback guide](https://vercel.com/docs/instant-rollback)
and [CLI reference](https://vercel.com/docs/cli/rollback) for provider details.


## Drill results — 2026-12-27

Run on a scratch branch off `main`, which was never modified. Production was in
holding state throughout, so nothing publicly visible could be affected — the
safest window available for this.

| Step | Expected | Actual | Result |
|---|---|---|---|
| `git revert -m 1` of a squash merge | clean revert | 6 files changed, `404.html` deleted | **pass** |
| `python3 build.py` after revert | regenerates consistently | `state: HOLDING`, no errors | **pass** |
| Working tree after revert + rebuild | clean, no drift | zero changes | **pass** |
| Revert the revert | restores the change | `404.html` restored, tree clean | **pass** |

The git path is **verified**: a merge can be reversed, the build stays
consistent across the reversal, and the reversal is itself reversible.

### Still untested, and why
`vercel rollback <deployment>` was **not** run. The permission classifier in
this environment blocks it as a production-affecting command, which is correct
behaviour, and it was not worked around. So the Vercel-side instant rollback to
a previous deployment remains an assumption.

That matters, because the two paths cover different failures. `git revert`
fixes a bad change; `vercel rollback` fixes a bad *deployment* — a broken build
or a platform fault where reverting source would not help. Until it is
exercised, do not describe the Vercel path as proven.

To test it, someone with permission should run, while the site is still in
holding state:
```bash
vercel ls reva-online                      # note the current and previous production ids
vercel rollback <previous-deployment-url>  # then confirm production serves it
```
and record the outcome here.
