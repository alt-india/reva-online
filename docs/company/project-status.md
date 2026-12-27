# Project status

**Updated:** 2026-12-27, 16:25 UTC, by chief-of-staff. `main` is at `c2e2d75`.
GitHub Issues win if they disagree with this file.

## Where we are
- **The site is not public.** The university has not approved it. `onlinereva.in` serves the
  holding page on every path [we checked](../runbooks/golive-check.md#what-was-checked-on-production)
  except `/robots.txt`. The routing configuration also blocks enquiries.
- **The full site is on the review preview**, behind Vercel login. The preview is behind
  `main` and has none of today's workstream changes yet.
- **Current goal:** a preview ready to show the university by 07:00 IST on 28 December. See
  [current goal](10-current-goal.md).

## In flight
WS1 to WS9, issues #32 to #40, each on a `ws/` branch in `~/Projects/reva-worktrees/`. None is
merged. WS10 and WS12 are merged. Who does what is in the
[responsibility matrix](responsibility-matrix.md).

## Finished since the last update
| What | Where |
|---|---|
| Enquiries go through our own function | PR #11 |
| Structured data, and corrected MBA and MCA eligibility | PR #13 |
| Phone layout, accessibility and image loading passes | PR #14, #26, #30 |
| Takedown, holding page and launch switch | PR #19, #20, #21 |
| 404 page | PR #27 |
| Honest failure message on the form; analytics code | PR #29 |
| Browser checks at nine widths | PR #43 |
| CI that covers both launch states; enquiries masked while held | PR #45 |

## Needs the CEO
1. **Go live**, once the university approves. Nobody else decides this.
2. **Questions for the university** ([#31](https://github.com/alt-india/reva-online/issues/31)):
   instalments, extra charges, refunds, class times, start dates, and the partner's name.
   The consent text covers contact by that partner, whom the site does not name.
3. **The 75% seats figure** is the same on all four pages. The official MBA page shows it,
   so it is allowed, but it does not change. Keep it or not?
4. **Vercel Hobby is for non-commercial use.** Settle this before going live
   ([ADR 0005](../decisions/0005-free-tiers-only.md)).
5. **The old Google script address is still in public git history**
   ([ADR 0004](../decisions/0004-lead-proxy.md)). Its owner should decide whether to change it.
6. **A GA4 ID**, if we want visitor numbers ([setup](../metrics/analytics-setup.md)).
7. **Branch protection on `main`.** Free on a public repository. Without it, nothing stops a
   merge or push with failing checks, and that includes the launch switch.

## Not proven
- That an enquiry reaches the Google script through our function.
- That Vercel rollback works here.
- How the site behaves on a real phone. All checks so far are emulated.
- What caused the domain failure on 26 December.
- Any visitor or conversion number. We have none.
