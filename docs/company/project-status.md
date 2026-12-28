# Project status

**Updated:** 2026-12-28, by chief-of-staff, with the full-screen banners (issue #51).
GitHub Issues win if they disagree with this file.

## Where we are
- **The site is not public.** The university has not approved it. `onlinereva.in` serves the
  holding page on every path [we checked](../runbooks/golive-check.md#what-was-checked-on-production)
  except `/robots.txt`. The routing configuration also blocks enquiries.
- **The site is finished and ready to show** on the review preview, behind Vercel login. The
  presenter follows [presentation day](../runbooks/presentation-day.md).
- **Next:** the university's review, then the CEO's decision to go live.

## In flight
Nothing. WS1 to WS12 are merged. New work starts from the university's comments.

## Finished since the last update
| What | Where |
|---|---|
| Student Corner and Resources menus, three hero items and the footer partner line removed; `revaonline.in` set as the site's address | Issue #49 |
| Banners on the homepage and four programme pages fill the screen at one height; phones get smaller portraits | Issue #51, PR #52 |
| All photographs replaced with the CEO's high-resolution set | Issue #47 |
| Homepage and four programme pages redesigned; form, copy, search, accessibility and speed work; documentation | PR #46 |
| Browser checks in CI: overflow, accessibility and the enquiry form | PR #46 |
| Enquiries go through our own function | PR #11 |
| Structured data, and corrected MBA and MCA eligibility | PR #13 |
| Phone layout, accessibility and image loading passes | PR #14, #26, #30 |
| Takedown, holding page and launch switch | PR #19, #20, #21 |
| 404 page | PR #27 |
| Honest failure message on the form; analytics code | PR #29 |
| Browser checks at nine widths | PR #43 |
| CI that covers both launch states; enquiries masked while held | PR #45 |

## Needs the CEO
1. **Go live**, once the university approves. Nobody else decides this. Before that, Vercel must
   [make `revaonline.in` the main domain](../../.claude/skills/golive/SKILL.md#the-domain). It still
   redirects to `onlinereva.in`.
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
7. **Photo rights and consent** for the set supplied on 28 December are not recorded. Confirm
   both before going live.
8. **Branch protection on `main`.** Free on a public repository. Without it, nothing stops a
   merge or push with failing checks, and that includes the launch switch.

## Not proven
- That an enquiry reaches the Google script through our function.
- That Vercel rollback works here.
- How the site behaves on a real phone, in Safari or Firefox, or with a screen reader. All
  checks so far use Chrome, and phones are emulated.
- What caused the domain failure on 26 December.
- Any visitor or conversion number. We have none.
