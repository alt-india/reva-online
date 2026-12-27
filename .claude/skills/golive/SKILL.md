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
```bash
for d in onlinereva.in www.onlinereva.in onlinereva.com revaonline.in \
         revaonlinemba.in revaonlinemba.com; do
  printf "%-24s " "$d"
  curl -sS -L -m 20 -o /dev/null -w "HTTP %{http_code} -> %{url_effective}\n" "https://$d"
done
curl -sS https://onlinereva.in/robots.txt          # must say Allow: /
curl -sS https://onlinereva.in/ | grep -c holding  # must be 0
curl -sS -o /dev/null -w "%{http_code}\n" https://onlinereva.in/mba.html   # 200
```
Expect: apex 200, every other host 301 to it, no holding page anywhere.

Deployment takes a moment to propagate. Poll rather than concluding from one
request — a single stale response is not evidence of failure.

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
