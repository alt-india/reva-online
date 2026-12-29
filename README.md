# REVA University Online – Admissions Site

Static site (HTML/CSS/JS, no framework). Pages: `index.html`, `mba.html`, `mca.html`, `bba.html`, `bca.html`, `about.html`, `admissions.html`, `contact.html`.

## Editing
- Shared pieces (header menus, footer, enquiry form) and all programme content live in **`build.py`**.
- Home page body lives in **`home.html`**.
- Words for the About Us, Admissions and Contact pages live in **`site_pages.py`**.
- Styles: `style.css`. Scripts: `main.js`.
- After editing `build.py` or `home.html`, run `python3 build.py` to regenerate the `.html` pages, then commit.

## Lead form
The form posts to our own function, `api/lead.js`, which checks each enquiry and forwards it. The destination address is the `LEAD_ENDPOINT` environment variable in Vercel. **Never put that address in `main.js` or anywhere else in this repository**: the site and the repository are public. The fields sent on are listed in `FIELDS` in `api/lead.js`.

## MBA specializations
`mba.html#finance-marketing` (etc.) shows that specialization in the hero title. Slugs are in `MBA_SPECS` in `build.py`.
