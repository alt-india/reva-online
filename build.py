#!/usr/bin/env python3
"""Builds the home page, four programme pages, about.html, admissions.html and contact.html.

Shared pieces (header, menus, footer, enquiry form) live here once.
Home page body: home.html. Programme content: PROGRAMMES below.
About, Admissions and Contact words: site_pages.py.
Run:  python3 build.py
"""
import json
import re
import struct
from html import escape as e, unescape
from pathlib import Path
from electives import electives_section
import site_pages as sp

ROOT = Path(__file__).parent
SITE = "https://revaonline.in/"
ARR = '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
CHEVRON = '<svg class="chev" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>'

MBA_SPECS = [
    ("finance-business-analytics", "Finance and Business Analytics",
     "Financial decision-making combined with Python, SQL and predictive analytics."),
    ("finance-human-resource", "Finance and Human Resource",
     "Finance combined with talent management, employment law and people analytics."),
    ("finance-international-business", "Finance and International Business",
     "Finance combined with export-import management, trade policy and global marketing."),
    ("finance-marketing", "Finance and Marketing",
     "Finance combined with brand management, consumer behaviour and marketing analytics."),
    ("finance-operations-management", "Finance and Operations Management",
     "Finance combined with operations strategy, quality management and supply chains."),
    ("hr-marketing", "Human Resource and Marketing",
     "Talent management and people analytics combined with branding and consumer behaviour."),
]

# ------------------------------------------------------------------ structured data
# Built with json.dumps rather than string templates: the head block is an
# f-string and JSON is almost entirely braces, so templating it by hand would be
# a brace-escaping accident waiting to happen.
#
# Only facts carried by online.reva.edu.in appear here. Deliberately absent:
# aggregateRating, review, award and any outcome figure. Schema that asserts
# something nobody can point to is worse than no schema.

# One @graph per page, because the quality gate allows exactly one JSON-LD block.
# The three site-wide nodes repeat on every page so that @id references resolve
# within the page. tools/check_seo.py compares all of it with the visible text.

UNIVERSITY = {
    "@type": "CollegeOrUniversity",
    "@id": f"{SITE}#university",
    "name": "REVA University",
    "url": "https://www.reva.edu.in/",
    "address": {
        "@type": "PostalAddress",
        "addressLocality": "Bangalore",
        "addressRegion": "Karnataka",
        "addressCountry": "IN",
    },
    "sameAs": [
        "https://www.facebook.com/REVAUniversityofficial/",
        "https://www.youtube.com/@revauniversity_official",
    ],
}

SITE_NODES = [
    UNIVERSITY,
    {
        "@type": "EducationalOrganization",
        "@id": f"{SITE}#organization",
        "name": "REVA University Online",
        "url": SITE,
        "logo": f"{SITE}Reva-logo.svg",
        "parentOrganization": {"@id": f"{SITE}#university"},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Rukmini Knowledge Park, Kattigenahalli, Yelahanka",
            "addressLocality": "Bangalore",
            "addressRegion": "Karnataka",
            "postalCode": "560064",
            "addressCountry": "IN",
        },
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "admissions",
            "telephone": "+918951960141",
            "email": "admissions@revaonline.in",
        },
        "sameAs": [
            "https://www.instagram.com/revauniversity_online",
            "https://www.linkedin.com/in/reva-online-1426b1448",
        ],
    },
    {
        "@type": "WebSite",
        "@id": f"{SITE}#website",
        "name": "REVA University Online",
        "url": SITE,
        "inLanguage": "en",
        "publisher": {"@id": f"{SITE}#organization"},
    },
]


def _digits(text):
    """'24 Months' -> '24', '₹1,40,000' -> '140000'."""
    return "".join(c for c in text if c.isdigit())


def _credits(d):
    """Programme total, summed from the semester tables shown on the page."""
    return sum(s[2] for s in d["sems"])


def _elig(d):
    """The facts-bar eligibility as a phrase: "a bachelor's degree with a minimum of 50%"."""
    text = " ".join(x for x in d["elig"] if x).strip()
    for a, b in [("Bachelor's Degree", "a bachelor's degree"), ("(Min. 50%)", "with a minimum of 50%"),
                 (" / ", " or "), ("Equivalent", "equivalent"), ("or equivalent qual", "or an equivalent qual")]:
        text = text.replace(a, b)
    return text


def _graph(*nodes):
    text = json.dumps({"@context": "https://schema.org", "@graph": SITE_NODES + [n for n in nodes if n]},
                      ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")      # a literal </script> would end the block


def faq_jsonld(url, body):
    """FAQPage read back out of the rendered FAQ section.

    Extracting it, instead of building it from the same source a second time,
    means the markup cannot say anything the visible text does not.
    """
    section = re.search(r'<section class="faq" id="faq">(.*?)</section>', body, re.S)
    pairs = re.findall(r"<details[^>]*><summary>(.*?)</summary>(.*?)</details>", section.group(1), re.S) if section else []
    if not pairs:
        raise SystemExit(f"no FAQ found in the page body for {url}")

    def text(fragment):
        return " ".join(unescape(re.sub(r"<[^>]+>", " ", fragment)).split())

    return {
        "@type": "FAQPage",
        "@id": f"{url}#faq",
        "isPartOf": {"@id": f"{url}#webpage"},
        "mainEntity": [{"@type": "Question", "name": text(q),
                        "acceptedAnswer": {"@type": "Answer", "text": text(a)}} for q, a in pairs],
    }


def webpage_jsonld(url, title, desc, image, **extra):
    return {
        "@type": "WebPage",
        "@id": f"{url}#webpage",
        "url": url,
        "name": title,
        "description": desc,
        "inLanguage": "en",
        "isPartOf": {"@id": f"{SITE}#website"},
        "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + image, "width": 1200, "height": 630},
        **extra,
    }


def breadcrumb_jsonld(url, crumbs):
    return {
        "@type": "BreadcrumbList",
        "@id": f"{url}#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": n, "name": name, **({"item": item} if item else {})}
            for n, (name, item) in enumerate(crumbs, 1)
        ],
    }


def programme_jsonld(key, d, desc, body):
    url = f"{SITE}{key}.html"
    crumbs = [("Home", SITE), ("Programmes", f"{SITE}#programmes"), (d["code"], None)]
    return _graph(
        webpage_jsonld(url, d["meta_title"], desc, f"og-{key}.jpg",
                       breadcrumb={"@id": f"{url}#breadcrumb"}, mainEntity={"@id": f"{url}#programme"}),
        breadcrumb_jsonld(url, crumbs),
        {
            # Course as well as programme: Google's course list reads only Course.
            "@type": ["EducationalOccupationalProgram", "Course"],
            "@id": f"{url}#programme",
            "name": f"Online {d['code']}",
            "description": d["desc"],
            "url": url,
            "provider": {k: UNIVERSITY[k] for k in ("@type", "@id", "name", "url")},
            "educationalCredentialAwarded": d["title"],
            "educationalProgramMode": "online",
            "numberOfCredits": _credits(d),
            "timeToComplete": f"P{_digits(d['duration'][0])}M",
            "programPrerequisites": " ".join(x for x in d["elig"] if x).strip(),
            "offers": {
                "@type": "Offer",
                "price": _digits(d["fee"]),
                "priceCurrency": "INR",
                "category": "Total programme fee",
                "url": url,
            },
        },
        faq_jsonld(url, body),
    )


def home_jsonld(title, desc, body):
    return _graph(
        webpage_jsonld(SITE, title, desc, "og-home.jpg", about={"@id": f"{SITE}#organization"}),
        {
            "@type": "ItemList",
            "@id": f"{SITE}#programme-list",
            "name": "Online degree programmes",
            "itemListElement": [
                {"@type": "ListItem", "position": n, "url": f"{SITE}{k}.html"}
                for n, k in enumerate(PROGRAMMES, 1)
            ],
        },
        faq_jsonld(SITE, body),
    )


# ------------------------------------------------------------------ search copy
# Descriptions and the factual FAQ answers are built from PROGRAMMES, so a fee or
# eligibility change reaches the page, the snippet and the markup together.
def programme_desc(key, d):
    kind = {"mba": " with dual specializations", "bba": " in Finance & Banking"}.get(key, "")
    elig = _elig(d).removeprefix("a ").replace("an equivalent qualification", "equivalent")
    return (f"UGC-entitled online {d['code']}{kind} from REVA University (NAAC A+). Total fee {d['fee']}, "
            f"{d['duration'][0].lower()}, {_credits(d)} credits. Eligibility: {elig}.")


def programme_faqs(d):
    code, months, sems = d["code"], d["duration"][0].lower(), _digits(d["duration"][1])
    return [
        (f"What is the total fee for the Online {code}?",
         f"{d['fee']}. That is the total programme fee for all {sems} semesters, not an annual fee."),
        (f"Who is eligible for the Online {code}?", f"Applicants require {_elig(d)}."),
        (f"What is the duration of the Online {code}, and how many credits does it carry?",
         f"{months.capitalize()} across {sems} semesters, for a total of {_credits(d)} credits."),
        (f"Is the Online {code} UGC-entitled?",
         f"Yes. The Online {code} is UGC-entitled. REVA University offers it under the UGC regulations that apply to online degrees."),
        ("How are examinations conducted?",
         "Semester-end examinations are held online with AI-enabled proctoring and carry 70% of the marks. "
         "Internal assessment, such as assignments, quizzes and projects, carries the remaining 30%."),
    ] + d["faqs"]


def _grouped(fact):
    """Programmes sharing a fact: [('Online MBA and MCA', fact), ('Online BBA and BCA', fact)]."""
    groups = {}
    for key in ("mba", "mca", "bba", "bca"):
        groups.setdefault(fact(PROGRAMMES[key]), []).append(PROGRAMMES[key]["code"])
    return [("Online " + " and ".join(codes), value) for value, codes in groups.items()]


def home_faqs():
    fees = " and ".join(f"{fee} for the {names}" for names, fee in _grouped(lambda d: d["fee"]))
    length = " ".join(f"The {names} take {m.lower()} across {_digits(sem)} semesters and carry {cr} credits each."
                      for names, (m, sem, cr) in _grouped(lambda d: (*d["duration"], _credits(d))))
    elig = " ".join(f"{names}: {what.removeprefix('a ')}." for names, what in _grouped(_elig))
    return [("What is the total fee for each programme?",
             f"The total programme fee is {fees}. That covers all semesters and is not an annual fee."),
            ("Who is eligible to apply?", elig),
            ("What is the duration of each programme, and how many credits does it carry?", length)]


def faq_items(pairs, first_open=False):
    return "".join(f'<details{" open" if first_open and i == 0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>'
                   for i, (q, a) in enumerate(pairs))


# ------------------------------------------------------------------ head / chrome
def head(title, desc, canonical, jsonld=None, image="og-home.jpg", image_alt="Online degrees from REVA University: MBA, MCA, BBA and BCA", noindex=False):
    # Indexing before approval is controlled by robots.txt and vercel.json, never
    # here: a flag-driven noindex on real pages is one missed rebuild from a
    # launch that search engines cannot see. noindex is only for the 404 page.
    robots = "noindex" if noindex else "max-image-preview:large"
    sd = f'<script type="application/ld+json">{jsonld}</script>' if jsonld else ""
    verify = (f'<meta name="google-site-verification" content="{SEARCH_CONSOLE_TOKEN}">'
              if SEARCH_CONSOLE_TOKEN else "")
    # Analytics is withheld entirely until the site is approved AND an id is set.
    # An unapproved site should not be sending measurement traffic anywhere.
    analytics = ""
    if GA4_MEASUREMENT_ID and APPROVED_FOR_PUBLIC:
        analytics = (
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_MEASUREMENT_ID}"></script>'
            '<script>window.dataLayer=window.dataLayer||[];'
            'function gtag(){dataLayer.push(arguments);}'
            "gtag('js',new Date());"
            f"gtag('config','{GA4_MEASUREMENT_ID}',{{'anonymize_ip':true}});</script>"
        )
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{SITE}{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="REVA University Online">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{canonical}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(image_alt)}">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}{image}">
<meta name="twitter:image:alt" content="{e(image_alt)}">
<meta name="theme-color" content="#121212">
<link rel="icon" href="reva-fab-icon.png">
<link rel="preload" href="/plus-jakarta-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
<script>window.CONSENT_VERSION="{CONSENT_VERSION}";</script>
{verify}{analytics}
{sd}
</head>
'''

def programmes_panel(current=""):
    """The four degrees with length and fee, straight from PROGRAMMES."""
    def degree(key, extra=""):
        d = PROGRAMMES[key]
        here = ' aria-current="page"' if key == current else ""
        title = d["title"].replace(f' ({d["code"]})', "")
        return (f'<div class="deg"><a class="deg-a" href="{key}.html"{here}><b>{d["code"]}</b><span>{e(title)}</span>'
                f'<small>{d["duration"][0].lower()} · {d["fee"]} total fee</small></a>{extra}</div>')
    specs = "".join(f'<li><a href="mba.html#{s}">{e(n)}</a></li>' for s, n, _ in MBA_SPECS)
    return f'''
        <div class="degs-pg">
          <p class="drop-h">Postgraduate</p>
          {degree("mba", f'<p class="deg-h">Specializations</p><ul class="deg-specs">{specs}</ul>')}
          {degree("mca")}
        </div>
        <div class="degs-ug">
          <p class="drop-h">Undergraduate</p>
          {degree("bba")}
          {degree("bca")}
        </div>'''


SKIP_LINK = ('<a class="skip-link" href="#main">Skip to main content</a>')


# (panel id, label, links). "#enquire" opens the enquiry form.
MENU = [
    ("admissions", "Admissions", [("Admissions Overview", "admissions.html"), ("Eligibility &amp; Fees", "admissions.html#programme-fees"),
                                  ("Admission Process", "admissions.html#process"), ("Required Documents", "admissions.html#documents"),
                                  ("Payment Options", "admissions.html#payment"), ("Apply Now", "#enquire")]),
    ("about", "About Us", [("About REVA Online", "about.html"), ("Vision &amp; Mission", "about.html#vision"),
                           ("Learning Experience", "about.html#learning"), ("Recognition &amp; Accreditation", "about.html#recognition"),
                           ("Leadership", "about.html#leadership"), ("AI Certifications", "/#certifications")]),
    ("contact", "Contact", [("Contact Us", "contact.html"), ("Talk to a counsellor", "#enquire"), ("Help &amp; FAQs", "/#faq"),
                            ("Call +91 89519 60141", "tel:+918951960141")]),
]
NEW_TAB = '<span class="vh"> (opens in a new tab)</span>'


def official(path, label):
    return f'<a href="https://online.reva.edu.in/{path}" target="_blank" rel="noopener">{label}{NEW_TAB}</a>'


def chrome_top(current=""):
    def top(panel, label, body, cls):
        return (f'      <li class="{cls}"><button type="button" class="nav-top" aria-expanded="false" aria-controls="nav-{panel}">{label}{CHEVRON}</button>\n'
                f'        <div class="drop" id="nav-{panel}" hidden>{body}</div></li>')

    def link(t, h):
        if h == "#enquire":
            return f'<button type="button" class="js-enquire">{t}</button>'
        here = ' aria-current="page"' if h == f"{current}.html" else ""
        return f'<a href="{h}"{here}>{t}</a>'

    items = [top("programmes", "Programmes", f'<div class="container degs">{programmes_panel(current)}\n        </div>', "wide")]
    for panel, label, links in MENU:
        items.append(top(panel, label, '<ul>' + "".join(f"<li>{link(t, h)}</li>" for t, h in links) + '</ul>', "slim"))
    items = "\n".join(items)
    return f'''<header class="site-header" id="siteHeader">
<nav class="container nav-bar" aria-label="Main">
  <a href="/" class="logo"><img src="Reva-logo.svg" alt="REVA University Online, home" width="287" height="37" loading="lazy"></a>
  <button type="button" class="menu-toggle" id="menuToggle" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span><span></span></button>
  <div class="menu" id="menu">
    <ul class="nav-list">
{items}
    </ul>
    <button type="button" class="btn btn-red js-enquire">Apply Now</button>
  </div>
</nav>
</header>
'''

def cta_block():
    return f'''
<section class="cta-wrap">
  <div class="container">
    <div class="cta rv">
      <div>
        <h2>Begin your REVA Online admission</h2>
        <p>Receive guidance on programmes, eligibility, fees and the admission process from an admissions counsellor.</p>
        <div class="btns">
          <a href="#" class="btn btn-dark js-enquire">Apply Now {ARR}</a>
          <a href="#" class="btn btn-line-w js-enquire">Talk to a counsellor</a>
        </div>
      </div>
      <div class="cta-img"><img src="footerApplication.webp" alt="Three friends standing together outdoors under a tree" loading="lazy"></div>
    </div>
  </div>
</section>'''

def footer():
    mba = "\n".join(f'        <li><a href="mba.html#{s}">MBA – {e(n)}</a></li>' for s, n, _ in MBA_SPECS)
    return f'''
<footer class="pattern-bg">
  <div class="container f-grid">
    <div>
      <a href="/" class="f-logo"><img src="reva-logo-white.svg" alt="REVA University Online" loading="lazy"></a>
      <p class="f-about">UGC-entitled online degrees from REVA University, Bangalore.</p>
      <div class="f-row"><img src="location.svg" alt="" loading="lazy"><span>Rukmini Knowledge Park, Kattigenahalli, Yelahanka, Bangalore, Karnataka, India, 560&nbsp;064</span></div>
      <div class="f-row"><img src="calling.svg" alt="" loading="lazy"><a href="tel:+918951960141">+91 89519 60141</a></div>
      <div class="f-row"><img src="mail.svg" alt="" loading="lazy"><a href="mailto:admissions@revaonline.in">admissions@revaonline.in</a></div>
      <h2 class="f-follow">Connect with us</h2>
      <div class="f-social">
        <a href="https://www.facebook.com/REVAUniversityofficial/" target="_blank" rel="noopener" aria-label="Facebook (opens in a new tab)"><img src="facebook.svg" alt="" loading="lazy"></a>
        <a href="https://www.youtube.com/@revauniversity_official" target="_blank" rel="noopener" aria-label="YouTube (opens in a new tab)"><img src="youtube.svg" alt="" loading="lazy"></a>
        <a href="https://www.instagram.com/revauniversity_online" target="_blank" rel="noopener" aria-label="Instagram (opens in a new tab)"><img src="instagram.svg" alt="" loading="lazy"></a>
        <a href="https://www.linkedin.com/in/reva-online-1426b1448" target="_blank" rel="noopener" aria-label="LinkedIn (opens in a new tab)"><img src="linkden.svg" alt="" loading="lazy"></a>
      </div>
    </div>
    <div>
      <h2>Programmes</h2>
      <h3>Postgraduate</h3>
      <ul>
        <li><a href="mba.html">MBA</a></li>
{mba}
        <li><a href="mca.html">MCA</a></li>
      </ul>
      <h3>Undergraduate</h3>
      <ul><li><a href="bca.html">BCA</a></li><li><a href="bba.html">BBA – Finance and Banking</a></li></ul>
    </div>
    <div>
      <h2>About Us</h2>
      <ul>
        <li><a href="about.html">About REVA Online</a></li>
        <li><a href="about.html#vision">Vision and Mission</a></li>
        <li><a href="about.html#recognition">Recognition</a></li>
        <li><a href="about.html#leadership">Leadership</a></li>
        <li><a href="/#certifications">AI Certifications</a></li>
      </ul>
    </div>
    <div>
      <h2>Admissions</h2>
      <ul>
        <li><a href="admissions.html">Admissions Overview</a></li>
        <li><a href="admissions.html#process">Admission Process</a></li>
        <li><a href="admissions.html#programme-fees">Eligibility and Fees</a></li>
        <li><a href="contact.html">Contact Us</a></li>
        <li><a href="/#faq">FAQs</a></li>
        <li><button type="button" class="js-enquire">Apply Now</button></li>
      </ul>
    </div>
  </div>
  <div class="container f-bottom">
    <span>© 2026 REVA University Online. All rights reserved.</span>
    <ul>
      <li>{official("privacy-policy", "Privacy Policy")}</li>
      <li>{official("terms-conditions", "Terms &amp; Conditions")}</li>
      <li>{official("mandatory-disclosures", "Mandatory Disclosures")}</li>
    </ul>
  </div>
</footer>

<aside class="m-bar" id="mbar" aria-label="Enquire">
  <button type="button" class="btn btn-line js-enquire">Talk to a counsellor</button>
  <button type="button" class="btn btn-red js-enquire">Apply Now</button>
</aside>

<div class="modal" id="modal" role="dialog" aria-modal="true" aria-labelledby="mTitle">
  <div class="sheet">
    <button class="close" id="mClose" aria-label="Close">×</button>
    <form id="lead" novalidate>
      <div id="formBody">
        <div class="hp" aria-hidden="true"><label for="hp_ref">Leave this field empty</label><input id="hp_ref" name="hp_ref" type="text" tabindex="-1" autocomplete="off" aria-hidden="true"></div>

        <h3 id="mTitle">Request a callback</h3>
        <p class="sub">Share your details to request a call from an admissions counsellor.</p>
        <div class="field"><label for="name">Full Name <span class="req" aria-hidden="true">*</span></label><input id="name" name="name" autocomplete="name" placeholder="Enter your full name" required aria-describedby="nameErr"><div class="err" id="nameErr" hidden></div></div>
          <div class="field"><label for="phone">Mobile Number <span class="req" aria-hidden="true">*</span></label><div class="phone-box" id="phoneBox"><select class="cc" id="cc" name="cc" aria-label="Country code">
              <option value="91" data-name="India" data-min="10" data-max="10" data-start="[6-9][0-9]{{9}}" selected>+91 India</option>
              <option value="971" data-name="United Arab Emirates" data-min="9" data-max="9">+971 UAE</option>
              <option value="966" data-name="Saudi Arabia" data-min="9" data-max="9">+966 Saudi</option>
              <option value="974" data-name="Qatar" data-min="8" data-max="8">+974 Qatar</option>
              <option value="968" data-name="Oman" data-min="8" data-max="8">+968 Oman</option>
              <option value="965" data-name="Kuwait" data-min="8" data-max="8">+965 Kuwait</option>
              <option value="973" data-name="Bahrain" data-min="8" data-max="8">+973 Bahrain</option>
              <option value="65" data-name="Singapore" data-min="8" data-max="8">+65 Singapore</option>
              <option value="60" data-name="Malaysia" data-min="9" data-max="10">+60 Malaysia</option>
              <option value="44" data-name="United Kingdom" data-min="10" data-max="10">+44 UK</option>
              <option value="1" data-name="United States" data-min="10" data-max="10">+1 USA</option>
              <option value="1c" data-name="Canada" data-min="10" data-max="10">+1 Canada</option>
              <option value="61" data-name="Australia" data-min="9" data-max="9">+61 Australia</option>
              <option value="other">Other</option>
            </select><input id="phone" name="phone" type="tel" inputmode="numeric" autocomplete="tel-national" required maxlength="10" aria-describedby="phoneHint phoneErr"></div>
          <select id="ccMore" class="cc-more" aria-label="Country" aria-describedby="phoneErr" hidden>
              <option value="">Select country</option>
              <option value="54" data-name="Argentina" data-min="10" data-max="10">+54 Argentina</option>
              <option value="43" data-name="Austria" data-min="10" data-max="11">+43 Austria</option>
              <option value="880" data-name="Bangladesh" data-min="10" data-max="10">+880 Bangladesh</option>
              <option value="32" data-name="Belgium" data-min="9" data-max="9">+32 Belgium</option>
              <option value="55" data-name="Brazil" data-min="10" data-max="11">+55 Brazil</option>
              <option value="86" data-name="China" data-min="11" data-max="11">+86 China</option>
              <option value="57" data-name="Colombia" data-min="10" data-max="10">+57 Colombia</option>
              <option value="420" data-name="Czechia" data-min="9" data-max="9">+420 Czechia</option>
              <option value="45" data-name="Denmark" data-min="8" data-max="8">+45 Denmark</option>
              <option value="20" data-name="Egypt" data-min="10" data-max="10">+20 Egypt</option>
              <option value="358" data-name="Finland" data-min="9" data-max="10">+358 Finland</option>
              <option value="33" data-name="France" data-min="9" data-max="9">+33 France</option>
              <option value="49" data-name="Germany" data-min="10" data-max="11">+49 Germany</option>
              <option value="233" data-name="Ghana" data-min="9" data-max="9">+233 Ghana</option>
              <option value="30" data-name="Greece" data-min="10" data-max="10">+30 Greece</option>
              <option value="852" data-name="Hong Kong" data-min="8" data-max="8">+852 Hong Kong</option>
              <option value="36" data-name="Hungary" data-min="9" data-max="9">+36 Hungary</option>
              <option value="62" data-name="Indonesia" data-min="9" data-max="12">+62 Indonesia</option>
              <option value="353" data-name="Ireland" data-min="9" data-max="9">+353 Ireland</option>
              <option value="972" data-name="Israel" data-min="9" data-max="9">+972 Israel</option>
              <option value="39" data-name="Italy" data-min="9" data-max="10">+39 Italy</option>
              <option value="81" data-name="Japan" data-min="10" data-max="10">+81 Japan</option>
              <option value="254" data-name="Kenya" data-min="9" data-max="9">+254 Kenya</option>
              <option value="82" data-name="South Korea" data-min="9" data-max="10">+82 South Korea</option>
              <option value="52" data-name="Mexico" data-min="10" data-max="10">+52 Mexico</option>
              <option value="977" data-name="Nepal" data-min="10" data-max="10">+977 Nepal</option>
              <option value="31" data-name="Netherlands" data-min="9" data-max="9">+31 Netherlands</option>
              <option value="64" data-name="New Zealand" data-min="8" data-max="10">+64 New Zealand</option>
              <option value="234" data-name="Nigeria" data-min="10" data-max="10">+234 Nigeria</option>
              <option value="92" data-name="Pakistan" data-min="10" data-max="10">+92 Pakistan</option>
              <option value="63" data-name="Philippines" data-min="10" data-max="10">+63 Philippines</option>
              <option value="48" data-name="Poland" data-min="9" data-max="9">+48 Poland</option>
              <option value="351" data-name="Portugal" data-min="9" data-max="9">+351 Portugal</option>
              <option value="40" data-name="Romania" data-min="9" data-max="9">+40 Romania</option>
              <option value="7" data-name="Russia" data-min="10" data-max="10">+7 Russia</option>
              <option value="27" data-name="South Africa" data-min="9" data-max="9">+27 South Africa</option>
              <option value="34" data-name="Spain" data-min="9" data-max="9">+34 Spain</option>
              <option value="94" data-name="Sri Lanka" data-min="9" data-max="9">+94 Sri Lanka</option>
              <option value="46" data-name="Sweden" data-min="9" data-max="9">+46 Sweden</option>
              <option value="41" data-name="Switzerland" data-min="9" data-max="9">+41 Switzerland</option>
              <option value="886" data-name="Taiwan" data-min="9" data-max="9">+886 Taiwan</option>
              <option value="255" data-name="Tanzania" data-min="9" data-max="9">+255 Tanzania</option>
              <option value="66" data-name="Thailand" data-min="9" data-max="9">+66 Thailand</option>
              <option value="90" data-name="Turkey" data-min="10" data-max="10">+90 Turkey</option>
              <option value="256" data-name="Uganda" data-min="9" data-max="9">+256 Uganda</option>
              <option value="380" data-name="Ukraine" data-min="9" data-max="9">+380 Ukraine</option>
              <option value="84" data-name="Vietnam" data-min="9" data-max="9">+84 Vietnam</option>
              <option value="263" data-name="Zimbabwe" data-min="9" data-max="9">+263 Zimbabwe</option>
          </select>
          <div class="hint" id="phoneHint">10-digit mobile number</div>
          <div class="err" id="phoneErr" role="alert" hidden></div></div>
          <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" placeholder="you@email.com"><div class="hint" id="emailHint" hidden>That email looks incomplete. You can still send your request.</div></div>
          <div class="field"><label for="programme">Programme</label>
            <select id="programme" name="programme"><option value="">Select</option><option>MBA</option><option>MCA</option><option>BBA</option><option>BCA</option></select></div>
          <div class="field"><label for="city">City</label><input id="city" name="city" autocomplete="address-level2" placeholder="Your city"></div>
        <div class="field"><label for="startWhen">Preferred start date</label>
          <select id="startWhen" name="start_when"><option value="">Select</option><option value="immediately">Immediately</option><option value="within_1_month">Within a month</option><option value="within_3_months">Within 3 months</option><option value="undecided">Not decided yet</option></select></div>
        <label class="consent"><input type="checkbox" id="consent" name="consent" value="yes" required aria-describedby="consentErr"> I authorise REVA University to contact me via call, SMS, email or WhatsApp.</label>
        <div class="err" id="consentErr" hidden></div>
        <button class="btn btn-red" type="submit" id="leadSubmit"><span>Request a callback</span> {ARR}</button>
      </div>
      <div class="failed" id="failed" tabindex="-1" role="group" aria-labelledby="failedTitle" aria-describedby="failedWhy" hidden>
        <div class="tick tick-warn" aria-hidden="true">!</div>
        <b id="failedTitle">Your request could not be submitted</b>
        <span id="failedWhy">A technical error occurred on our side. Your details have been retained. Please try again.</span>
        <button type="submit" class="btn btn-red" id="failedRetry"><span>Try again</span></button>
        <button type="button" class="btn btn-line" id="failedEdit">Review my details</button>
        <a class="btn btn-line" id="failedCall" href="tel:+918951960141">Call an admissions counsellor</a>
        <a class="btn btn-line" id="failedWa" href="#" target="_blank" rel="noopener">Message on WhatsApp</a>
      </div>
      <div class="ok" id="ok" tabindex="-1" role="group" aria-labelledby="okTitle" aria-describedby="okText"><div class="tick" aria-hidden="true">✓</div><b id="okTitle">Request sent</b><span id="okText">Your request for a call on the mobile number you gave has gone to the admissions team.</span><a class="btn btn-red wa" id="waBtn" href="https://wa.me/918951960141" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
    </form>
  </div>
</div>

<script src="main.js"></script>
</body>
</html>
'''

# ------------------------------------------------------------------ programme content
LEARN_TILES = [("Learn-1.svg", "Recorded lectures"), ("Learn-2.svg", "Live sessions"), (None, None),
               ("Learn-4.svg", "Discussion forums"), ("Learn-5.svg", "LMS access"), ("Learn-6.svg", "Digital library"), ("Learn-7.svg", "Proctored examinations")]

PROGRAMMES = {
 "mca": dict(
    code="MCA", title="Master of Computer Applications (MCA)", meta_title="Online MCA | REVA University Online",
    desc="An online MCA over two years, covering programming, databases, cloud computing, artificial intelligence and machine learning, with a major project in the final semester.",
    student="mca_reva_student.webp", student_alt="Smiling man in glasses holding a tablet", microsoft=True,
    duration=("24 Months", "4 Sem"), elig=("Bachelor's Degree", "(Min. 50%)"), fee="₹1,40,000",
    about_h='Core areas of study <em>in the MCA</em>', about_img="about-mca.webp",
    about=["Advanced Programming & Development", "Artificial Intelligence & Machine Learning", "Cyber Security & Secure Computing", "Cloud Computing & AI Technologies",
           "Database Design & Data Engineering", "Industry Ready Projects & Problem Solving"],
    curr_intro="The programme spans four semesters, with practical labs in the first three and a major project in the fourth.",
    sems=[
      ("Programming Foundations & Software Engineering", [("Mathematics for Computer Applications", 4), ("Object Oriented Programming using JAVA", 4), ("Relational Database Management Systems", 4), ("Operating Systems", 4), ("Software Engineering", 4), "Practical Courses", ("JAVA Lab", 2), ("RDBMS Lab", 2)], 24),
      ("Development & Intelligent Systems", [("Design and Analysis of Algorithm", 4), ("Python Programming", 4), ("Computer Networks", 4), ("Web Development Framework", 4), ("Artificial Intelligence", 4), "Practical Courses", ("Python Lab", 2), ("Web Programming Lab", 2)], 24),
      ("Emerging Technologies & Analytics", [("Machine Learning", 4), ("Cloud Computing", 4), ("Big Data Analytics", 4), ("Internet of Things", 4), ("Elective Course-1", 4), "Practical Courses", ("Machine Learning Lab in Python", 2), ("Data Analytics using R Lab", 2)], 24),
      ("Research, Innovation & Industry Project", [("Research Methodology", 4), ("Deep Learning", 4), ("Elective Course-2", 4), ("Elective Course-3", 4), "Project", ("Major Project Work and Viva-voce", 8)], 24),
    ],
    eval_intro="Internal assessment carries 30% of the total marks and the semester-end examination carries 70%.",
    learn_intro="Develop practical skills through virtual coding labs, cloud environments and AI-assisted software development.",
    learn_cards=[("learning-mca-1.webp", "Applied coding and development", "Write and test code in virtual labs and on cloud platforms, and apply these skills in projects."),
                 ("learning-mca-2.webp", "Collaboration with faculty and peers", "Participate in live classes, mentoring, group coding and collaborative projects.")],
    tile3=("code-3.svg", "Coding labs"),
    career_intro="Graduates may pursue careers in software engineering, full-stack development, cloud computing, cybersecurity, AI and data analytics.",
    roles=["Software Developer", "Full Stack Developer", "Cloud Engineer", "AI Engineer", "Cyber Security Associate"],
    fit=[("Working professionals", "Advance your technology career while continuing to work."), ("Startup aspirants", "Develop the skills to launch technology products."), ("IT graduates", "Strengthen your software development expertise."),
         ("Career switchers", "Transition into a technology career."), ("Aspiring specialists", "Develop deeper knowledge of AI, cloud computing or cybersecurity."), ("Remote learners", "Study from any location with an internet connection.")],
    faqs=[("Does the MCA include practical work?", "Yes. The programme includes labs, programming exercises and projects, including work based on industry applications."),
          ("Does the MCA cover emerging technologies?", "Yes. The curriculum includes AI, machine learning and cloud computing, and cybersecurity is available as an elective."),
          ("Does the MCA prepare graduates for technical leadership?", "Yes. The programme prepares graduates for both leadership and specialist technical roles.")]),
 "mba": dict(
    code="MBA", title="Master of Business Administration", meta_title="Online MBA | REVA University Online",
    desc="A two-year online MBA for working professionals. It offers a dual specialization, chosen from six pairs across finance, marketing, HR, operations, analytics and international business.",
    student="mba_reva_student.webp", student_alt="Smiling man in a navy suit holding a laptop", microsoft=False,
    duration=("24 Months", "4 Sem"), elig=("Bachelor's Degree", ""), fee="₹1,40,000",
    about_h='Core areas of study <em>in the MBA</em>', about_img="about-mba.webp",
    about=["International Business Environment", "Global Marketing Management", "Export–Import Management",
           "International Trade Policy & Practices", "Global Business Challenges & Trends", "International Business Law & Arbitration"],
    curr_intro="The programme spans four semesters. The first two establish management foundations; the final two cover both specializations and a major project.",
    sems=[
      ("Management Foundations & Business Essentials", [("Management Principles & Organizational Behaviour", 4), ("Managerial Economics & Business Environment", 4), ("Accounting for Managers", 4), ("Quantitative Techniques for Business Decisions", 4), ("Digital Business & Enterprise Systems", 4), ("Business Communication & Managerial Skills", 3)], 23),
      ("Core Business Functions & Contemporary Practices", [("Marketing Management", 4), ("Human Resource Management", 4), ("Corporate Social Responsibility & Global Ethics", 4), ("Applied Business Research", 4), ("International Business Law & Regulatory Compliance", 4), ("Contemporary Business Case Studies", 3)], 23),
      ("Global Strategy & Specialized Expertise", [("Strategic Management", 4), ("Indian Knowledge System", 2), ("Specialization-1 Course-1", 3), ("Specialization-1 Course-2", 3), ("Specialization-1 Course-3", 3), ("Specialization-2 Course-1", 3), ("Specialization-2 Course-2", 3), ("Specialization-2 Course-3", 3)], 24),
      ("Advanced International Practice & Industry Project", [("Major Project / International Industry Project", 8), ("Specialization-1 Course-4", 3), ("Specialization-1 Course-5", 3), ("Specialization-1 Course-6", 3), ("Specialization-2 Course-4", 3), ("Specialization-2 Course-5", 3), ("Specialization-2 Course-6", 3)], 26),
    ],
    eval_intro="Internal assessment carries 30% of the total marks and the semester-end examination carries 70%.",
    learn_intro="Learn through business cases, market examples and digital strategy.",
    learn_cards=[("learning-mba-1.webp", "Applied business learning", "Examine market examples, business scenarios and practical applications."),
                 ("learning-mba-2.webp", "Collaboration with faculty and peers", "Participate in live classes, discussions, mentoring and group work.")],
    tile3=("global-ler.svg", "Business cases"),
    career_intro="Graduates may pursue careers in international business, trade, marketing and business development.",
    roles=["International Business Manager", "Export–Import Manager", "International Trade Professional", "International Business Consultant", "Business Development Manager"],
    fit=[("Working professionals", "Complement your experience with international business skills."), ("International business aspirants", "Understand how companies trade and operate across countries."), ("Export and import professionals", "Strengthen your knowledge of international trade."),
         ("Global marketing professionals", "Develop marketing skills for international markets."), ("Entrepreneurs", "Prepare to expand your business internationally."), ("Career switchers", "Prepare to transition into international business.")],
    faqs=[("How many specialization courses does the MBA include?", "The programme includes six courses in each of the two chosen specializations."),
          ("Does the MBA include a major project?", "Yes. The major project is undertaken in Semester 4 and carries 8 credits.")]),
 "bba": dict(
    code="BBA", title="Bachelor of Business Administration", meta_title="Online BBA – Finance and Banking | REVA University Online",
    desc="A three-year online BBA in Finance and Banking, covering accounting, economics, marketing and business law alongside banking courses.",
    student="bba_reva_student.webp", student_alt="Smiling young man holding a notebook", microsoft=False, spec_chip="BBA – Finance and Banking",
    duration=("36 Months", "6 Sem"), elig=("10+2", "/ equivalent qualification"), fee="₹1,30,000",
    about_h='Core areas of study <em>in the BBA</em>', about_img="about-bba.webp",
    about=["Banking Management", "International Banking Operations", "Corporate Banking", "Banking Technology & Operations", "Investment Banking", "Banking Regulation & Risk Management"],
    curr_intro="The programme spans six semesters, with banking and finance specialization courses from Semester 3 to Semester 6.",
    sems=[
      ("Business Foundations & Management Essentials", [("Business Organisation and Environment", 4), ("Introduction to Management", 4), ("Financial Accounting for Executives", 4), ("Microeconomics", 4), ("Business Communication", 4), ("Negotiation and Leadership Skills", 3)], 23),
      ("Core Business Functions & Professional Skills", [("Financial Management", 4), ("Marketing Management", 4), ("Human Resource Management", 4), ("Business Statistics", 4), ("Business Law", 4)], 20),
      ("Business Economics & Banking Fundamentals", [("Macro Economics", 4), ("Cost Accounting for Executives", 4), ("Income Tax", 4), ("Indian Knowledge System", 2), ("Specialization-1 Course-1", 3), ("Specialization-2 Course-1", 3)], 20),
      ("Global Business & Banking Practice", [("Global Business Management", 4), ("Management Accounting", 4), ("Goods and Service Tax", 4), ("Capstone Project – I", 2), ("Specialization-1 Course-2", 3), ("Specialization-2 Course-2", 3)], 20),
      ("Business Research, Entrepreneurship & Banking Expertise", [("Business Research Methods", 4), ("Entrepreneurship and Startup Development", 4), ("Specialization-1 Course-3", 3), ("Specialization-1 Course-4", 3), ("Specialization-2 Course-3", 3), ("Specialization-2 Course-4", 3)], 20),
      ("Capstone Project & Advanced Banking Practice", [("Capstone Project – II", 5), ("Specialization-1 Course-5", 3), ("Specialization-1 Course-6", 3), ("Specialization-2 Course-5", 3), ("Specialization-2 Course-6", 3)], 17),
    ],
    eval_intro="Internal assessment carries 30% of the total marks and the semester-end examination carries 70%.",
    learn_intro="Coursework covers banking operations, corporate and investment banking, risk management and banking technology.",
    learn_cards=[("learning-bba-1.webp", "Applied banking learning", "Examine banking scenarios, customer situations and examples from financial services."),
                 ("learning-bba-2.webp", "Collaboration with faculty and peers", "Participate in live classes, discussions, mentoring and group work.")],
    tile3=("Banking-Case.svg", "Banking case studies"),
    career_intro="Graduates may pursue careers in financial services, corporate banking and banking operations.",
    roles=["Banking Operations Executive", "Relationship Executive", "Investment Banking Associate", "Financial Services Executive", "Banking Operations Professional"],
    fit=[("Aspiring banking professionals", "Develop practical skills for the banking sector."), ("Banking services aspirants", "Understand banking operations and services."), ("Investment banking aspirants", "Study the principles of investment banking."),
         ("Aspiring entrepreneurs", "Understand how banks and other financial institutions operate."), ("Commerce and business students", "Complement your business knowledge with banking."), ("Career-focused students", "Prepare for a range of roles in banking.")],
    faqs=[("Which banking courses are included?", "Management of Banks and Financial Institutions, Corporate Banking, Investment Banking, Banking Regulation and Risk Management, Banking Technology and Operations, and International Banking Operations."),
          ("When do the banking courses commence?", "The banking courses commence in Semester 3 and continue through Semesters 4, 5 and 6."),
          ("Does the BBA include projects?", "Yes. The programme includes two projects: Capstone Project – I in Semester 4 and Capstone Project – II in Semester 6.")]),
 "bca": dict(
    code="BCA", title="Bachelor of Computer Applications (BCA)", meta_title="Online BCA | REVA University Online",
    desc="An online BCA in programming, databases, web and mobile development, cloud computing and machine learning, with a major project in the final semester.",
    student="bca_reva_student.webp", student_alt="Smiling young woman holding a laptop", microsoft=True,
    duration=("36 Months", "6 Sem"), elig=("10+2", "/ Equivalent"), fee="₹1,30,000",
    about_h='Core areas of study <em>in the BCA</em>', about_img="about-bca.webp",
    about=["Advanced Programming & Development", "Gain practical knowledge", "Artificial Intelligence & Machine Learning", "Cloud Computing & Distributed Systems",
           "Database Design & Data Engineering", "Industry Ready Projects & Problem Solving"],
    curr_intro="The programme spans six semesters, from programming fundamentals to a major project, with one elective chosen from each of five groups.",
    sems=[
      ("Computing Foundations & Problem Solving", [("Communicative English", 2), ("Digital Fundamentals and Computer Architecture", 4), ("Mathematics for Computer Applications-I", 4), ("Problem Solving using C", 5), ("Indian Knowledge System", 2)], 17),
      ("Data Structures & Object-Oriented Systems", [("Data Structures using C", 5), ("Object Oriented Programming using Java", 5), ("Operating Systems", 4), ("Mathematics for Computer Applications-II", 4), ("Indian Constitution", 2)], 20),
      ("Database Systems, Networking & Software Design", [("Relational Database Management System", 4), ("Python Programming", 4), ("Computer Networks", 4), ("Elective Course-1", 4), "Practical Courses", ("Python Programming Lab", 2), ("RDBMS Lab", 2)], 20),
      ("Web Frameworks, Cloud Infrastructure & Modern Engineering", [("Cloud Computing", 4), ("Web Application Development Framework", 4), ("Software Engineering", 4), ("Design Thinking and Innovation", 2), ("Elective Course-2", 4), "Practical Courses", ("Cloud Computing Lab", 2), ("Web Application Development Framework Lab", 2)], 22),
      ("Machine Learning, Blockchain & Mobile Systems", [("Blockchain Technology", 4), ("Machine Learning", 4), ("Mobile App Development", 4), ("Entrepreneurship and Startup Ecosystem", 2), ("Elective Course-3", 4), "Practical Courses", ("Machine Learning Lab", 2)], 20),
      ("Gen AI, IoT & Intelligent Applications", [("Generative AI", 4), ("Internet of Things", 4), ("Elective Course-4", 4), ("Elective Course-5", 4), "Project", ("Major Project", 5)], 21),
    ],
    eval_intro="Internal assessment carries 30% of the total marks and the semester-end examination carries 70%.",
    learn_intro="Learn through recorded lectures, live coding sessions and guided exercises.",
    learn_cards=[("learning-bca-1.webp", "Applied coding and development", "Participate in live coding sessions, learn from industry experts and complete guided practice."),
                 ("learning-bca-2.webp", "Collaboration with faculty and peers", "Participate in coding communities, discussion forums and collaborative projects.")],
    tile3=("code-3.svg", "Coding exercises"),
    career_intro="Graduates may pursue careers in software engineering, full-stack development, cloud computing, cybersecurity, AI and data analytics.",
    roles=["Software Developer", "Full Stack Developer", "Cloud Engineer", "AI Engineer", "Cyber Security Associate"],
    fit=[("Higher secondary graduates", "Begin a career in computing."), ("Aspiring software developers", "Learn to design, develop and test software."), ("Aspiring IT professionals", "Prepare for a career in technology."),
         ("Technology enthusiasts", "Develop an interest in technology into practical skills."), ("Problem solvers", "Develop software that addresses practical problems."), ("Aspiring innovators", "Study machine learning, blockchain and generative AI.")],
    faqs=[("Who is the Online BCA designed for?", "The programme is designed for students who wish to study programming and software development, or who have an interest in technology."),
          ("Which technologies are covered?", "The programme covers programming, web technologies, databases, AI, machine learning and cloud computing. Cybersecurity is available as an elective."),
          ("Does the BCA include practical work?", "Yes. The programme includes labs, coding exercises, assignments and projects."),
          ("Can I pursue an MCA after the BCA?", "The BCA prepares graduates for postgraduate study such as the MCA. The Online MCA requires a bachelor's degree with a minimum of 50%. An admissions counsellor can confirm your eligibility."),
          ("Does the BCA cover emerging technologies?", "Yes. The courses introduce AI, cloud computing, blockchain and generative AI, and electives in cybersecurity are available.")]),
}

def sem_html(i, name, rows, total):
    body, n = [], 0
    for r in rows:
        if isinstance(r, str):
            body.append(f'<tr class="grp"><td></td><td colspan="2">{e(r)}</td></tr>')
        else:
            n += 1
            body.append(f'<tr><td>{n}</td><td>{e(r[0])}</td><td>{r[1]}</td></tr>')
    return f'''<details class="sem rv"{" open" if i == 0 else ""}>
        <summary><span class="badge-s">Semester {i+1}</span><span class="sem-t">{e(name)}</span><span class="sem-c">{total} credits</span><span class="pm"></span></summary>
        <div class="inner">
          <table class="ctable"><thead><tr><th scope="col">Sl. No</th><th scope="col">Course Title</th><th scope="col">Credits</th></tr></thead>
          <tbody>{"".join(body)}<tr class="tot"><td></td><td>Total Credits</td><td>{total}</td></tr></tbody></table>
        </div>
      </details>'''

# Nearest alternative first: the same subject at the other level, then the same level.
RELATED = {"mba": ("bba", "mca", "bca"), "bba": ("mba", "bca", "mca"),
           "mca": ("bca", "mba", "bba"), "bca": ("mca", "bba", "mba")}


def related_block(key):
    items = "".join(
        f'<li><a href="{k}.html"><b>Online {o["code"]}</b>'
        f'<span>{o["duration"][0]} · {_credits(o)} credits · {o["fee"]} total fee</span></a></li>'
        for k, o in ((k, PROGRAMMES[k]) for k in RELATED[key]))
    return f'''<section class="related">
  <div class="container"><h2>Explore other online programmes</h2><ul>{items}</ul></div>
</section>'''


def banner_portrait(img, alt):
    # A phone takes one of the smaller portraits: this is the largest thing on its first screen.
    name = img.removesuffix(".webp")
    return (f'<img src="{img}" srcset="{name}-640.webp 640w, {name}-800.webp 800w, {img} {IMG_SIZES[img][0]}w" '
            f'sizes="(max-width:900px) min(88vw,440px), min(42vw,max(292px,calc(69vh - 165px)))" alt="{alt}" fetchpriority="high">')


def admission_steps():
    return "".join(f'<div class="step rv"><div class="ic" data-n="0{n}"><img src="{icon}.svg" alt="" loading="lazy"></div><h3>{e(t)}</h3><p>{e(p)}</p></div>'
                   for n, (icon, t, p) in enumerate(sp.ADMISSION_STEPS, 1))


def programme_page(key, d):
    code = d["code"]
    certs = f'''<div class="cchip"><span class="lg"><img src="Pearson_logo.webp" alt="Pearson" loading="lazy"></span><span><small>Free Certificate</small><b>Gen AI Certificate</b><i>from Pearson</i></span></div>'''
    if d["microsoft"]:
        certs += f'''<span class="or">Or</span><div class="cchip"><span class="lg"><img src="microsoft-logo.png" alt="Microsoft" loading="lazy"></span><span><small>Free Certificate</small><b>AI Certification</b><i>from Microsoft</i></span></div>'''
    specs = ""
    if key == "mba":
        specs = '<div class="spec-strip"><div class="container"><p class="specs-h">Specializations</p><div class="specs-inline">' + "".join(
            f'<a href="#{s}">{e(n)}</a>' for s, n, _ in MBA_SPECS) + '</div></div></div>'
    chip = f'<span class="spec-chip">{e(d["spec_chip"])}</span>' if d.get("spec_chip") else ""
    full_name = d["title"].replace(f" ({code})", "")
    # main.js rewrites #specTitle when an MBA specialization is chosen.
    spec_id = ' id="specTitle"' if key == "mba" else ""
    title_html = (f'<h1>Online {code} <span{spec_id}>'
                  f'{e(full_name)}</span></h1>')
    fee_note = "With a free Gen AI certificate from Pearson" + (" or a free Microsoft AI certification" if d["microsoft"] else "")
    # The data writes alternatives as "/ Equivalent". On its own line that slash is
    # orphaned, so the page reads it out as "or equivalent".
    elig_note = d["elig"][1]
    if elig_note.startswith("/ "):
        elig_note = "or " + elig_note[2:].lower()
    elig_line = f'{d["elig"][0]} {elig_note}'.strip()
    total = sum(s[2] for s in d["sems"])
    tiles = list(LEARN_TILES); tiles[2] = d["tile3"]
    tiles_html = "".join(f'<div><i><img src="{ic}" alt="" loading="lazy"></i>{e(t)}</div>' for ic, t in tiles)
    about = "".join(f"<li>{e(x)}</li>" for x in d["about"])
    roles = "".join(f"<li>{e(r)}</li>" for r in d["roles"])
    fit = "".join(f'<div class="rv"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in d["fit"])
    faqs = faq_items(programme_faqs(d), first_open=True)
    steps_html = admission_steps()
    check = '<img src="check-red.svg" alt="" loading="lazy">'

    body = f'''<body data-prog="{code}">
{SKIP_LINK}
{chrome_top(key)}
<main id="main">
<section class="p-hero" id="top">
  <div class="container p-hero-grid">
    <div class="p-hero-first">
    <div class="bg"></div>
    <img class="knot" src="Banner-logo-gradint.webp" alt="" aria-hidden="true" loading="lazy">
    <div class="p-hero-copy">
      <p class="crumb"><a href="/">Home</a> / <a href="/#programmes">Programmes</a> / {code}</p>
      <p class="kicker">UGC-entitled degree · NAAC A+</p>
      {title_html}
      {chip}
      <p class="sub">{e(d["desc"])}</p>
      <div class="hero-ctas">
        <a href="#" class="btn btn-red js-enquire">Apply Now {ARR}</a>
        <a href="#curriculum" class="link-u">View curriculum</a>
      </div>
    </div>
    <div class="p-hero-visual">
      {banner_portrait(d["student"], d["student_alt"])}
    </div>
    </div>
    <div class="facts-bar">
      <div><small>Duration</small><b>{d["duration"][0]}<span class="sep"></span>{d["duration"][1]}</b></div>
      <div><small>Eligibility</small><b>{e(d["elig"][0])}</b>{f"<i>{e(elig_note)}</i>" if elig_note else ""}</div>
      <div><small>Total programme fee</small><b>{d["fee"]}</b><i>{fee_note}</i></div>
      <div class="adm-open"><small>Admission Open</small><b>75% Seats Filled</b><span class="sbar"><span></span></span></div>
    </div>
    <div class="p-hero-more">
      <div class="certs-row{" two" if d["microsoft"] else ""}">{certs}</div>
    </div>
  </div>
</section>
{specs}

<section class="benefits">
  <div class="container">
    <div class="rv"><p class="kicker">Programme overview</p><h2>Why choose <span style="color:var(--red)">REVA</span> Online</h2>
    <p class="lead" style="margin-top:12px">Live and recorded classes, career support, practical projects and industry insights.</p></div>
    <div class="why4">
      <div class="rv"><img src="Flexible-Learning.svg" alt="" loading="lazy"><h3>Flexible learning</h3><p>Attend live classes or access recorded lectures at any time.</p></div>
      <div class="rv"><img src="Career-Support.svg" alt="" loading="lazy"><h3>Career support</h3><p>Guidance on resume preparation, interviews and career planning.</p></div>
      <div class="rv"><img src="Expert-Faculty.svg" alt="" loading="lazy"><h3>Experienced faculty</h3><p>Instruction by experienced faculty, with contributions from industry professionals.</p></div>
      <div class="rv"><img src="Industry-Aligned-Curriculum.svg" alt="" loading="lazy"><h3>Practical projects</h3><p>Practical project work, complemented by industry insights.</p></div>
    </div>
    <div class="about-grid">
      <div class="rv">
        <p class="kicker">About the programme</p>
        <h2 class="abt">{d["about_h"].replace("<em>", '<span style="color:var(--red)">').replace("</em>", "</span>")}</h2>
        <ul class="spec-list">{about}</ul>
        <a href="#" class="btn btn-red js-enquire">Apply Now {ARR}</a>
      </div>
      <div class="about-img rv"><img src="{d["about_img"]}" alt="" loading="lazy"></div>
    </div>
  </div>
</section>

<section class="programs grid-bg" id="curriculum">
  <div class="container">
    <div class="rv"><p class="kicker">Programme structure</p><h2>Detailed semester-wise <em>curriculum</em></h2>
    <p class="lead" style="margin-top:12px">{e(d["curr_intro"])} <b style="color:var(--ink)">{total} credits in total.</b></p></div>
    <div class="curr">
      {"".join(sem_html(i, *s) for i, s in enumerate(d["sems"]))}
    </div>
  </div>
</section>

{electives_section(key, MBA_SPECS)}

<section class="journey">
  <div class="container">
    <div class="rv"><p class="kicker">Evaluation</p><h2>A structured <span style="color:var(--red)">evaluation process</span></h2>
    <p class="lead" style="margin-top:12px">{e(d["eval_intro"])}</p></div>
    <div class="eval">
      <div class="ev rv"><div class="ev-h"><small>Internal assessment</small><b>30%</b></div><div class="bar"><i style="width:30%"></i></div>
        <ul><li>{check}Assignments and assessments</li><li>{check}Case studies and research</li><li>{check}Quizzes and tests</li><li>{check}Projects and practical work</li></ul></div>
      <div class="ev dark rv"><div class="ev-h"><small>External assessment</small><b>70%</b></div><div class="bar"><i style="width:70%"></i></div>
        <h3>AI-proctored online examinations</h3><p>Semester-end examinations are conducted online and monitored by an AI proctoring system.</p></div>
    </div>
  </div>
</section>

<section class="benefits grid-bg">
  <div class="container">
    <div class="head rv" style="margin-bottom:0"><div><p class="kicker">Online learning</p><h2>A technology-enabled <span style="color:var(--red)">learning experience</span></h2>
    <p class="lead" style="margin-top:12px">{e(d["learn_intro"])}</p></div><a href="#" class="btn btn-red js-enquire">Apply Now {ARR}</a></div>
    <div class="learn2">{"".join(f'<div class="li rv"><img src="{im}" alt="" loading="lazy"><div class="b"><h3>{e(t)}</h3><p>{e(p)}</p></div></div>' for im, t, p in d["learn_cards"])}</div>
    <div class="tiles rv">{tiles_html}</div>
  </div>
</section>

<section class="faq">
  <div class="container">
    <div class="rv"><p class="kicker">Careers</p><h2>Career opportunities <em>after the {code}</em></h2></div>
    <div class="career">
      <div class="cbox rv"><h3>Career pathways <em>and roles</em></h3><p>{e(d["career_intro"])}</p><h4>Roles</h4><ul>{roles}</ul></div>
      <div class="csup">
        <div class="rv"><h3>Career support</h3><p>Guidance on resume writing, interview preparation and career planning.</p></div>
        <div class="rv"><h3>Industry exposure</h3><p>Guest lectures and webinars with industry professionals.</p></div>
      </div>
    </div>
    <div class="rv" id="eligibility"><p class="kicker">Admission criteria</p><h2>Eligibility and <span style="color:var(--red)">learner profiles</span></h2>
    <p class="lead">Eligibility: <b>{e(elig_line)}</b></p></div>
    <div class="fit">{fit}</div>
  </div>
</section>

<section class="p-steps grid-dark">
  <div class="container">
    <div class="head rv"><div><p class="kicker">Admissions</p><h2>A structured admission process <em>in six steps</em></h2></div><a href="#" class="btn btn-red js-enquire">Apply Now {ARR}</a></div>
    <div class="steps">{steps_html}</div>
  </div>
</section>

<section class="faq" id="faq">
  <div class="container faq-grid">
    <div class="rv">
      <p class="kicker">Admissions support</p>
      <h2>Frequently asked questions <em>about the {code}</em></h2>
      <p class="lead">For further information, please contact an admissions counsellor.</p>
      <a href="#" class="faq-help js-enquire"><img src="calling.svg" alt="" loading="lazy"><div><b>Talk to a counsellor</b><span>Request a free callback</span></div></a>
    </div>
    <div class="rv">{faqs}</div>
  </div>
</section>
{related_block(key)}
{cta_block()}
</main>
{footer()}'''
    desc = programme_desc(key, d)
    return head(d["meta_title"], desc, f"{key}.html", programme_jsonld(key, d, desc, body),
                image=f"og-{key}.jpg", image_alt=f"Online {code}, REVA University Online") + body


# ------------------------------------------------------------------ about, admissions, contact
def info_banner(crumb, kicker, h1, line, sub, ctas, portrait, facts):
    """The programme banner for a page that is not a programme. facts: (label, value, note), value may be HTML."""
    bar = "".join(f'<div><small>{t}</small><b>{v}</b>{f"<i>{n}</i>" if n else ""}</div>' for t, v, n in facts)
    return f'''<section class="p-hero" id="top">
  <div class="container p-hero-grid">
    <div class="p-hero-first">
    <div class="bg"></div>
    <img class="knot" src="Banner-logo-gradint.webp" alt="" aria-hidden="true" loading="lazy">
    <div class="p-hero-copy">
      <p class="crumb"><a href="/">Home</a> / {crumb}</p>
      <p class="kicker">{kicker}</p>
      <h1>{h1} <span>{line}</span></h1>
      <p class="sub">{sub}</p>
      <div class="hero-ctas">{ctas}</div>
    </div>
    <div class="p-hero-visual">
      {banner_portrait(*portrait)}
    </div>
    </div>
    <div class="facts-bar">{bar}</div>
  </div>
</section>'''


def info_page(key, kind, crumb, title, desc, sections):
    body = f'''<body data-page="{key}">
{SKIP_LINK}
{chrome_top(key)}
<main id="main">
{sections}
{cta_block()}
</main>
{footer()}'''
    url = f"{SITE}{key}.html"
    page = webpage_jsonld(url, title, desc, "og-home.jpg", breadcrumb={"@id": f"{url}#breadcrumb"},
                          about={"@id": f"{SITE}#organization"})
    page["@type"] = ["WebPage", kind] if kind else "WebPage"
    faq = faq_jsonld(url, body) if 'id="faq"' in sections else None
    graph = _graph(page, breadcrumb_jsonld(url, [("Home", SITE), (crumb, None)]), faq)
    return head(title, desc, f"{key}.html", graph) + body


def faq_section(kicker, heading, pairs):
    return f'''<section class="faq" id="faq">
  <div class="container faq-grid">
    <div class="rv">
      <p class="kicker">{kicker}</p>
      <h2>{heading}</h2>
      <p class="lead">For further information, please contact an admissions counsellor.</p>
      <a href="#" class="faq-help js-enquire"><img src="calling.svg" alt="" loading="lazy"><div><b>Talk to a counsellor</b><span>Request a free callback</span></div></a>
    </div>
    <div class="rv">{faq_items(pairs, first_open=True)}</div>
  </div>
</section>'''


def recognition_logos():
    """The logo strip exactly as the home page has it, so the two cannot differ."""
    strip = re.search(r'<!-- =+ ACCREDITATION =+ -->\n(.*?)\n\n<!--', (ROOT / "home.html").read_text(), re.S)
    if not strip:
        raise SystemExit("home.html has no accreditation strip")
    return strip.group(1)


def about_page():
    mission = "".join(f"<li><h3>{e(t)}</h3><p>{e(p)}</p></li>" for t, p in sp.MISSION)
    strengths = "".join(f'<div class="rv"><img src="{ic}" alt="" loading="lazy"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for ic, t, p in sp.STRENGTHS)
    learning = "".join(f'<div class="rv"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in sp.LEARNING)
    marks = "".join(f'<div class="cert rv"><b class="mark">{m}</b><h3>{e(t)}</h3><p>{e(p)}</p></div>' for m, t, p in sp.RECOGNITION)
    leaders = "".join(f'''
      <figure class="leader rv">
        <img src="{x["img"]}" alt="{e(x["name"])}" loading="lazy">
        <div><blockquote><p>“{e(x["quote"])}”</p></blockquote>
        <figcaption><b>{e(x["name"])}</b><span>{e(x["role"])}</span></figcaption></div>
      </figure>''' for x in sp.LEADERS)
    banner = info_banner(
        "About Us", "About REVA University Online", "About REVA Online", "Online degrees from REVA University",
        "Flexible, UGC-entitled programmes for learners and working professionals.",
        f'<a href="/#programmes" class="btn btn-red">Explore programmes {ARR}</a><a href="#vision" class="link-u">Vision and mission</a>',
        ("REVA-University-student.webp", "Smiling graduate in a cap and gown holding a degree scroll"),
        [("Established", "2012", ""), ("NAAC grade", "A+", ""), ("Recognition", "UGC-entitled degrees", ""), ("Programmes", "MBA, MCA, BBA, BCA", "")])
    return info_page("about", "AboutPage", "About Us", "About REVA University Online | Vision, Mission and Leadership",
        "REVA University Online offers UGC-entitled degrees from REVA University, Bangalore, graded A+ by NAAC. "
        "Read about its vision, mission and leadership.",
        f'''{banner}

<section class="benefits">
  <div class="container about-grid">
    <div class="rv">
      <p class="kicker">About REVA</p>
      <h2>A legacy of academic excellence, <em>delivered online</em></h2>
      <p class="lead">REVA University was established under the leadership of Dr. P. Shyama Raju to make quality, industry-relevant education accessible to all. The REVA Centre for Distance and Online Education (CDOE) extends the university’s academic programmes to learners worldwide through flexible, technology-driven education.</p>
      <p class="lead">The university is entitled by UGC, approved by AICTE and accredited with an A+ grade by NAAC. It is recognised for education, innovation, research and student development, and has 16,000+ students on campus.</p>
    </div>
    <div class="about-img rv"><img src="REVA_about_new.webp" alt="REVA University campus in Bangalore" loading="lazy"></div>
  </div>
</section>

<section class="journey" id="vision">
  <div class="container">
    <div class="rv"><p class="kicker">Vision and mission</p><h2>Shaping the future of <em>online education</em></h2></div>
    <div class="vm">
      <div class="vm-v rv">
        <div><h3>Vision</h3><p>{e(sp.VISION)}</p></div>
        <div><h3>Learning philosophy</h3><p>{e(sp.PHILOSOPHY)}</p></div>
      </div>
      <div class="vm-m rv"><p class="vm-t">Mission</p><ul>{mission}</ul></div>
    </div>
  </div>
</section>

<section class="benefits" id="learning">
  <div class="container">
    <div class="rv"><p class="kicker">Learning experience</p><h2>A structured and flexible <em>learning environment</em></h2>
    <p class="lead lead-gap">Live classes, faculty mentorship and peer learning support each stage of the programme.</p></div>
    <div class="why4 why3">{strengths}</div>
    <div class="fit">{learning}</div>
  </div>
</section>

<section class="certs grid-dark" id="recognition">
  <div class="container">
    <div class="rv"><p class="kicker">Recognition and accreditation</p><h2>Recognised by India’s <em>higher education bodies</em></h2>
    <p class="lead">Each online programme reflects REVA University’s commitment to academic quality, credibility and learner success.</p></div>
    <div class="cert-grid">{marks}</div>
  </div>
</section>

{recognition_logos()}

<section class="programs" id="leadership">
  <div class="container">
    <div class="rv"><p class="kicker">Leadership</p><h2>Guided by experienced <em>academic leadership</em></h2></div>
    <div class="leaders">{leaders}
    </div>
  </div>
</section>''')


def admissions_page():
    def card(key, d):
        name = d["title"].replace(f' ({d["code"]})', "")
        rows = "".join(f"<div><dt>{t}</dt><dd>{e(v)}</dd></div>" for t, v in (
            ("Eligibility", " ".join(x for x in d["elig"] if x)), ("Duration", d["duration"][0]),
            ("Credits", str(_credits(d))), ("Total programme fee", d["fee"])))
        return (f'<article class="fee-card rv"><h3>Online {d["code"]}</h3><p>{e(name)}</p><dl>{rows}</dl>'
                f'<a href="{key}.html" class="btn btn-line" aria-label="Explore programme: {d["code"]}">Explore programme</a></article>')
    cards = "".join(card(k, PROGRAMMES[k]) for k in ("mba", "mca", "bba", "bca"))
    docs = "".join(f'<div class="rv"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in sp.DOCUMENTS)
    payment = "".join(f'<div class="tri-c rv"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in sp.PAYMENT)
    banner = info_banner(
        "Admissions", "Admissions open", "Admissions", "Online MBA, MCA, BBA and BCA programmes",
        "A guided online admission process for working professionals and fresh graduates.",
        f'<a href="#" class="btn btn-red js-enquire">Apply Now {ARR}</a><a href="#process" class="link-u">View admission process</a>',
        ("mba_reva_student.webp", "Smiling man in a navy suit holding a laptop"),
        [("Intakes", "January and August", "Two intakes each year"), ("Application", "Fully online", "Takes about 10 minutes"),
         ("Admission basis", "Merit-based", "Most programmes do not require an entrance examination"),
         ("Mode of learning", "Online", "Live weekend classes and on-demand lectures")])
    return info_page("admissions", None, "Admissions", "Admissions: Eligibility, Fees and Process | REVA University Online",
        "Admission to the online MBA, MCA, BBA and BCA of REVA University: eligibility, total fees, "
        "required documents, payment options and the six-step process.",
        f'''{banner}

<section class="programs" id="programme-fees">
  <div class="container">
    <div class="head rv"><div><p class="kicker">Eligibility and fees</p><h2>Programme eligibility <em>and total fees</em></h2>
    <p class="lead">Admission is open to working professionals and fresh graduates across India. The fee stated is the total for all semesters.</p></div></div>
    <div class="fee-cards">{cards}</div>
  </div>
</section>

<section class="p-steps grid-dark" id="process">
  <div class="container">
    <div class="head rv"><div><p class="kicker">Admission process</p><h2>From enquiry to enrolment <em>in six steps</em></h2></div><a href="#" class="btn btn-red js-enquire">Apply Now {ARR}</a></div>
    <div class="steps">{admission_steps()}</div>
  </div>
</section>

<section class="benefits" id="documents">
  <div class="container">
    <div class="rv"><p class="kicker">Required documents</p><h2>Documents for <em>your application</em></h2>
    <p class="lead lead-gap">Documents are uploaded online as soft copies in PDF or JPG format, each under 5 MB.</p></div>
    <div class="fit fit4">{docs}</div>
  </div>
</section>

<section class="journey" id="payment">
  <div class="container">
    <div class="rv"><p class="kicker">Financial assistance</p><h2>Flexible <em>payment options</em></h2>
    <p class="lead lead-gap">The university works with eight financing partners and offers several payment structures.</p></div>
    <div class="tri">{payment}</div>
  </div>
</section>

{faq_section("Admissions support", "Frequently asked questions <em>about admissions</em>", sp.ADMISSIONS_FAQS)}''')


def contact_page():
    banner = info_banner(
        "Contact Us", "Admissions support", "Contact Us", "Connect with the admissions team",
        "The admissions team is available to assist with programmes, eligibility, fees and the application process.",
        f'<a href="#" class="btn btn-red js-enquire">Request a callback {ARR}</a><a href="tel:+918951960141" class="link-u">Call now</a>',
        ("bca_reva_student.webp", "Smiling young woman holding a laptop"),
        [("Phone", '<a href="tel:+918951960141">+91 89519 60141</a>', ""),
         ("Counselling", "Free of charge", ""),
         ("Email", '<a href="mailto:admissions@revaonline.in">admissions@revaonline.in</a>', ""),
         ("Response time", "Within 24 hours", "")])
    return info_page("contact", "ContactPage", "Contact Us", "Contact REVA University Online | Admissions Support",
        "Contact REVA University Online admissions by phone, email or WhatsApp, request a callback from a "
        "counsellor, or visit the campus in Yelahanka, Bangalore.",
        f'''{banner}

<section class="benefits" id="campus">
  <div class="container about-grid">
    <div class="rv">
      <p class="kicker">Campus address</p>
      <h2>REVA University, <em>Bangalore</em></h2>
      <address class="reach">
        <div><img src="location.svg" alt="" loading="lazy"><p><b>Address</b>Rukmini Knowledge Park, Kattigenahalli, Yelahanka, Bangalore, Karnataka, India, 560&nbsp;064<br><a href="{sp.MAP_URL}" target="_blank" rel="noopener">Open in Maps{NEW_TAB}</a></p></div>
        <div><img src="calling.svg" alt="" loading="lazy"><p><b>Phone and WhatsApp</b><a href="tel:+918951960141">+91 89519 60141</a><br><a href="https://wa.me/918951960141" target="_blank" rel="noopener">Message on WhatsApp{NEW_TAB}</a></p></div>
        <div><img src="mail.svg" alt="" loading="lazy"><p><b>Email</b><a href="mailto:admissions@revaonline.in">admissions@revaonline.in</a></p></div>
      </address>
    </div>
    <div class="about-img rv"><img src="REVA_about_new.webp" alt="REVA University campus in Bangalore" loading="lazy"></div>
  </div>
  <div class="container">
    <div class="counsel rv">
      <div><small>Enquiry form</small><h3>Request a call from an admissions counsellor</h3></div>
      <a href="#" class="btn btn-red js-enquire">Open enquiry form {ARR}</a>
    </div>
  </div>
</section>

{faq_section("Help and FAQs", "Frequently asked <em>questions</em>", sp.CONTACT_FAQS)}''')


INFO_PAGES = {"about": about_page, "admissions": admissions_page, "contact": contact_page}


def inject_card_eligibility(body):
    """Put each programme's eligibility on its homepage card, taken from PROGRAMMES.

    These were hand-written once and MBA and MCA ended up swapped, which is a
    factual error about who may apply. Generating them from the same dict the
    programme pages use removes that failure mode entirely.
    """
    for key, d in PROGRAMMES.items():
        crit = " ".join(x for x in d["elig"] if x).strip()
        if not crit:
            continue
        marker = f'href="{key}.html" class="btn btn-line btn-sm"'
        i = body.find(marker)
        if i == -1:
            continue                      # MBA is the featured card, handled below
        m = body.rfind('<div class="meta">', 0, i)
        if m == -1:
            continue
        close = body.find('</div>', m) + len('</div>')
        body = body[:close] + f'\n          <p class="card-elig">Eligibility: {e(crit)}</p>' + body[close:]

    # The MBA featured card uses a different markup block.
    mba = PROGRAMMES.get("mba")
    if mba:
        crit = " ".join(x for x in mba["elig"] if x).strip()
        anchor = '<div><small>Credits</small><b>96 credits</b></div>\n'
        if crit and anchor in body:
            body = body.replace(
                anchor,
                anchor + f'          <div><small>Eligibility</small><b>{e(crit)}</b></div>\n', 1)
    return body


def home_page():
    body = (ROOT / "home.html").read_text()
    body = inject_card_eligibility(body)
    # CTA + footer come from templates
    i = body.find('<!-- ============ CTA ============ -->')
    if i != -1:
        body = body[:i]
    marker = "<!-- generated FAQs: home_faqs() in build.py -->"
    if marker not in body:
        raise SystemExit(f"home.html is missing the marker {marker}")
    body = body.replace(marker, faq_items(home_faqs()), 1)
    title = "Online MBA, MCA, BBA & BCA | REVA University Online"
    desc = " ".join(f"{names}: total fee {fee}, {m.lower()}, {cr} credits."
                    for names, (fee, m, cr) in _grouped(lambda d: (d["fee"], d["duration"][0], _credits(d))))
    desc += " UGC-entitled, REVA University."
    return (head(title, desc, "", home_jsonld(title, desc, body))
            + "<body>\n" + SKIP_LINK + "\n" + chrome_top()
            + '\n<main id="main">\n' + body + cta_block() + "\n</main>\n" + footer())


# ---------------------------------------------------------------------------
# PUBLIC LAUNCH SWITCH
#
# The university has NOT yet approved this site for public release. While this
# is False, robots.txt disallows everything so an unapproved site cannot be
# indexed, and the production domains are detached from the Vercel project.
#
# To go live you must do BOTH of these, in this order:
#   1. Set APPROVED_FOR_PUBLIC = True, rebuild, and deploy
#   2. Re-attach the domains -- see docs/runbooks/production-takedown.md
#
# Flipping this flag alone does not make the site reachable. Re-attaching the
# domains without flipping it leaves the site live but deindexed.
# ---------------------------------------------------------------------------
APPROVED_FOR_PUBLIC = False

# Bump when the consent wording changes, so stored consent can be traced to the
# exact text the student agreed to rather than to whatever the site says today.
CONSENT_VERSION = "2026-12-29.1"

# ---------------------------------------------------------------------------
# ANALYTICS
#
# Set GA4_MEASUREMENT_ID to the property's G-XXXXXXXXXX id. While it is empty no
# analytics script is emitted at all, so the site ships clean and nothing is
# loaded without a deliberate decision.
#
# SEARCH_CONSOLE_TOKEN holds the google-site-verification value, used only if
# Search Console verification by meta tag is chosen over the DNS TXT method.
#
# Both are deliberately left empty here. Creating the GA4 property and the
# Search Console property requires access to the Google account that owns them,
# which this environment does not have. Everything downstream of the id -- the
# snippet, the funnel events, the documentation -- is built and waiting.
# ---------------------------------------------------------------------------
GA4_MEASUREMENT_ID = ""
SEARCH_CONSOLE_TOKEN = ""


def robots_txt():
    if not APPROVED_FOR_PUBLIC:
        return (
            "# Site pending university approval. Not for public release.\n"
            "User-agent: *\n"
            "Disallow: /\n"
        )
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {SITE}sitemap.xml\n"
    )


def sitemap_xml():
    # Generated from PROGRAMMES and INFO_PAGES so a new page cannot be forgotten here.
    # No <lastmod>: it is optional, and stamping today's date on every build
    # would assert the pages changed when they did not. A false freshness
    # signal is worse than no signal.
    urls = [("", "1.0")] + [(f"{k}.html", "0.8") for k in (*PROGRAMMES, *INFO_PAGES)]
    entries = "\n".join(
        f"  <url>\n"
        f"    <loc>{SITE}{path}</loc>\n"
        f"    <priority>{pri}</priority>\n"
        f"  </url>"
        for path, pri in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def not_found_page():
    body = """
<main id="main">
  <section class="nf">
    <div class="container">
      <h1>Page not found</h1>
      <p class="lead">The page you requested is unavailable. The link may be outdated or the address may be incorrect. Our programmes are listed below.</p>
      <div class="nf-btns">
        <a href="/" class="btn btn-red">Return to the homepage {ARR}</a>
        <a href="#" class="btn btn-line js-enquire">Talk to a counsellor</a>
      </div>
      <h2>Our programmes</h2>
      <ul class="nf-list">
          {links}
      </ul>
    </div>
  </section>
</main>
"""
    links = "\n          ".join(
        f'<li><a href="/{k}.html"><b>Online {v["code"]}</b><span>{e(v["title"].replace(f" ({v['code']})", ""))}</span></a></li>'
        for k, v in PROGRAMMES.items()
    )
    body = body.replace("{ARR}", ARR).replace("{links}", links)
    page = (head("Page not found | REVA University Online",
                 "The page you are looking for does not exist. Explore REVA University Online "
                 "programmes in business and computing.",
                 "404.html", _graph(), noindex=True)
            + "<body>\n" + SKIP_LINK + "\n" + chrome_top() + body + footer())
    # Served at whatever address was mistyped, so /a/b would look for /a/style.css.
    # Root-absolute paths work at any depth. <base> would break the skip link.
    return re.sub(r'\b(href|src|data-img)="(?![/#]|[a-z]+:)([^"]+)"', r'\1="/\2"', page)


def holding_page():
    """Minimal page served on every path while awaiting university approval.

    Deliberately says nothing about programmes, fees or recognition: an
    unapproved site should not make claims, and this is reachable by anyone who
    types the domain.
    """
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex, nofollow">
<title>REVA University Online</title>
<style>
  :root{color-scheme:light}
  body{margin:0;min-height:100dvh;display:grid;place-items:center;
       font:400 16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;
       background:#F7F5F3;color:#121212;padding:24px}
  main{max-width:420px;text-align:center}
  h1{font-size:19px;font-weight:600;margin:0 0 10px;letter-spacing:-.01em}
  p{margin:0;color:#6B6B6B;font-size:15px}
</style>
</head>
<body>
<main>
  <h1>REVA University Online</h1>
  <p>This site is not yet available.</p>
</main>
</body>
</html>
"""


def vercel_config():
    """Route configuration.

    While APPROVED_FOR_PUBLIC is False, every path is served the holding page,
    so no part of the site is reachable even by direct URL. `routes` is used
    rather than `rewrites` because routes are evaluated before the filesystem;
    a rewrite would be bypassed by the static files it is meant to mask.

    Only robots.txt bypasses the mask. POST /api/lead must never reach
    the function while held, even from a previously loaded page.
    """
    import json as _json
    if APPROVED_FOR_PUBLIC:
        # Return None so the caller deletes vercel.json entirely. There was no
        # vercel.json before the takedown, so emitting one with cleanUrls or
        # trailingSlash settings would change URL canonicalisation against what
        # search engines have already crawled. Going live must restore the exact
        # prior behaviour, not an approximation of it.
        return None
    cfg = {
        "routes": [
            {"src": r"^/robots\.txt$", "dest": "/robots.txt"},
            {"src": "/(.*)", "dest": "/holding.html"},
        ]
    }
    return _json.dumps(cfg, indent=2) + "\n"


# ------------------------------------------------------------------ image sizes
# Intrinsic size of every image used in an <img>. Kept here, not read from the
# files, so the build gives the same bytes with or without the images present.
# When the image is present the build checks it against this table.
IMG_SIZES = {
    "about-bba.webp": (1482, 972),
    "about-bca.webp": (1482, 972),
    "about-mba.webp": (1482, 972),
    "about-mca.webp": (1482, 972),
    "AI_Digital_Skills_icon.png": (22, 22),
    "Banking-Case.svg": (20, 24),
    "Banner-logo-gradint.webp": (655, 664),
    "bba_reva_student.webp": (1034, 1500),
    "bca_reva_student.webp": (1023, 1500),
    "Business_Professional_Skills_icon.png": (22, 20),
    "calling.svg": (20, 20),
    "Career-Support.svg": (38, 38),
    "Career_Industry_Readiness_icon.png": (22, 22),
    "CCS.svg": (158, 74),
    "Certiport.svg": (160, 74),
    "chancellor-shyama-raju.webp": (330, 330),
    "check-red.svg": (20, 20),
    "clock.svg": (24, 24),
    "code-3.svg": (27, 20),
    "Counselling.svg": (27, 27),
    "csb.svg": (117, 74),
    "Enrolment.svg": (28, 28),
    "ESB.svg": (107, 74),
    "Expert-Faculty.svg": (38, 38),
    "facebook.svg": (12, 19),
    "Fee-Payment.svg": (28, 26),
    "Flexible-Learning.svg": (38, 38),
    "footerApplication.webp": (1500, 1202),
    "global-ler.svg": (27, 27),
    "Industry-Aligned-Curriculum.svg": (29, 34),
    "instagram.svg": (15, 15),
    "IT_Specialist_Photoroom.svg": (160, 74),
    "Learn-1.svg": (21, 13),
    "Learn-2.svg": (23, 21),
    "Learn-4.svg": (21, 17),
    "Learn-5.svg": (23, 20),
    "Learn-6.svg": (19, 18),
    "Learn-7.svg": (20, 25),
    "bba-home.webp": (1200, 600),
    "bca-home.webp": (1200, 600),
    "mba-home.webp": (1500, 1215),
    "learning-bba-1.webp": (1500, 923),
    "learning-bba-2.webp": (1500, 1086),
    "learning-bca-1.webp": (1500, 923),
    "learning-bca-2.webp": (1500, 1086),
    "learning-mba-1.webp": (1500, 923),
    "learning-mba-2.webp": (1500, 1086),
    "learning-mca-1.webp": (1500, 923),
    "learning-mca-2.webp": (1500, 1086),
    "linkden.svg": (16, 15),
    "location.svg": (20, 20),
    "mail.svg": (20, 20),
    "mba_reva_student.webp": (1040, 1500),
    "mca_reva_student.webp": (965, 1500),
    "medal.svg": (18, 26),
    "mentorship2.svg": (27, 22),
    "microsoft-logo.png": (240, 78),
    "Microsoft.svg": (158, 74),
    "Pearson.svg": (158, 74),
    "Pearson_logo.webp": (240, 78),
    "PMI.svg": (160, 74),
    "PrimeSol.svg": (160, 74),
    "registrar-dhanamjaya.webp": (104, 128),
    "Registration.svg": (26, 27),
    "reva-certificates11.webp": (235, 186),
    "reva-certificates12.webp": (384, 260),
    "reva-certificates13.webp": (608, 260),
    "reva-certificates14.webp": (690, 195),
    "reva-certificates15.webp": (396, 260),
    "reva-certificates16.webp": (474, 195),
    "reva-certificates17.webp": (748, 260),
    "reva-certificates19.webp": (368, 260),
    "reva-certificates20.webp": (920, 260),
    "reva-certificates8.svg": (68, 70),
    "reva-logo-white.svg": (234, 57),
    "Reva-logo.svg": (287, 37),
    "REVA-University-student.webp": (1058, 1500),
    "REVA_about_new.webp": (1500, 684),
    "Upload.svg": (23, 28),
    "Verification.svg": (23, 28),
    "youtube.svg": (19, 15),
}


def image_size(name):
    """Intrinsic (width, height) of a PNG, WebP or SVG in the site root."""
    data = (ROOT / name).read_bytes()
    if data[:4] == b"\x89PNG":
        return struct.unpack(">II", data[16:24])
    if data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return tuple(int.from_bytes(data[i:i + 3], "little") + 1 for i in (24, 27))
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1
        return tuple(n & 0x3FFF for n in struct.unpack("<HH", data[26:30]))
    svg = re.search(rb'<svg[^>]*? width="(\d+)" height="(\d+)"', data)
    if svg:
        return int(svg[1]), int(svg[2])
    raise ValueError(f"cannot read the size of {name}")


def with_image_sizes(page):
    """Give every <img> its width and height so the browser can reserve space."""
    def add(match):
        tag = match[0]
        if " width=" in tag:
            return tag
        name = re.search(r' src="/?([^"]+)"', tag)[1]
        size = IMG_SIZES.get(name)
        if (ROOT / name).exists() and image_size(name) != size:
            raise SystemExit(f'IMG_SIZES in build.py needs "{name}": {image_size(name)},')
        if size is None:
            raise SystemExit(f"IMG_SIZES in build.py has no entry for {name}")
        return f'{tag[:-1]} width="{size[0]}" height="{size[1]}">'
    return re.sub(r"<img [^>]*>", add, page)


# Official programme totals, and any semester where the official page itself
# prints a total its own rows do not reach: {("mba", 3): "reason and source URL"}.
# None is known. Do not add one to get a build through; compare the course list
# with online.reva.edu.in first, because the usual cause is a wrong row here.
PROGRAMME_CREDITS = {"mba": 96, "mca": 96, "bba": 120, "bca": 120}
CREDIT_EXCEPTIONS = {}


def check_credits():
    """Stop the build if a semester's rows do not add up to its printed total."""
    errors = []
    for key, d in PROGRAMMES.items():
        for n, (_, rows, total) in enumerate(d["sems"], 1):
            got = sum(r[1] for r in rows if not isinstance(r, str))
            if got != total and (key, n) not in CREDIT_EXCEPTIONS:
                errors.append(f"{key} semester {n}: courses add up to {got}, total says {total}")
        got = sum(s[2] for s in d["sems"])
        if got != PROGRAMME_CREDITS.get(key):
            errors.append(f"{key}: semesters add up to {got}, programme is {PROGRAMME_CREDITS.get(key)}")
    if errors:
        raise SystemExit("credit totals do not match:\n  " + "\n  ".join(errors))


if __name__ == "__main__":
    check_credits()
    (ROOT / "index.html").write_text(with_image_sizes(home_page()))
    for k, d in PROGRAMMES.items():
        (ROOT / f"{k}.html").write_text(with_image_sizes(programme_page(k, d)))
    for k, page in INFO_PAGES.items():
        (ROOT / f"{k}.html").write_text(with_image_sizes(page()))
    (ROOT / "robots.txt").write_text(robots_txt())
    (ROOT / "sitemap.xml").write_text(sitemap_xml())
    (ROOT / "404.html").write_text(with_image_sizes(not_found_page()))
    (ROOT / "holding.html").write_text(holding_page())
    _vc = vercel_config()
    if _vc is None:
        (ROOT / "vercel.json").unlink(missing_ok=True)
    else:
        (ROOT / "vercel.json").write_text(_vc)
    state = "PUBLIC" if APPROVED_FOR_PUBLIC else "HOLDING (not publicly visible)"
    print("built:", "index.html", *[f"{k}.html" for k in (*PROGRAMMES, *INFO_PAGES)],
          "404.html", "robots.txt", "sitemap.xml", "holding.html", "vercel.json")
    print("state:", state)
