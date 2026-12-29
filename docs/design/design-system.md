# Design system

**Owner:** `design-director` · **Read from:** `style.css`, `main.js`, `build.py`, `electives.py`, `home.html` and rendered pages at `000b235`, 2026-12-27 · **Issue:** #39

This describes what the code does, including where it is inconsistent. `style.css` is the source of truth. If this page and the stylesheet disagree, fix this page.

## Tokens

| Token | Value | Use |
|---|---|---|
| `--red` | `#E22A27` | Primary buttons, heading emphasis, markers |
| `--red-d` | `#C81F1C` | Red hover, small red text on pink |
| `--red-glow` | `rgba(226,42,39,.35)` | Button shadow |
| `--ink` | `#121212` | Text, header, dark sections |
| `--ink-2` | `#191919` | Desktop menu panels |
| `--cream` | `#F8F6F5` | Page background |
| `--cream-2` | `#F1EEEC` | Image placeholders, table group rows |
| `--pink` | `#FFECEC` | Chips, table totals, icon circles |
| `--muted` | `#5F5F63` | Secondary text |
| `--muted-2` | `#595960` | Not used anywhere |
| `--line` / `--line-d` | `#E7E3E0` / white at 10% | Borders on light / dark |
| `--r-sm` / `--r` / `--r-lg` | 6 / 14 / 22px | Buttons and fields / small cards / large cards |
| `--ease` | `cubic-bezier(.2,.7,.2,1)` | Transitions |
| `--bar` | 72px; 64px below 1024px | Header height |

### Contrast
WCAG AA needs 4.5:1 for body text and 3:1 for large text (24px, or 18.66px bold). Calculated from the hex values.

| Pair | Ratio | Rule |
|---|---|---|
| White on `--red`, or `--red` on white | 4.57 | Passes, with almost no margin. Never lighten the red |
| `--red` on `--cream` | 4.24 | Large text only |
| `--red` on `--pink` | 4.02 | Large text only. For small text use `--red-d` (5.03), as `.spec-chip` does |
| `--red` on `--ink` | 4.10 | Large text only. For small text use `#FF6B68` (6.74) |
| `--muted` on `--cream` | 5.90 | Passes |
| `#C62828` on white | 5.62 | Form errors |

## Type
Plus Jakarta Sans, weights 300 to 800, served from our own files: `plus-jakarta-sans.woff2`, and `plus-jakarta-sans-rupee.woff2` for the ₹ sign. The fallback is `system-ui`. Do not load fonts from another host. Body line height is 1.6; headings are 1.14 with -0.025em tracking.

| Role | Size | Weight |
|---|---|---|
| Homepage h1 | `clamp(36px, 4.6vw, 60px)`; 34px at 560 and below; 31px at 375 and below | 700 |
| Programme h1 | `clamp(38px, 4.6vw, 60px)`; the second line is `clamp(21px, 2.3vw, 30px)`. In laptop windows under 820px high: `clamp(36px, 3.4vw, 46px)` and 22px. At 375 and below: 34px and `clamp(16.5px, 5.4vw, 21px)` | 700; 600 for the second line |
| h2 | `clamp(34px, 2.9vw, 46px)`; 28px at 900 and below | 700 |
| Card heading | 18 to 32px, usually 20 to 24; one or two pixels less on phones | 700 |
| Hero lead | 17px; 16px on phones; 15px at 375 and below; 15.5px on programme pages in laptop windows under 820px high | 300 |
| `.lead` | 18px; 20px from 1600; 17px on phones | 400 |
| Card text, tables | 16px; 18px from 1600; 15 or 16px on phones | 400 |
| Labels, captions | 13px | 500 or 600 |
| Kicker | 16px; 15px on phones; 14px in the banners. .06em tracking, red square before it | 400; 500 in the banners |

`<em>` inside an h2 means red, not italic. It continues the line on laptops and takes its own line at 900 and below. For new work, use a size already in this table.

The official site uses 12 to 14px for much of its text. Ours is larger in the sections below the banner because small text left the page looking empty (CEO, 2026-12-29, issue #61). The banners were approved as they were, so their type stays separate.

## Layout
- `.container`: up to 1480px. Side margins are at least 48px from 1200, 24px below that, and 18px at 900 and below.
- Homepage sections: 72px top and bottom; 56px at 900 and below; 44px at 560 and below.
- Programme sections: 64px; 52px at 900 and below; 42px at 560 and below. Neighbours on the same background share one gap.
- Grid gaps: 16, 22 or 24px. Two-column text and image: 48px; the FAQ columns: 56px.
- Backgrounds alternate cream, white and ink.

### Breakpoints
| Width | What changes |
|---|---|
| 1600px and up | Reading text grows by about 2px |
| 1100px | Steps go to three columns, recognition logos to five, footer to two |
| 1024px | The header: full bar from 1024, accordion below. `wideMenu` in `main.js` uses the same value, so change both together |
| 900px | The main layout switch: mostly single column, bottom action bar. CSS only |
| 600 to 900px | Some blocks stay in two columns, including the facts bar |
| 560px | Smaller type, tighter sections, two-column logos |
| 400px | Overflow fixes for narrow phones |
| 480px high or less | The header stops sticking and the action bar is hidden |

## Header
`.site-header` is a dark sticky bar with the logo, six menus and "Apply Now".

- Each menu heading is a button (`.nav-top`) with `aria-expanded` and `aria-controls`. It shows the `.drop` panel after it. Programmes is full width (`.wide`); the rest are narrow (`.slim`).
- One panel is open at a time. Escape closes it and returns focus to its button. Pressing outside, choosing a link or crossing 1024px also closes it.
- Below 1024px, `#menuToggle` opens a full-screen menu and the panels become an accordion. The page behind cannot scroll or take focus.

## Components

| Component | Class | States and rules |
|---|---|---|
| Button | `.btn` with `.btn-red`, `.btn-dark`, `.btn-line` or `.btn-line-w` | Hover darkens and lifts 1px; the arrow moves 4px. One red button per group |
| Logo strip | `.logo-band`, `.logos` | Does not move. Every logo has alt text. Ten recognition logos, 52px high: five columns at 1100 and below, two at 560 and below. `.logos.partners` is 62px high |
| Programme card | `.mba`, `.card` | Shows duration, credits, eligibility and "Total programme fee" |
| Facts bar | `.facts-bar` | Full container width. Duration, eligibility, total programme fee, admission. Four columns; two from 600 to 900; one below |
| Banner on About Us, Admissions and Contact | `.p-hero` | The programme banner with a two-level breadcrumb and no certificate row. These pages set `data-page` on `body`, never `data-prog`, which preselects a programme in the form |
| Fee cards | `.fee-card` | Admissions. Four columns; two at 1100 and below; one at 560 and below. Filled from `PROGRAMMES` |
| Vision and mission | `.vm` | Ink card beside a white one; stacked at 900 and below |
| Leadership message | `.leader` | 88px round photograph, exact quotation, name and post |
| Contact details | `.reach` | Address, phone, WhatsApp and email with the footer icons |
| Semester accordion | `details.sem` | First one open. Rows must add up to the stated total |
| Table | `.ctable` | Header, group row, pink total row |
| Tabs | `.el-tabs` | See below |
| FAQ | `details` | The open question turns red |
| Enquiry dialog | `.modal`, `.sheet` | See below |
| Mobile action bar | `.m-bar` | At 900 and below, after 500px of scrolling. "Talk to a counsellor" and "Apply Now" |

**Focus.** One `:focus-visible` rule: a 3px solid ring, 3px away. It is ink on light backgrounds and white on dark ones. A new dark section must set `--focus:#fff`.

**Motion.** Sections marked `.rv` fade up 24px over .8s, only if `main.js` runs and they start below the fold. `prefers-reduced-motion` turns off all animation and transitions.

### Tabs
Used for specialization pairs on MBA and elective courses on MCA and BCA. The row is a `tablist`, each button a `tab` with `aria-selected`, each pane a `tabpanel`. Tab reaches the chosen tab only; Left, Right, Home and End move between them. The chosen tab is red. On laptops the tabs fill the full width; six become three by two. At 900 and below the row scrolls sideways. On MBA the choice is also kept in the page address.

### Enquiry form
- The title and the submit button both say "Request a callback".
- The form, the success panel (`.ok`) and the failure panel (`.failed`) replace each other, so there is only ever one submit button. Focus moves to the panel that appears.
- While sending, the button says "Sending…" and ignores further presses.
- **Field focus is dark:** an ink border and a soft ink shadow. Error red (`#C62828`) is only for errors and the required star. The ticked consent box and the submit button stay brand red.
- Errors for name, mobile and consent appear together beside their fields. Focus goes to the first.
- The failure panel keeps what was typed. It offers Try again, Review my details, a phone call and WhatsApp.
- Focus stays inside the dialog and returns on close. It closes with X, Escape or the backdrop.

## Inconsistencies to fix

**Still open**
1. 24 hex colours in `style.css`, besides white, are not tokens. The ones worth adding: `#FF6B68` and `#FF8A87` (red on dark, two shades for one job), `#C62828` (error), `#F0413E` (button edge), `#F2B7B6` and `#FBD3D2` (pink borders).
2. There are 21 fixed font sizes, including 12.5 and 13.5px.
3. Radii of 4, 8, 9, 10, 12, 16, 20 and 28px sit outside the three tokens. Some 14 and 22px values are typed in instead of using the token.
4. `build.py` has 13 inline styles and `electives.py` has one. Five are red words; use `h2 em`, or add a `.red` class.
5. Unused styles: `.tag`, `.link-arrow`, `.p-hero-visual .dot`, `--muted-2`. The classes `grid-dark`, `grid-bg` and `abt` are in the markup but have no styles.
6. At 900 and below, `.hero` top padding and `.p-hero-visual` order are each set twice, and `.f-bottom` is also repeated. The later rule wins. Edit the original.

**Fixed since the first version**
- The red markers and emphasis in elective and career cards show again.
- The header row of the MCA and BCA elective tables is readable.
- `.spec-chip` text passes contrast.
- The rings and grid decoration are gone, and `.f-logo img` is one rule.

## Before you ship a visual change
Look at it at 390 and 1280, and tab through it with a keyboard. Then run `python3 build.py` and the browser checks in the [testing strategy](../testing/strategy.md). New colour, size or radius: use a token, or add one here with the reason.
