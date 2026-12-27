# Go-live runbook check

**Checked:** 2026-12-27, the [`/golive`](../../.claude/skills/golive/SKILL.md) steps against
`main` at `c2e2d75`. **The steps match the code. They have not been run for real.**
Check again if `build.py`, the workflows or `api/lead.js` change.

| Step says | What the code does | Match |
|---|---|---|
| One line controls visibility | One `APPROVED_FOR_PUBLIC` in `build.py`, now `False` | Yes |
| Going public changes three files | `build.py` writes a new `robots.txt` and deletes `vercel.json` | Yes |
| Pages change only with an analytics ID | The ID is empty, so they do not | Yes |
| Held: everything but `/robots.txt` is masked | Two routes in `vercel.json`. `verify.sh holding` passed on production, 16:20 UTC | Yes |
| Held: no enquiry can be sent | `/api/lead` serves the holding page | Yes |
| Public: a GET to `/api/lead` returns 405 | `api/lead.js` refuses anything but POST before reading it | Yes |
| Three checks must pass | `static-checks`, `verify-generated-output` and `Vercel` report on pull requests | Yes |
| Checks are not enforced | `main` has no branch protection | Yes |
| Squash merge | Allowed in the repository settings | Yes |
| Merging to `main` deploys | Vercel reported success on `c2e2d75` | Yes |
| The uptime check works in both states | It reads the switch on `main` and expects the matching page | Yes |
| Other five hosts redirect to `onlinereva.in` | `www` returns 307, the other four 301. Both accepted | Yes |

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
| On a made-up repository and local server | `prepare.sh` both ways, and six cases where it must stop. `verify.sh public` against good, late, empty, failing, held, stale and missing servers |
| Never run | `prepare.sh` on this repository, `verify.sh public` on production, the push, review, merge and takedown steps, any Vercel rollback |
| Cannot be tested safely beforehand | That a real enquiry arrives. Have someone watching the lead spreadsheet on the day |
