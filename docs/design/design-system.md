# Design system

**Owner:** `design-director` · **Read from:** `style.css`, `main.js`, `build.py` and rendered pages at `1c8de7b`, 2026-12-27 · **Issue:** #39

This describes what the code does, including where it is inconsistent. `style.css` is the source of truth. If this page and the stylesheet disagree, fix this page.

**In progress.** Branches `ws/1-homepage`, `ws/2-programmes`, `ws/3-form` and `ws/5-a11y` are changing parts of the site. Items marked **[changing]** will be out of date once those branches merge; update them then.

## Tokens

| Token | Value | Use |
|---|---|---|
| `--red` | `#E22A27` | Primary buttons, heading emphasis, markers |
| `--red-d` | `#C81F1C` | Red hover |
| `--red-glow` | `rgba(226,42,39,.35)` | Button shadow |
| `--ink` | `#121212` | Text, dark sections |
| `--ink-2` | `#191919` | Not used anywhere |
| `--cream` | `#F8F6F5` | Page background |
| `--cream-2` | `#F1EEEC` | Image placeholders, table group rows |
| `--pink` | `#FFECEC` | Chips, table totals, icon circles |
| `--muted` | `#5F5F63` | Secondary text |
| `--muted-2` | `#595960` | Card meta only; nearly the same as `--muted` |
| `--line` / `--line-d` | `#E7E3E0` / white at 10% | Borders on light / dark |
| `--r-sm` / `--r` / `--r-lg` | 6 / 14 / 22px | Buttons and fields / small cards / large cards |
| `--ease` | `cubic-bezier(.2,.7,.2,1)` | All transitions |

### Contrast
WCAG AA needs 4.5:1 for body text and 3:1 for large text (24px, or 18.66px bold). Calculated from the hex values.

| Pair | Ratio | Rule |
|---|---|---|
| White on `--red` | 4.57 | Passes, with almost no margin. Never lighten the red |
| `--red` on white | 4.57 | Passes |
| `--red` on `--cream` | 4.24 | Large text only |
| `--red` on `--pink` | 4.02 | **Fails** in `.spec-chip` at 12px. Use `--red-d` (5.03) |
| `--red` on `--ink` | 4.10 | Large text only. For small text use `#FF6B68` (6.74) |
| `--muted` on `--cream` | 5.90 | Passes |

## Type
Plus Jakarta Sans from Google Fonts, weights 300 to 800, falling back to `system-ui`. Body line height is 1.6; headings are 1.14 with -0.025em tracking.

| Role | Size | Weight |
|---|---|---|
| Homepage h1 | `clamp(36px, 4.6vw, 60px)`; 34px at 560 and below | 700 |
| Programme h1 | `clamp(34px, 4.2vw, 54px)` | 700 |
| h2 | `clamp(28px, 3.4vw, 42px)`; 28px at 560 and below | 700 |
| Card heading | 15 to 30px, usually 17 or 19 | 700 |
| Hero lead | 17px | 300 |
| `.lead`, body | 16px | 400 |
| Card text, tables | 14px | 400 |
| Labels, captions | 13px | 500 or 600 |
| Kicker | 14px, .06em tracking, red square before it | 500 |

`<em>` inside an h2 means red on its own line, not italic. For new work, use 13, 14, 16, 19, 24 or the h1/h2 scale. Do not add sizes.

## Layout
- `.container`: up to 1240px, with 24px side margins; 18px at 900 and below.
- Section padding: 104px top and bottom; 76px at 900 and below. Programme pages move to 84px and 60px **[changing]**.
- Grid gaps: 16, 22 or 24px. Two-column text and image: 56 or 64px.
- Backgrounds alternate cream, white and ink.

### Breakpoints
| Width | What changes |
|---|---|
| 1100px | Steps go from six columns to three; footer to two |
| 900px | The main mobile switch: single column, bottom action bar. `isMobile()` in `main.js` uses the same value, so change both together |
| 560px | Smaller type, two-column steps, full-width buttons |
| 400px | Overflow fixes for narrow phones |

## Components

| Component | Class | States and rules |
|---|---|---|
| Button | `.btn` with `.btn-red`, `.btn-dark`, `.btn-line` or `.btn-line-w` | Hover darkens and lifts 1px; the arrow moves 4px. Focus is a 2px red outline, 3px away. One red button per group |
| Header | `.brand`, `.menu-toggle`, `.side-nav` | **[changing]** Today: a fixed tab and five red side tabs. They are being replaced by a normal header bar with logo, links and "Apply Now" |
| Menu overlay | `.mega` | Full screen, six panels. Closes with the button or Escape |
| Logo strip | `.marquee` | **[changing]** Today it scrolls. It is becoming a static row with alt text on each logo |
| Programme card | `.mba`, `.card` | Shows duration, credits, eligibility and "Total programme fee" |
| Facts bar | `.facts-bar` | **[changing]** Moving to full container width, labelled "Total programme fee" |
| Semester accordion | `details.sem` | First one open. Rows must add up to the stated total |
| Table | `.ctable` | Header, group row, pink total row |
| Tabs | `.el-tabs button` | `.on` is red. On mobile the row scrolls sideways. No `role="tab"` or `aria-selected` |
| FAQ | `details` | The open question turns red |
| Enquiry dialog | `.modal`, `.sheet` | Focus moves in, stays in, and returns on close. Closes with X, Escape or the backdrop |
| Field | `.field` | Red border on focus; `#C62828` border and message on error. Labels stay visible |
| Failed submit | `.failed` | Keeps what was typed; offers retry, phone and WhatsApp. Today it appears below the original Submit button, so two submit buttons show |
| Success | `.ok` | Replaces the form, with a WhatsApp link |
| Mobile action bar | `.m-bar` | At 900 and below, after 500px of scrolling. "Talk to a counsellor" and "Apply Now" **[changing]** |

**Motion.** Sections marked `.rv` fade up 24px over .8s, only if `main.js` runs and they start below the fold. `prefers-reduced-motion` turns this off and stops the logo strip.

## Inconsistencies to fix

1. About 30 hex colours in `style.css` are not tokens. The ones worth adding: `#FF6B68` and `#FF8A87` (red on dark, two shades for one job), `#C62828` (error), `#F0413E` (button edge), `#F2B7B6` and `#FBD3D2` (pink borders).
2. There are 20 fixed font sizes, including 12.5 and 13.5px.
3. Radii of 8, 10, 12, 16, 20 and 28px sit outside the three tokens.
4. `build.py` has 31 inline styles, mostly red words in headings. Use `h2 em`, or add a `.red` class.
5. `.el-card h4 i` and `.career h4 em` no longer match, because those headings are now h3. The red marker and red emphasis are missing as a result. `ws/2-programmes` fixes both.
6. The dark elective header on MCA and BCA (`style.css:596`).
7. Unused styles are still in the code: `.tag`, and the hidden decoration `.dot`, `.ring`, `.grid-bg::before` and `.grid-dark::before`. `ws/1-homepage` removes some of it.
8. Several rules are written twice, and later ones win: `.f-logo img`, `.adm-open`, `.hero-visual`. Edit the original rule, not the end of the file.

## Before you ship a visual change
Look at it at 390 and 1280, tab through it with a keyboard, then run `python3 build.py` and `tools/visual_check.js`. New colour, size or radius: use a token, or add one here with the reason.
