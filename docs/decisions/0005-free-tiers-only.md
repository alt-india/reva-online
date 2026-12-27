# 0005: Free tiers only

**Status:** accepted · **Set by the CEO, recorded:** 2026-12-26 (`77ce675`,
[cost policy](../company/cost-control-policy.md))

## Decision
No new spending without the CEO's explicit approval: no paid plans, services, fonts,
images, domains or trials that become paid. Existing subscriptions may be used.

## Consequences
| Choice | Cost of the choice |
|---|---|
| Vercel Hobby | Instant Rollback reaches only the previous deployment. The plan is for non-commercial use, see below |
| Public GitHub repository | Free CI, but everything committed is public |
| Rate limit kept in memory | Best effort only |
| Emulated browsers | No testing on real devices through a paid service |
| GA4 for analytics | Free, but needs the CEO's Google account |

## Open: Vercel Hobby
Hobby is for non-commercial use. A site that collects enquiries for paid degrees may not
qualify. This is with the CEO and should be settled **before going live**. Cloudflare Pages
and GitHub Pages were noted as free options. Neither would run `api/lead.js` and the
`vercel.json` routes unchanged.
