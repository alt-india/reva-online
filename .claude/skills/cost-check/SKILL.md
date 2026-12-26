---
name: cost-check
description: Review usage constraints, unnecessary consumption and cost risk against the zero-spend policy. Use before any consumption-heavy operation, or when checking whether something is affordable.
---

# /cost-check — Zero-spend audit

The incremental budget is **₹0**. This verifies we are still inside it.

## Read the policy
```bash
cat docs/company/cost-control-policy.md
```

## Verify current posture
```bash
export PATH="/Users/aanchal/.local/node/bin:$PATH"
gh api repos/alt-india/reva-online --jq '"private=\(.private)"'   # public = free Actions minutes
vercel teams ls                                                   # confirm plan is still hobby
gh run list --limit 20 --json name,conclusion | head              # CI burn
codex login status                                                # subscription, not API key
```

## Check for waste, not only for charges
- Are workflows using path filters and concurrency cancellation?
- Are duplicate Vercel deployments being triggered?
- Are more than three agents running concurrently?
- Is any audit or document being regenerated without new information?
- Is `opus` being used where `sonnet` or `haiku` would do?
- Is work that Codex could take being done in Claude, burning the scarcer quota?

## Standing cost risks to re-state
- **Vercel Hobby is non-commercial.** If REVA Online is commercial, this is a
  terms risk, not a billing risk. Free commercial-permitted alternatives:
  Cloudflare Pages, GitHub Pages. CEO decision.
- Five domains are already registered — renewals are an existing commitment.
  Nobody here may purchase or renew one.

## Report
State plainly whether anything has cost money (expected answer: nothing), what
is at risk of costing money, and what is being wasted. Never spend to resolve a
limit — record the blocker and continue elsewhere.
