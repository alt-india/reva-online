# REVA University Online – Admissions Site

Static site (HTML/CSS/JS, no framework). Pages: `index.html`, `mba.html`, `mca.html`, `bba.html`, `bca.html`.

## Editing
- Shared pieces (side tabs, Programmes mega menu, footer, enquiry form) and all programme content live in **`build.py`**.
- Home page body lives in **`src/home.html`**.
- Styles: `style.css`. Scripts: `main.js`.
- After editing `build.py` or `src/home.html`, run `python3 build.py` to regenerate the `.html` pages, then commit.

## Lead form
Set `LEAD_ENDPOINT` at the top of `main.js` to your CRM/webhook URL. Leads POST as JSON with `name, phone, email, programme, city, source, page, ts` plus any `utm_*`, `fbclid`, `gclid`.

## MBA specialisations
`mba.html#finance-marketing` (etc.) shows that specialisation in the hero title. Slugs are in `MBA_SPECS` in `build.py`.
