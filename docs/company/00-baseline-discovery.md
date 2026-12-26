# Baseline Discovery — REVA Online
**Date:** 2026-12-26 · **Author:** chief-of-staff (bootstrap) · **Status:** verified

Recorded BEFORE any modification, per Phase 0. Every line below was verified by
command output in the bootstrap session; nothing here is inferred.

## Repository
| Item | Value |
|---|---|
| Repo | `alt-india/reva-online` (public) |
| Default branch | `main` |
| Size | 3,445 KB (7.8 MB working tree) |
| Commits | 4, all titled "Add files via upload" |
| Uncommitted work at clone time | **none** — working tree clean |
| Local clone | `~/Projects/reva-online` |
| Pre-existing `CLAUDE.md` / `AGENTS.md` / `.claude/` / `.github/` | **none** — nothing to preserve or extend |

No established instructions existed, so nothing was overwritten. The commit
history shows files were uploaded through the GitHub web UI rather than
committed from a clone; there is no prior branching or review practice to
preserve.

## Technical stack
| Item | Value |
|---|---|
| Stack | Static HTML/CSS/JS — **no framework** |
| Package manager | **none** — no `package.json`, no lockfile, no `node_modules` |
| Build system | `build.py` (Python 3, 562 lines) generates the `.html` pages |
| Pages | `index.html`, `home.html`, `mba.html`, `mca.html`, `bba.html`, `bca.html` |
| Styles | `style.css` (661 lines, single file) |
| Scripts | `main.js` (285 lines) |
| Assets | 57 SVG, 51 WebP, 6 PNG — all flat at repository root |
| Tests | **none** |
| Linting / type checking | **none** |
| CI | **none** |

Architecture is a Python template-expansion build: shared fragments (side tabs,
programmes mega menu, footer, enquiry form) and all programme content live in
`build.py`; `home.html` is the home body. Running `python3 build.py`
regenerates the page files, which are then committed. Generated output is
committed alongside its source, so the two can drift.

## Hosting
| Item | Value |
|---|---|
| Vercel project | `reva-online` (`prj_zDoYMPkX3ZPfzNURtdAQ5OipkKrI`) |
| Team / plan | Alt India / **Hobby (free)** |
| Framework preset | Other · Root `.` · Output `public` if it exists, else `.` |
| Production branch | `main` |
| Node version | 26.x (irrelevant — nothing is built on Vercel) |
| Working deployment | `https://reva-online-eight.vercel.app` → **HTTP 200** |
| Domains owned in team | `onlinereva.in`, `onlinereva.com`, `revaonline.in`, `revaonlinemba.in`, `revaonlinemba.com` (all added 23d ago, third-party registrar) |

## GitHub capabilities
| Item | Value |
|---|---|
| Issues | enabled |
| Projects | enabled |
| Actions | enabled, all actions allowed |
| Branch protection on `main` | **not configured** |
| Account plan | free |

## Integrations found
- **Lead capture:** `main.js` POSTs enquiries to a Google Apps Script `/exec`
  endpoint via `sendBeacon`/`fetch`. Payload: `name, phone, email, programme,
  city, source, page, ts` plus `utm_*`, `fbclid`, `gclid`.
- **Analytics:** none found. No GA4, GTM, Plausible or equivalent.
- **Fonts:** Google Fonts (`fonts.googleapis.com`, `fonts.gstatic.com`).
- **Social:** Facebook, Instagram, LinkedIn, YouTube, WhatsApp (`wa.me`).
- **Outbound:** `https://online.reva.edu.in/` — the official university site.

## Secret scan
A pattern scan across `*.js`, `*.html`, `*.py`, `*.css` for API keys, tokens,
bearer credentials and payment keys returned **no matches**. The lead endpoint
URL is present but is a public form target, not a credential. Its exposure is
recorded as a finding (see `docs/engineering/baseline-findings.md`), not as a
leaked secret.

## Open discrepancies found during discovery
1. `README.md` instructs editing `src/home.html`; `build.py:547` actually reads
   `ROOT / "home.html"` and no `src/` directory exists. The README is stale.
2. Production domain `www.onlinereva.in` returns 404 `DEPLOYMENT_NOT_FOUND`
   while a healthy deployment exists. Raised as a P0 incident.
