# 0002: No framework

**Status:** accepted · **Recorded:** 2026-12-26 (`77ce675`, `CLAUDE.md`)

## Context
The site is a homepage, four programme pages, a 404 page and a holding page. The content is
static and the only interaction is menus, tabs and one form. It was built without a framework,
and most visitors are expected on phones.

## Decision
Plain HTML, CSS and JavaScript. No React, Next.js, Tailwind, bundler or CSS framework.
`CLAUDE.md` gives the reason: a framework would add build surface, dependency risk and
payload with no benefit to students.

## Consequences
- The deployed site has no package dependencies to update.
- Interaction code is written by hand, so we own its failures. On 2026-12-27 one wrong
  selector stopped all of `main.js`, including the form (`d71dc5e`).
- Development tools may use packages. `tools/package.json` holds Puppeteer for browser
  checks and is not deployed.

## To change this
Write a new record, and get Head of Engineering and CEO agreement first.
