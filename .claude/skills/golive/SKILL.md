---
name: golive
description: Make REVA Online publicly visible after university approval, and verify it. Also used in reverse to take the site back down. Use when the CEO says the site is approved and should go live.
---

# /golive — publish the approved site

One instruction, nothing lost. The site content is always built and deployed;
only its public visibility is switched.

## How the switch works
`build.py` carries `APPROVED_FOR_PUBLIC`. While it is `False`:
- `robots.txt` disallows everything
- `vercel.json` routes **every** path to `holding.html`, so no page is reachable
  even by direct URL. `routes` is used rather than `rewrites` because routes are
  evaluated before the filesystem — a rewrite would be bypassed by the very
  static files it is meant to mask.
- `/api/` is excluded, so the lead function needs no reconfiguring on restore

The real pages are still built and deployed throughout. **Nothing is deleted and
nothing needs rebuilding.** The domains stay attached to the project and DNS is
never touched, so there is no propagation delay either way.

## To go live
```bash
cd ~/Projects/reva-online
git checkout main && git pull
sed -i '' 's/^APPROVED_FOR_PUBLIC = False/APPROVED_FOR_PUBLIC = True/' build.py
python3 build.py        # must print: state: PUBLIC
git add -A && git commit -m "Approved for public release"
git push origin main
```

## Then verify — do not skip this

Deployment takes a moment to propagate. **Poll rather than concluding from one
request** — a single stale response is not evidence of failure.

### Reachability
```bash
for d in onlinereva.in www.onlinereva.in onlinereva.com revaonline.in \
         revaonlinemba.in revaonlinemba.com; do
  printf "%-24s " "$d"
  curl -sS -L -m 20 -o /dev/null -w "HTTP %{http_code} -> %{url_effective}\n" "https://$d"
done
```
Expect the apex to return 200 and every other host to 301 to it.

### Nothing left in holding state
```bash
for p in / /index.html /mba.html /mca.html /bba.html /bca.html; do
  printf "%-14s " "$p"
  curl -sS -L -m 20 "https://onlinereva.in$p" | grep -q "not yet available" \
    && echo "STILL HOLDING - go-live incomplete" || echo "live"
done
```

### SEO and AEO — nothing may regress
The site was deliberately deindexed while unapproved, so going live has to
restore every discoverability signal. Check all of them:

```bash
# 1. robots.txt must allow and must advertise the sitemap
curl -sS https://onlinereva.in/robots.txt

# 2. sitemap must be reachable, valid, and list all five canonical URLs
curl -sS https://onlinereva.in/sitemap.xml | grep -c '<loc>'     # expect 5
curl -sS https://onlinereva.in/sitemap.xml | python3 -c \
  "import sys,xml.etree.ElementTree as E; E.parse(sys.stdin.buffer); print('sitemap parses')"

# 3. canonical on every page, pointing at the apex
for p in "" mba.html mca.html bba.html bca.html; do
  printf "%-10s " "/$p"
  curl -sS "https://onlinereva.in/$p" | grep -o '<link rel="canonical"[^>]*>' | head -1
done

# 4. structured data present and valid on every page
for p in "" mba.html mca.html bba.html bca.html; do
  printf "%-10s " "/$p"
  curl -sS "https://onlinereva.in/$p" | python3 -c "
import sys,re,json
m=re.search(r'<script type=\"application/ld\+json\">(.*?)</script>', sys.stdin.read(), re.S)
print(json.loads(m.group(1))['@type'] if m else 'MISSING')"
done

# 5. vercel.json must be ABSENT, matching the pre-takedown state
ls vercel.json 2>/dev/null && echo "WARNING: vercel.json present - may alter URL handling"
```

**Why item 5 matters.** There was no `vercel.json` before the takedown. Emitting
one on go-live with `cleanUrls` or `trailingSlash` settings would change URL
canonicalisation against what search engines have already crawled, which is
exactly the kind of silent regression that costs rankings. `build.py` therefore
deletes the file entirely when approved rather than writing a "sensible"
default. Do not add one back without understanding this.

### Expect a re-crawl delay
While unapproved, `robots.txt` served `Disallow: /` and the holding page carried
`noindex`. Search engines that crawled during that window will have dropped the
pages. Going live restores the signals but **does not instantly restore
indexation** — re-crawling takes days to weeks. This is recoverable and
expected; it is not a bug, and nobody should be told rankings were lost. If
Search Console access exists, request indexing for the five URLs to speed it up.

## To take it back down
Same thing in reverse — set `APPROVED_FOR_PUBLIC = False`, rebuild, push, then
confirm every path serves the holding page:
```bash
curl -sS https://onlinereva.in/mba.html | grep -c "not yet available"   # 1
```

## Do not do these
- **Never run `vercel domains remove`.** It removes the domain's ownership from
  the Vercel team, not just its project assignment. Vercel deliberately blocks
  agents from approving it. Taking the site down does not require it.
- Do not detach domains or change DNS. The switch is the whole mechanism.
- Do not flip the switch without the CEO saying the university has approved.

## Check before going live
Open issues tagged `priority:P1` should be resolved or consciously accepted
first — `gh issue list --label "priority:P1" --state open`. Going live with a
known Level A accessibility failure in front of a university is a choice, not an
accident; make it deliberately.
