# Production takedown and restore

**State on 2026-12-27: held.** The university has not approved the site. `onlinereva.in` is
configured to serve the holding page on every path except `/robots.txt`. The
[paths checked](golive-check.md#what-was-checked-on-production) all did.

## How it is held
`APPROVED_FOR_PUBLIC = False` in `build.py` makes the build write a `vercel.json`
that sends every path to `holding.html`, and a `robots.txt` that disallows
everything. The real pages are deployed but cannot be reached. Domains stay
attached and DNS is unchanged.

**Enquiries are off while held.** Since `c2e2d75` the routes in `vercel.json` cover
`/api/lead` too, for every method, so a page loaded before the takedown cannot send one
either. We confirmed a GET shows the holding page. We never send a test POST. Between the
takedown and that commit the function was still reachable. Confirm that no
advertising points at these domains.

| Host | Response while held |
|---|---|
| `onlinereva.in` | 200, holding page |
| `www.onlinereva.in` | 307 to `onlinereva.in` |
| `onlinereva.com`, `revaonline.in`, `revaonlinemba.in`, `revaonlinemba.com` | 301 to `onlinereva.in` |

The review preview is separate, and is behind Vercel login.

These are the redirects on 2026-12-28. The site will go live on `revaonline.in`, so they are to be
reversed first: see [the domain](../../.claude/skills/golive/SKILL.md#the-domain).

## Restore, or take down again
Follow [`/golive`](../../.claude/skills/golive/SKILL.md). It covers both directions,
and it is the only procedure. Taking the site down needs no domain step. Going live needs one, once.

## Taking it down faster
If the go-live commit is still the latest production deployment, Vercel's Instant
Rollback returns to the one before it, which was held. If anything was deployed after
go-live, the previous deployment is also public and this **does not** take the site
down.

This has never been tried here. It also stops later merges reaching the domains. Read
[rollback](rollback.md) first, make the takedown commit, and promote its
deployment before closing.

## Check the current state
From any checkout. It compares with `origin/main`:
```bash
.claude/skills/golive/verify.sh holding
```
Until `revaonline.in` is the main domain in Vercel, put `BASE_URL=https://onlinereva.in` in front.

---

## History: do not follow these steps
- **2026-12-27, 13:08 UTC.** The CEO instructed the takedown. The first plan was to
  detach the domains from the Vercel project and re-attach them to restore. The first
  version of this runbook said that had been done.
- **Same day, before it was run.** `vercel domains remove` turned out to remove a
  domain from the team, not just the project, and Vercel does not let an agent approve
  it. The build switch replaced the plan (`f6dfd2b`, PR #20). The later record is that
  the domains were never detached.
- **`d08e3d7`, PR #21.** `robots.txt` was made readable while held.
- **`c2e2d75`, PR #45.** `/api/lead` was masked while held.

The old restore commands are in git history before this version. They are not needed.
