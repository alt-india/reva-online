# Testing strategy

Automated checks cover the build, facts, enquiry form, layout and machine-detectable accessibility. People still need to check real phones, screen readers and whether the page makes sense.

## Keep enquiries local

**Never submit a real enquiry, on production or from a local copy.** Use synthetic data only.

The page posts to `/api/lead` on its own domain. The real destination is a Vercel environment variable and must never appear in code, tests or fixtures; CI fails if it does.

- For form tests use `tools/enquiry_check.js`. It answers `/api/lead` itself and blocks every other host.
- For a manual or new browser test, intercept `/api/lead` before the page loads and block other hosts, including WhatsApp. If you cannot, do not submit.
- `dryRun: true` makes the API validate an enquiry without forwarding it.

## Tools

| Tool | What it checks | Needs a server | In CI |
|---|---|---|---|
| `smoke_test.py` | Rebuilds in a temporary folder and compares all generated files, held and public. Page structure, links, fragments, consent not pre-ticked | No | Yes |
| `check_seo.py` | Metadata, structured data, FAQs and cards against `PROGRAMMES` | No | Yes |
| `check_eligibility.py` | Eligibility on homepage cards against `PROGRAMMES` | No | Yes |
| `check_agent_notices.py` | Every agent carries the site-status notice | No | Yes |
| `test_lead_api.mjs` | `api/lead.js`, offline, with the upstream mocked | No | Yes |
| `visual_check.js` | No sideways scrolling: nine pages at 16 widths, 320 to 1920. Every banner fills the window at the same height, with Apply Now on the first screen: eight pages at 13 window sizes | Yes | Yes |
| `a11y_check.js` | axe WCAG 2.2 AA rules: nine pages at 390 and 1280, with menus, tabs and form states open | Yes | Yes |
| `enquiry_check.js` | The enquiry form at 320, 390 and 1280: every button that opens it, validation, focus, sending, success, failure and retry | No, starts its own | Yes |
| `lighthouse_check.js` | Lighthouse mobile scores, median of three runs | No, starts its own | **No.** Run by hand |

The six pages are the homepage, four programme pages and 404.

```sh
python3 build.py
python3 tools/smoke_test.py
python3 tools/check_seo.py
node --test tools/test_lead_api.mjs

npm ci --prefix tools --ignore-scripts    # once, for the browser tools
python3 -m http.server 8899 &             # visual and a11y checks use this port
node tools/visual_check.js
node tools/a11y_check.js
node tools/enquiry_check.js
node tools/lighthouse_check.js
```

Set `BASE` to use another address. The browser tools need Chrome.

## What CI runs

| Workflow | When | What |
|---|---|---|
| `build-integrity.yml` | Pull requests; pushes to `main` and `review` | `smoke_test.py` |
| `quality-gates.yml`, `static-checks` | Same | The other Python and API checks and the smoke test, plus a secret scan, HTML structure, JSON-LD, image alt attributes, and no real lead address in test files |
| `quality-gates.yml`, `browser-checks` | Same | Installs the tools, serves the site, then runs the visual, accessibility and enquiry checks |
| `uptime.yml` | Every six hours | The live domains against the page `main` should be showing |

Proof that gates fail when they should is in [`gate-verification.md`](gate-verification.md). It does not cover `browser-checks` yet.

## What the form must do

- Send nothing without a name, a valid mobile number and consent.
- Send once, however many times the button is pressed.
- Show success only when the API returns 200 with `ok: true`. Anything else shows the failure panel with the details kept.
- Retry once by itself after a server error, network error or timeout. Each attempt waits up to 12 seconds.
- A filled honeypot field (`hp_ref`) gets a 204 from the API and is never forwarded. The page shows the failure panel, not a thank-you.

A success panel proves the API accepted the enquiry. It does not prove that a counsellor received it.

## What to check by hand

Check the homepage and all four programme pages. Record the revision, page, browser, device, width, steps, expected result and what happened. Say whether it was a real device or an emulated one.

| Widths in px | Look for |
|---|---|
| 320, 360, 390, 430 | Wrapped headings, clipped fields, action bar and keyboard covering content |
| 768, 900, 901 | Two-column blocks and table scrolling |
| 1023, 1024 | The header changing between accordion and full bar |
| 1280, 1440, 1920 | Line length, image scaling, column alignment |

- **Understanding.** Ask someone new to name the university, how study works and the next step.
- **Menus and form.** Use touch and keyboard. Try Escape, the close button and pressing outside. Check that focus returns and scrolling is restored.
- **Tabs.** Arrow keys, Home and End. On MBA, check Back and a direct link to a specialization.
- **Accessibility.** A screen reader pass, 200% text, reduced motion, and whether alt text is useful.
- **Appearance.** Before and after screenshots at the same widths. `SHOOT=1` with `visual_check.js` takes them; nothing compares them automatically.

## Performance targets

LCP 2.5s or less, INP 200ms or less, CLS 0.1 or less. Lighthouse mobile: performance 90 or more; accessibility, best practices and SEO 95 or more.

`lighthouse_check.js` tests these in the lab except INP, which needs real visitors. It reports blocking time instead. Lab scores vary, so compare medians from the same machine and record both.

## Not covered by any tool

Real devices, screen readers, 200% text, INP from real visitors, image comparison, and delivery of a real enquiry. Report skipped checks as skipped.
