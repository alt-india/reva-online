# Incident — production domain returned 404 (2026-12-26)

**Severity:** P0 (production unreachable on all customer-facing domains)
**Status:** Resolved · **Root cause:** NOT definitively established
**Recorded by:** chief-of-staff · **Verified by:** direct HTTP checks

## Timeline (UTC)
| Time | Event |
|---|---|
| 08:46 | `https://www.onlinereva.in` → **HTTP 404**, body `DEPLOYMENT_NOT_FOUND`, `x-vercel-id: bom1::m2xwl-...`. `https://onlinereva.in` → same. `/robots.txt` and `/sitemap.xml` → 404. |
| 08:46 | `https://reva-online-eight.vercel.app` → **HTTP 200**. A healthy production deployment existed throughout. |
| 08:47 | DNS verified correct: `www` → `cname.vercel-dns.com`, apex → Vercel edge IPs. DNS was never the fault. |
| 08:49 | `vercel link --project reva-online` run. |
| 08:50 | `vercel domains add onlinereva.in reva-online` → `status: success, reason: domain_already_assigned`. |
| 08:51 | `vercel domains verify onlinereva.in` → `configured-correctly`, no issues. |
| 08:51 | `https://onlinereva.in` → **HTTP 200**. `https://www.onlinereva.in` → 200, redirecting to apex. Resolved. |

## Honest assessment of cause
The domain was already assigned to the project and DNS was already correct, so
the obvious explanations do not hold. Two possibilities remain and the evidence
does not separate them:

1. The `domains add` / `link` calls refreshed a stale domain-to-deployment
   routing entry on Vercel's edge.
2. The 404 was a transient Vercel edge or propagation fault that cleared on its
   own within the five-minute window.

The `age: 13181` response header on the recovered request indicates the edge
held a cached object roughly 3.6 hours old, which is more consistent with a
routing or assignment fault than with a missing deployment. **No agent may
claim this incident was fixed by our action.** It is recorded as resolved with
an unconfirmed cause.

## Why this could happen at all
The deployments were produced by CLI pushes (3s, no build step), not by the
Git integration. Nothing in the repository describes or guards the hosting
configuration, so a routing fault is invisible until someone loads the site.

## Follow-up actions
- [ ] Add an uptime check on the apex domain to CI so a recurrence is caught
      by us, not by a prospective student. (Free: scheduled GitHub Action.)
- [ ] Move deployment to the Git integration so production is reproducible from
      `main` rather than from a local CLI push.
- [ ] Add `robots.txt` and `sitemap.xml` — both currently 404 even when the
      site is up.

## Rollback
Not applicable: no change was deployed. Content was never at risk; only
domain routing was affected.
