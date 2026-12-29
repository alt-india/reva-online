# Architecture overview

Derived from the code at `c2e2d75`, 2026-12-27. The reasons are in the
[decision records](../decisions/README.md).

```
build.py + home.html + electives.py + site_pages.py
        |  python3 build.py, run by hand and committed
        v
index mba mca bba bca about admissions contact 404 .html   holding.html   robots.txt   sitemap.xml   vercel.json (held only)
        |  merge to main
        v
Vercel: static files + one function
        |
student's browser --POST /api/lead--> api/lead.js --POST--> Google Apps Script (not in this repository)
```

## Parts
| Part | What it is |
|---|---|
| `build.py` | Programme facts (`PROGRAMMES`), shared fragments, page templates, launch switch, launch files |
| `home.html`, `electives.py` | Homepage body; MBA specialization content |
| `site_pages.py` | Words of the About Us, Admissions and Contact pages |
| Generated files | Committed next to their source. Never edited by hand |
| `style.css`, `main.js` | One stylesheet and one script, edited by hand |
| `api/lead.js` | The only server code |
| `tools/`, `docs/`, `.claude/` | Checks, documents and agent files. `.vercelignore` keeps them out of deployments |

Vercel builds nothing. Plus Jakarta Sans is self-hosted in two WOFF2 files, so pages load nothing from other hosts.

## Two states, two branches
| | `main` | `review` |
|---|---|---|
| `APPROVED_FOR_PUBLIC` | `False` | `True` |
| Deployed to | `onlinereva.in` now, [`revaonline.in`](../../.claude/skills/golive/SKILL.md#the-domain) at go-live | Preview, behind Vercel login |
| Visitors see | Holding page on every path except `/robots.txt` | The full site |

`main` is merged into `review` to refresh the preview, never the other way round. Going live
changes the switch on `main`: see [`/golive`](../../.claude/skills/golive/SKILL.md).

## An enquiry, once public
1. `main.js` checks consent and posts JSON to `/api/lead`. It retries once after an
   outage and shows a failure message if both attempts fail.
2. `api/lead.js` accepts POST only. It absorbs honeypot hits, checks name and phone,
   and allows five enquiries per IP in ten minutes. The count is held in each running
   instance, so it is a brake and not a guarantee.
3. It forwards the enquiry to the address in the `LEAD_ENDPOINT` environment variable, with
   a ten-second limit. Logs hold method, status and reason, never personal data.

**Limits**
- A reply that reads as a failure, in JSON or plain text, is reported to the visitor as a
  failure. Any other accepted reply counts as success, which does not prove a row was saved.
- Real delivery through this path has never been tested, because that would create a real enquiry.
- An enquiry without consent is refused by the function as well as by the form.

## Checks
CI runs on every pull request and on pushes to `main` and `review`: rebuild and compare
all ten outputs, build both launch states, smoke tests, offline API tests, eligibility,
structured data, secret scan. A six-hourly job checks that production serves the page it should.
A browser job checks sideways scrolling, accessibility and the enquiry form. Lighthouse
(`tools/lighthouse_check.js`) is run by hand.

GitHub does not enforce any of this, because `main` has no branch protection.
