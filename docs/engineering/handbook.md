# Engineering handbook

REVA Online serves static HTML, CSS and JavaScript. Start with the decision a
working professional needs to make on a phone. A change should make that decision
easier without hiding qualifications, adding urgency or slowing the first view.

## Find the source

Python 3 runs `build.py`, which writes `index.html`, `mba.html`, `mca.html`,
`bba.html`, `bca.html`, `about.html`, `admissions.html`, `contact.html`, `404.html`, `holding.html`, `robots.txt`, `sitemap.xml`
and, while the site is held, `vercel.json`. All of these are build output. Never
edit them by hand. The next build will overwrite the change.

| Change | Edit here |
| --- | --- |
| Home body | Root-level `home.html` |
| Home metadata, FAQs and assembly | `home_page()` and `home_faqs()` in `build.py` |
| Programme details | Relevant `PROGRAMMES` entry in `build.py` |
| Shared programme layout and semester tables | `programme_page()` and `sem_html()` |
| Specializations | `electives.py` |
| About Us, Admissions and Contact words | `site_pages.py` |
| Header and menus | `chrome_top()`, `programmes_panel()` and `MENU` in `build.py` |
| Closing call to action | `cta_block()` in `build.py` |
| Footer, mobile action bar, enquiry form | `footer()` in `build.py` |
| Enquiry API | `api/lead.js`, the only server code |
| Presentation and interactions | `style.css` and `main.js` respectively |
| Images and other static assets | Repository root, with matching source references |

The home assembly replaces this marker in `home.html`, then adds the shared call
to action and footer. Keep the marker exactly as it is:
`<!-- generated FAQs: home_faqs() in build.py -->`. The build also stops if semester credits do not add up, or if an
image has no entry in `IMG_SIZES`.

After template or content changes, run `python3 build.py` from the repository
root. Inspect the generated differences and commit source and changed output
together. A shared edit can affect every page. If build integrity fails, trace
the difference back to its source and regenerate. CSS and JS are served directly.

## Follow the existing conventions

The single stylesheet defines custom properties in `:root`. Reuse colours such
as `--ink` and `--cream`, the radius scale and `--ease`. Start with the shared
`.container` and existing grid or flex rules. Check later component overrides
before adding specificity. Several sections have their own media queries.

Layouts change at 1100, 900 and 560px, in CSS only. The header changes at 1024px,
in `style.css` and in `wideMenu` in `main.js`; change both together. Check 1023
and 1024px when touching the header, 900 and 901px for layout. See the
[design system](../design/design-system.md). Preserve reduced-motion handling for reveals
and animated elements. Check for clipped content even if horizontal overflow
is hidden on the body.

In `main.js`, `$` selects one element and `$$` returns an array, optionally
scoped to a parent. State lives in classes such as `menu-open`, `show`, `on` and
`invalid`, and in `hidden` and ARIA attributes. `aria-controls` pairs menu buttons
and tabs with their panels. Keep those values in sync with the template, guard
page-specific elements and check that closing an overlay restores scrolling. An IntersectionObserver adds `in` to reveal items.

The form posts with `fetch` to `/api/lead` on the same domain. `api/lead.js`
validates the enquiry and forwards it to the address in the `LEAD_ENDPOINT`
environment variable on Vercel. Never put that address in the repository. If the
consent wording changes, update `CONSENT_VERSION` in `build.py` and add the new
version to `CONSENT_VERSIONS` in `api/lead.js`, or every enquiry is refused.

Mock `/api/lead` before testing. Never send an enquiry or trigger WhatsApp, email,
SMS or payment. Keep credentials out of logs and leave `.env*` and `.vercel`
ignored.

## Dependencies and budgets

The site has no framework, bundler or dependencies. Keep it that way.
`tools/package.json` holds browser test tools for development only; they are not
deployed. Any proposed tooling must be free and open source with ₹0
incremental spend. A framework proposal requires an ADR in `docs/decisions/`
and Head of Engineering and CEO approval before implementation.

Target WCAG 2.2 AA, LCP ≤ 2.5s, INP ≤ 200ms and CLS ≤ 0.1. Aim for Lighthouse
mobile performance ≥ 90 and accessibility, best practices and SEO ≥ 95 each.
Measure with `tools/lighthouse_check.js`. Record comparable before and after runs,
label lab and emulated observations, and explain any regression.

## Review and release

Link the GitHub issue, describe the student impact and identify affected pages.
Trace every admissions claim to a verified entry in
`docs/admissions/claims-register.md`. Keep UNVERIFIED claims out of public copy.
Include evidence from the [testing strategy](../testing/strategy.md), outstanding
risks and untested cases. The implementer cannot review or release their own
change. After independent review and QA, the releaser verifies production
before closing the issue. A merge alone does not establish what students see.
