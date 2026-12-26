# Cost Control Policy

**The incremental budget is ₹0.** This is a hard constraint from the CEO, not a
preference to be optimised against. It applies to every agent and every session.

## What may be used
| Resource | Basis |
|---|---|
| Claude subscription usage | Already paid |
| Codex via ChatGPT account | Already paid — subscription quota, **not** an API key |
| GitHub free tier | Public repo: Actions minutes are unmetered |
| Vercel Hobby | Free tier, already provisioned |
| Free open-source packages | MIT/Apache/BSD, no paid tier required |
| Local execution | Preferred over cloud allowances where equivalent |
| Free public documentation | Primary sources |

## What is prohibited without explicit CEO authorisation
Paid API usage of any kind. Additional Claude usage or overage. GitHub or Vercel
plan upgrades. SaaS subscriptions. Trials that convert automatically to paid.
Domain purchases. Paid fonts or stock photography. Paid analytics. Paid SEO or
AEO tooling. Paid browser-testing services. Billing-enabled infrastructure.
Any service with a recurring charge.

## The rule when a capability costs money
Do not perform the operation. Record the blocker, state what a free alternative
would and would not give us, and continue with independent work. Never spend
first and report afterwards.

## Known cost-adjacent facts for this project
- **Codex is on a subscription quota, not metered billing.** Login used the
  ChatGPT account flow, not `--with-api-key`. An API key would bill per token.
- **GitHub Actions minutes are unmetered on public repositories.** This repo is
  public, so CI is genuinely free. If it is ever made private, the free minute
  allowance becomes finite and the workflows must be re-examined.
- **Five domains are already registered** to the Vercel team by a third-party
  registrar. Renewals are an existing commitment, not new spend — but nobody
  here may purchase or renew one.
- **Vercel Hobby is non-commercial.** If REVA Online is a commercial operation,
  this plan's terms are implicated. Cloudflare Pages and GitHub Pages are free
  and permit commercial use. This is a CEO decision, recorded as a risk.

## Efficiency discipline
Cost is not only money. Quota is finite and shared.

- Default to a maximum of **three concurrent workers**.
- Activate only agents a task actually needs. Never fan out the organisation.
- Use `haiku` for bounded work, `sonnet` for most work, `opus` only where a
  wrong judgement is expensive.
- Push volume work to Codex, whose quota is a separate pool.
- CI must use path filters, concurrency cancellation, short timeouts and brief
  artifact retention. Do not let a trivial push trigger the full suite.
- Never trigger duplicate Vercel deployments.
- **Never create busywork to keep agents active.** Regenerating an audit or
  rewriting documentation to appear productive is waste, and it is prohibited.

## Never sacrifice correctness to save usage
Spending quota to verify something properly is correct. Guessing to save quota
is not. If verification is genuinely unaffordable, say the thing is unverified
rather than asserting it.
