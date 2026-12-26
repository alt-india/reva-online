---
name: audit
description: Run a structured multidisciplinary audit of the REVA Online website across brand, UX, content, accessibility, performance, AEO and student trust. Use for a full-site review or to re-audit a specific area.
---

# /audit — Multidisciplinary website audit

## Scope
Argument names the scope (e.g. `/audit homepage`, `/audit mba`). With no argument,
audit the homepage first — it carries the most traffic and the most claims.

## Activate only what the scope needs — maximum three concurrent
| Dimension | Agent |
|---|---|
| Brand and differentiation | `brutal-brand-manager` |
| Student trust and factual accuracy | `academic-counsellor` |
| Journey, IA, accessibility | `ux-designer` |
| Visual system and consistency | `design-director` |
| Copy clarity and claims | `copywriter` |
| Discoverability | `aeo-expert` |
| Functional and performance | `qa-engineer` |

## Method
1. Read the actual pages. The five programme pages are **generated** — read them
   for rendered content, but trace every defect back to `build.py` or `home.html`.
2. Fetch production too; local and live can differ.
3. Every finding needs: precise location (`file:line` or URL), evidence,
   severity, student impact, and a practical recommendation.
4. Cross-check every factual claim against `docs/admissions/claims-register.md`.

## Output
Write to `docs/<dimension>/audits/<date>-<scope>.md`, then file issues for
anything actionable using the matching template. Do not file an issue per
cosmetic nit — group them.

## Rules
- Never submit to the live lead endpoint.
- Never invent a competitor fact, metric or benchmark.
- Label lab results as lab, emulation as emulation.
- **Do not regenerate an existing audit without new information.** Re-auditing
  to appear productive is prohibited waste.
