# Rolling back a REVA Online release

**Status — UNTESTED.** Keep this status until an operator actually performs
the procedure and verifies the outcome. Reading documentation or inspecting
a deployment does not count as a test.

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

Production is `onlinereva.in` on Vercel Hobby. Releases have historically been
CLI pushes. A Git revert alone does not change live traffic, and a Vercel
rollback leaves the repository unchanged. Track both actions in the incident.

Hobby allows Instant Rollback only to the immediately previous production
deployment. If that target is unsafe or unavailable, prepare a corrected
release through the normal review and CLI deployment process. Never upgrade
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

Confirm the active ID in Vercel. In a fresh session check HTTPS on both
`onlinereva.in` and `www.onlinereva.in`. Follow redirects and verify the final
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
Have the releaser confirm which deployment serves production after the next
CLI release and repeat the production checks. Record operator, UTC times,
target IDs, revert reference, checks, failures and remaining gaps in the issue.
Mark only routes actually exercised and verified as tested, with dated evidence.

Consult Vercel’s [Instant Rollback guide](https://vercel.com/docs/instant-rollback)
and [CLI reference](https://vercel.com/docs/cli/rollback) for provider details.
