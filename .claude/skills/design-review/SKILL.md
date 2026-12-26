---
name: design-review
description: Inspect a page for UI quality, visual consistency, design-system adherence and accessibility. Use before shipping any visual change, or to review an existing page.
---

# /design-review

Agents: `design-director` (verdict), `ui-designer` (specification detail),
`ux-designer` (accessibility). Inspect the **actual rendering**, never a description.

## Checklist
- [ ] Visual hierarchy intentional; primary action unmistakable
- [ ] Whitespace deliberate, not residual
- [ ] Tokens used — no one-off colours, sizes or spacings
- [ ] Typography follows the scale; no ad-hoc sizes
- [ ] Every decorative element earns its place, or is removed
- [ ] No accidental misalignment — check optically, not only numerically
- [ ] Component states consistent with their counterparts elsewhere
- [ ] Mobile is designed, not merely reflowed
- [ ] No horizontal overflow at 320, 360, 390, 430, 768, 1024, 1280, 1440, 1920
- [ ] Contrast meets WCAG 2.2 AA — state the computed ratio
- [ ] Focus visible and not colour-only; touch targets ≥ 44×44px
- [ ] Motion respects `prefers-reduced-motion`
- [ ] **Logo-swap test:** could a competitor use this page unchanged?

## Output
Findings with severity (BLOCKER/MAJOR/MINOR), specific element, evidence and a
practical fix. A verdict, not a list of preferences. Record in
`docs/design/reviews/`. Do not generate taste-driven revision rounds.

Claude Design is **not available** in this environment. `docs/design/` is the
authoritative design reference. Never claim a design was saved or synced to it.
