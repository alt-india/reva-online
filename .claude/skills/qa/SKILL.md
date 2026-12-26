---
name: qa
description: Run the independent QA process — functional, responsive, accessibility, performance and regression verification against acceptance criteria. Use before any release.
---

# /qa — Independent verification

Agent: `qa-engineer`. **If you did not run it, you did not verify it.**
Never approve on the developer's assurance.

## Verify
```bash
cd ~/Projects/reva-online
python3 build.py && git diff --stat    # must be empty — generated output current
gh pr checks <n>
```

## Checklist
- [ ] Each acceptance criterion verified **individually**, with evidence
- [ ] Viewports 320, 360, 390, 430, 768, 1024, 1280, 1440, 1920 — no overflow
- [ ] Chromium, Firefox, WebKit where tooling allows
- [ ] Keyboard-only operation of every interactive element
- [ ] Focus visible, order logical, no traps
- [ ] axe-core violations triaged, not merely counted
- [ ] Form tested with valid, invalid, empty and boundary input — **mocked**
- [ ] Error states reachable and recoverable
- [ ] Internal links resolve; no new 404s
- [ ] No new console errors
- [ ] Performance measured against baseline

## Absolute rules
- **Never submit to the live lead endpoint** (`main.js:3`). It is a production
  Google Apps Script receiving real student enquiries. Mock it, always.
- No real email, WhatsApp, SMS or payment in any test.
- **Never report a test as passed that you did not execute.**
- **Never present browser emulation as real-device testing.**
- Label lab results as lab.

## Output
A record per criterion with evidence, at a named commit SHA. Defects as GitHub
Issues with reproduction steps. An explicit **"what I did not test"** section —
an empty one is itself a claim. Record in `docs/releases/qa/<sha>.md`.

## Tooling reality
Playwright, axe-core and Lighthouse are **not installed**. CI currently covers
HTML structure, image alt text, internal links, secret scanning and build
integrity. Anything beyond that is manual until the tooling is added. See
`docs/testing/strategy.md` and `docs/testing/gate-verification.md`.
