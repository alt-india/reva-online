# Production takedown and restore

**Taken down:** 2026-12-27 13:08 UTC, on CEO instruction.
**Reason:** the university has not yet approved the site for public release.
**Status:** production domains detached. Nothing is publicly visible.

## State recorded immediately before takedown
All six hostnames were reachable:

| Host | Response before takedown |
|---|---|
| `onlinereva.in` | 200 — served the site |
| `www.onlinereva.in` | 307 → apex |
| `onlinereva.com` | 301 → apex |
| `revaonline.in` | 301 → apex |
| `revaonlinemba.in` | 301 → apex |
| `revaonlinemba.com` | 301 → apex |

Production deployment at takedown: `reva-online-nz4lu10h3-alt-india.vercel.app`.
All five domains remain **registered to the Vercel team** — only their
assignment to the `reva-online` project was removed. Nothing was deleted, and
no DNS record was altered, so nothing expires or needs repurchasing.

## What is still true after takedown
- DNS is untouched: every domain still points at Vercel (`A 216.198.79.1`,
  `www` → `cname.vercel-dns.com`). Restoring is a project reassignment, not a
  DNS change, so there is no propagation delay.
- `main` still auto-deploys to a Vercel production deployment. That deployment
  exists and is reachable only at its protected `*.vercel.app` URL. Keeping it
  live means restoring the site is one command, not a rebuild.
- Preview deployments continue normally on every branch and pull request.
- Vercel deployment protection keeps preview URLs behind authentication, so
  only the account owner and team can open them. This is the desired state for
  an unapproved site.

## Consequence to be aware of
**Lead capture is off.** The enquiry form is unreachable while the domains are
detached, so no student enquiry can arrive. That is correct for an unapproved
site, but it means any campaign or link pointing at these domains now leads
nowhere. Confirm no advertising is running against them.

The `/api/lead` function and its `LEAD_ENDPOINT` secret are untouched and will
work immediately on restore.

## To restore — both steps, in this order

### 1. Flip the launch switch
`build.py` has `APPROVED_FOR_PUBLIC = False`, which makes `robots.txt` disallow
everything. Set it to `True`, rebuild and merge:
```bash
cd ~/Projects/reva-online
# edit build.py: APPROVED_FOR_PUBLIC = True
python3 build.py
git add -A && git commit -m "Approved for public release: allow indexing"
git push origin main
```
**Re-attaching domains without this leaves the site live but deindexed.**
**Flipping this without re-attaching domains changes nothing publicly.**

### 2. Re-attach the domains
```bash
export PATH="/Users/aanchal/.local/node/bin:$PATH"
cd ~/Projects/reva-online

# primary
vercel domains add onlinereva.in reva-online

# redirects to the primary
for d in onlinereva.com revaonline.in revaonlinemba.in revaonlinemba.com; do
  vercel domains add "$d" reva-online --redirect onlinereva.in --redirect-status-code 301
done
```

### 3. Verify
```bash
for d in onlinereva.in www.onlinereva.in onlinereva.com revaonline.in \
         revaonlinemba.in revaonlinemba.com; do
  printf "%-24s " "$d"
  curl -sS -L -m 20 -o /dev/null -w "HTTP %{http_code} -> %{url_effective}\n" "https://$d"
done
curl -sS https://onlinereva.in/robots.txt     # must say Allow: /
```
Expect the apex to return 200 and every other host to 301 to it.

## Rollback of the restore
If the site must come down again, re-run the takedown:
```bash
for d in onlinereva.in onlinereva.com revaonline.in revaonlinemba.in revaonlinemba.com; do
  vercel domains rm "$d" --yes
done
```
`vercel domains rm` removes the project assignment. The domain stays in the
team account. Confirm this is what the command does before running it on a
domain you cannot afford to lose.
