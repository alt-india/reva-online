# Go-live runbook check

**Checked:** 2026-12-27, the [`/golive`](../../.claude/skills/golive/SKILL.md) steps against
`main` at `c2e2d75`, and revised the same day after an independent review by Codex.
**The steps match the code. They have not been run for real.**
Check again if `build.py`, the workflows or `api/lead.js` change.

**Since then:** on 2026-12-28 the go-live domain became `revaonline.in` (issue #49). This page
records the check as it was run, when the main domain was `onlinereva.in`. The domain step is in
[`/golive`](../../.claude/skills/golive/SKILL.md#the-domain).

| Step says | What the code does | Match |
|---|---|---|
| One line controls visibility | One `APPROVED_FOR_PUBLIC` in `build.py`, now `False` | Yes |
| Going public changes three files | `build.py` writes a new `robots.txt` and deletes `vercel.json` | Yes |
| Pages change only with an analytics ID | The ID is empty, so they do not | Yes |
| Held: everything but `/robots.txt` is masked | Two routes in `vercel.json`. Production evidence is below | Yes |
| Held: no enquiry can be sent | The catch-all route in `vercel.json` has no method condition, so it covers a POST. This comes from the configuration: no POST was sent | Yes, by configuration |
| Public: a GET to `/api/lead` returns 405 | `api/lead.js` refuses anything but POST before reading it | Yes |
| Three checks must pass | `static-checks`, `verify-generated-output` and `Vercel` report on pull requests | Yes |
| Checks are not enforced | `main` has no branch protection | Yes |
| Squash merge | Allowed in the repository settings | Yes |
| Merging to `main` deploys | Vercel reported a successful deployment for `c2e2d75`. That shows it was built, not that the domains serve it | Yes |
| Only the approved site can go live | `prepare.sh` and `merge.sh` compare file contents with the approved commit, and `merge.sh` compares the merged result again. `verify.sh public` accepts only the merge SHA, and only while `main` is exactly that commit | Yes |
| The uptime check works in both states | It reads the switch on `main` and expects the matching page | Yes |
| Other five hosts redirect to `onlinereva.in` | `www` returns 307, the other four 301. Both accepted | Yes |

## What was checked on production
`verify.sh holding`, 16:38 UTC on 2026-12-27, GET requests only:
- `/`, `/index.html`, the four programme pages, `/sitemap.xml`, `/api/lead` and a made-up path
  each returned 200 with exactly the bytes of `holding.html` at `c2e2d75`.
- `/robots.txt` returned exactly the committed file, which disallows everything.
- `/mba.html` on each of the other five hosts redirected to `onlinereva.in/mba.html`.

**Not shown by this:** which deployment is serving. Other held commits have the same holding
page. Confirm the commit on Vercel's Production Deployment tile. That has not been done.

## Fix before going live
1. **`tools/check_seo.py` must be on `main`.** It is only on `ws/4-seo`. Until that merges,
   `prepare.sh public` stops without committing. Taking the site down does not need it.
2. **The comment above the switch in `build.py` is wrong.** It says the domains are detached
   and must be re-attached. They are attached. Ignore it, and correct it.

After going live, correct `CLAUDE.md` and the 32 agent files, which say the site is not live.

## Tested, and not
| | |
|---|---|
| On production | `verify.sh holding` only |
| On a made-up repository, local server and stand-in for `gh` | `prepare.sh` and `merge.sh` both ways. Stops for: unapproved content or comment changes in `build.py`, a changed stylesheet, a wrong, short or never-reviewed SHA, `git status` failing, a failed or non-empty control-label lookup, failed or missing checks, a different pull request head, and `main` moving before or during the merge. `verify.sh` against good, late, empty, failing, held, stale and missing servers, after a rollback with and without a commit, without a merge SHA, and with `main` moving before and during the checks |
| Never run | `prepare.sh` and `merge.sh` on this repository, `verify.sh public` on production, the push, review, merge and takedown steps, any Vercel rollback |
| Cannot be tested safely beforehand | That a real enquiry arrives. Have someone watching the lead spreadsheet on the day |
