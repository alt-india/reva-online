# Engineering handbook

REVA Online serves static HTML, CSS and JavaScript. Start with the decision a
working professional needs to make on a phone. A change should make that decision
easier without hiding qualifications, adding urgency or slowing the first view.

## Find the source

Python 3 runs `build.py` to assemble five complete documents. The home template
writes `index.html`. The programme loop writes `mba.html`, `mca.html`, `bba.html`
and `bca.html`. All five are build output. Never edit them by hand. Even a small
copy correction will disappear on regeneration and leave reviewers looking at
a version that the source cannot reproduce.

| Change | Edit here |
| --- | --- |
| Home body | Root-level `home.html` |
| Home metadata and assembly | `home_page()` in `build.py` |
| Programme details | Relevant `PROGRAMMES` entry in `build.py` |
| Shared programme layout and semester tables | `programme_page()` and `sem_html()` |
| Side tabs, mega menu, enquiry form, footer | Shared fragments in `build.py` |
| Presentation and interactions | `style.css` and `main.js` respectively |
| Images and other static assets | Repository root, with matching source references |

The home assembly inserts the brand by matching the opening hero tag exactly.
It discards the body from the CTA comment onwards and appends the shared CTA
and footer. Check the assembled page for a missing brand or duplicate sections
if you change either marker.

After template or content changes, run `python3 build.py` from the repository
root. Inspect the generated differences and commit source and changed output
together. A shared edit can affect every page. If build integrity fails, trace
the difference back to its source and regenerate. CSS and JS are served directly.

## Follow the existing conventions

The single stylesheet defines custom properties in `:root`. Reuse colours such
as `--ink` and `--cream`, the radius scale and `--ease`. Start with the shared
`.container` and existing grid or flex rules. Check later component overrides
before adding specificity. Several sections have their own media queries.

Base layouts adapt through max-width rules including 1100, 900 and 560px.
Check both 900 and 901px when touching navigation. JavaScript uses the same
900px boundary via `matchMedia`. Preserve reduced-motion handling for reveals
and animated elements. Check for clipped content even if horizontal overflow
is hidden on the body.

In `main.js`, `$` selects one element and `$$` returns an array, optionally
scoped to a parent. Event listeners toggle classes such as `show`, `on` and
`closed`. Data attributes pair controls with panels. Keep those values in sync
with the template, guard page-specific elements and check that closing an
overlay restores scrolling. An IntersectionObserver adds `in` to reveal items.

Line 3 contains the live lead endpoint. Mock both beacon and fetch transports
before testing. Never send an enquiry or trigger WhatsApp, email, SMS or payment.
Keep credentials out of logs and leave `.env*` and `.vercel` ignored.

## Dependencies and budgets

There is no framework, bundler, `package.json` or `node_modules`. Keep the site
dependency-free. Any proposed tooling must be free and open source with ₹0
incremental spend. A framework proposal requires an ADR in `docs/decisions/`
and Head of Engineering and CEO approval before implementation.

Target WCAG 2.2 AA, LCP ≤ 2.5s, INP ≤ 200ms and CLS ≤ 0.1. Aim for Lighthouse
mobile performance ≥ 90 and accessibility, best practices and SEO ≥ 95 each.
There is no baseline yet. Record comparable before and after runs, label lab
and emulated observations, and explain any regression.

## Review and release

Link the GitHub issue, describe the student impact and identify affected pages.
Trace every admissions claim to a verified entry in
`docs/admissions/claims-register.md`. Keep UNVERIFIED claims out of public copy.
Include evidence from the [testing strategy](../testing/strategy.md), outstanding
risks and untested cases. The implementer cannot review or release their own
change. After independent review and QA, the releaser verifies production
before closing the issue. A merge alone does not establish what students see.
