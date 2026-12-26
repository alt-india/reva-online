# Testing strategy

There is no installed test framework, linter or type checker, and no baseline
for performance, visual comparisons or test coverage. Start with manual checks
on the generated site. Record the revision, page, browser, device, viewport,
steps, expected result and observation. Distinguish emulation from real hardware.

## Keep enquiries local

**Never submit to the live Google Apps Script endpoint in main.js line 3.**
Use synthetic data only. Never copy the address into a test or fixture.
Do not submit on production, even with a fictitious student.

Serve a local copy in a browser isolated from external traffic. Before loading
the page, stub `navigator.sendBeacon` and `fetch` in memory and block all
non-local requests. Stub analytics and prevent external navigation, including
WhatsApp, email, SMS and payment links. Verify isolation with a harmless dummy
destination. If isolation or either mock is missing, skip submission and record
the gap. An offline browser alone may queue a beacon for later delivery.

## What CI checks today

| Workflow in `.github/workflows/` | Evidence it provides |
| --- | --- |
| `build-integrity.yml` | Hashes the five committed pages, regenerates them and fails on differences |
| `quality-gates.yml` | Checks HTML structure, image alt attributes, internal links and assets, scans for secrets and checks test artefacts for the live endpoint |
| `uptime.yml` | Checks production apex and www responses every six hours |

These checks cannot establish whether alt text is useful, a menu works or
a student understands the offer. CI does not exercise the following journeys,
measure browser performance or compare screenshots.

## Viewports and journeys

Use CSS pixel widths on the homepage and all four programme pages. At each
width check reading order, scrolling, navigation and access to the enquiry
form. Give each group additional attention as follows.

| Widths in px | Particular risks |
| --- | --- |
| 320, 360, 390, 430 | Wrapped headings, clipped fields, sticky controls and keyboard obstruction |
| 768, 1024 | Menu mode changes, panel height and table scrolling |
| 1280, 1440, 1920 | Line length, image scaling and alignment across columns |

On a first visit, ask a reader to identify the provider, mode of study and
next step without prompting. Record confusion separately from rendering defects.
Follow both programme levels to MBA, MCA, BBA and BCA. Match each destination
heading and enquiry selection to the chosen degree. Check direct entry and Back.

Open and dismiss the side tabs, mega menu and enquiry modal with touch and
keyboard. Try Escape, the close control and the backdrop. Check focus return,
scroll restoration and behaviour after resizing across 900px.

In the isolated copy, try missing consent and check that no transport runs.
A filled `company` honeypot should show confirmation without sending anything.
Check phone feedback separately because the submit handler does not reject
every invalid number. Inspect the mock payload for phone digits, country code,
programme, page and synthetic campaign parameters.

Return true from the beacon stub and expect no fetch. Return false or throw
and expect one fallback POST to the mock. Reject that POST too. The current
handler can still show confirmation, so record the misleading state as a risk.
A confirmation screen cannot prove delivery. Inspect the WhatsApp link locally
without following it.

## Accessibility, performance and visual review

Assess WCAG 2.2 AA with keyboard and screen reader passes. Check landmarks,
heading order, accessible names, announced errors, modal focus containment,
visible unobscured focus, target size and contrast. Check 200% text resizing,
reflow at 320 CSS px and reduced motion. Record the affected criterion and
reproduction steps for each barrier.

For comparable lab runs fix the browser version, mobile profile, throttling
and cache state. Repeat runs and retain individual results and the median.
Inspect the largest visible element and shifts during load. Exercise menus
and form controls for interaction delays. Keep field INP separate from lab
diagnostics. Targets are LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1 and Lighthouse
mobile performance ≥ 90, with ≥ 95 for accessibility, best practices and SEO.

Capture before and after views at matching widths, zoom and scroll positions
once fonts and images settle. Include open menus, form errors and long tables.
Review differences with a second person before accepting reference images.

Free, open-source Playwright, axe-core and Lighthouse are not installed here.
Playwright would add repeatable journeys, network isolation and screenshot
comparisons. axe-core would flag machine-detectable accessibility issues.
Lighthouse would add lab audits. Keep any future harness separate from the
static site at ₹0 incremental cost. Report skipped checks explicitly.
