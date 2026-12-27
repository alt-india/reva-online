#!/usr/bin/env python3
"""Builds index.html, mba.html, mca.html, bba.html and bca.html.

Shared pieces (side tabs, mega menu, footer, enquiry form) live here once.
Home page body: home.html. Programme content: PROGRAMMES below.
Run:  python3 build.py
"""
import json
import re
import struct
from html import escape as e
from pathlib import Path
from electives import electives_section

ROOT = Path(__file__).parent
SITE = "https://onlinereva.in/"
ARR = '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
PLUS = '<span class="plus"><svg viewBox="0 0 12 12" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><path d="M6 1v10M1 6h10"/></svg></span>'

MBA_SPECS = [
    ("finance-business-analytics", "Finance & Business Analytics", "MBA-Finance-and-Business-Analytics.webp",
     "Develop expertise in financial decision-making and data-driven business strategy through a flexible online MBA."),
    ("finance-human-resource", "Finance & Human Resource", "MBA-Finance-and-HR.webp",
     "An industry-focused MBA designed for careers in finance, HR, and business management."),
    ("finance-international-business", "Finance & International Business", "MBA-Finance-and-International-Business.webp",
     "Prepare for leadership roles with advanced knowledge in finance and international business."),
    ("finance-marketing", "Finance & Marketing", "MBA-Finance-and-Marketing.webp",
     "Master financial decision-making and brand growth in a competitive business environment."),
    ("finance-operations-management", "Finance & Operations Management", "MBA-Finance-and-Operations-Management.webp",
     "Optimize business growth through expertise in finance, operations, and strategy."),
    ("hr-marketing", "Human Resource & Marketing", "MBA-HR-and-Marketing.webp",
     "Drive organizational and brand growth through expertise in HR and marketing."),
]

# ------------------------------------------------------------------ structured data
# Built with json.dumps rather than string templates: the head block is an
# f-string and JSON is almost entirely braces, so templating it by hand would be
# a brace-escaping accident waiting to happen.
#
# Only facts carried by online.reva.edu.in appear here. Deliberately absent:
# aggregateRating, review, award and any outcome figure. Schema that asserts
# something nobody can point to is worse than no schema.

UNIVERSITY = {
    "@type": "CollegeOrUniversity",
    "name": "REVA University",
    "url": "https://www.reva.edu.in/",
    "address": {
        "@type": "PostalAddress",
        "addressLocality": "Bengaluru",
        "addressRegion": "Karnataka",
        "addressCountry": "IN",
    },
}


def _months(duration):
    """'24 Months' -> 'P24M' (ISO 8601 duration)."""
    digits = "".join(c for c in duration if c.isdigit())
    return f"P{digits}M" if digits else None


def _rupees(fee):
    """'Rs 1,40,000' -> '140000'."""
    return "".join(c for c in fee if c.isdigit()) or None


def programme_jsonld(key, d):
    data = {
        "@context": "https://schema.org",
        "@type": "EducationalOccupationalProgram",
        "name": f"Online {d['code']}",
        "educationalCredentialAwarded": d["title"],
        "educationalProgramMode": "online",
        "provider": UNIVERSITY,
        "url": f"{SITE}{key}.html",
    }
    months = _months(d["duration"][0])
    if months:
        data["timeToComplete"] = months
    prereq = " ".join(x for x in d["elig"] if x).strip()
    if prereq:
        data["programPrerequisites"] = prereq
    price = _rupees(d["fee"])
    if price:
        data["offers"] = {
            "@type": "Offer",
            "price": price,
            "priceCurrency": "INR",
            "category": "Total programme fee",
            "url": f"{SITE}{key}.html",
        }
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def home_jsonld():
    data = dict(UNIVERSITY)
    data["@context"] = "https://schema.org"
    data["name"] = "REVA University Online"
    data["url"] = SITE
    data["parentOrganization"] = {"@type": "CollegeOrUniversity", "name": "REVA University"}
    data["sameAs"] = [
        "https://www.facebook.com/REVAUniversityofficial/",
        "https://www.instagram.com/revauniversity_online",
        "https://www.linkedin.com/in/reva-online-1426b1448",
    ]
    data["hasOfferCatalog"] = {
        "@type": "OfferCatalog",
        "name": "Online degree programmes",
        "itemListElement": [
            {"@type": "EducationalOccupationalProgram", "name": f"Online {v['code']}", "url": f"{SITE}{k}.html"}
            for k, v in PROGRAMMES.items()
        ],
    }
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


# ------------------------------------------------------------------ head / chrome
def head(title, desc, canonical, jsonld=None):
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
<link rel="canonical" href="{SITE}{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="REVA University Online">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{canonical}">
<meta property="og:image" content="{SITE}REVA-University-student.webp">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}REVA-University-student.webp">
<meta name="theme-color" content="#121212">
<link rel="icon" href="reva-fab-icon.png">
<link rel="preload" href="/plus-jakarta-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
<script>window.CONSENT_VERSION="{CONSENT_VERSION}";</script>
{verify}{analytics}
{sd}
</head>
'''

def mega_menu():
    pg = ['<a href="mca.html" data-img="MCA2.webp" data-meta="MCA · 2 Years · Online" '
          'data-title="Master of Computer Applications" '
          'data-desc="An AICTE-approved MCA programme designed for careers in software, AI, and technology.">MCA</a>']
    for slug, name, img, desc in MBA_SPECS:
        pg.append(f'<a href="mba.html#{slug}" data-img="{img}" data-meta="MBA · 2 Years · Online" '
                  f'data-title="MBA – {e(name)}" data-desc="{e(desc)}"><span>MBA</span>{e(name)}</a>')
    ug = ['<a href="bca.html" data-img="Bachelor-of-Computer-Applications.webp" data-meta="BCA · 3 Years · Online" '
          'data-title="Bachelor of Computer Applications" '
          'data-desc="Build programming and software development skills through a flexible online BCA programme.">BCA</a>',
          '<a href="bba.html" data-img="BBA-Finance-and-Banking.webp" data-meta="BBA · 3 Years · Online" '
          'data-title="BBA – Finance &amp; Banking" '
          'data-desc="Develop skills in finance, banking, and financial management for future careers."><span>BBA</span>Finance and Banking</a>']

    def simple(panel, links, img, title, desc, cta_href="#", cta="Know More", cta_cls=""):
        def link(t, h):
            if h == "#enquire": return f'<a href="#" class="js-enquire">{t}</a>'
            if h.startswith("R/"): return f'<a href="https://online.reva.edu.in/{h[2:]}" target="_blank" rel="noopener">{t}</a>'
            return f'<a href="{h}">{t}</a>'
        ls = "\n".join(link(t, h) for t, h in links)
        return f'''
      <div class="panel simple" data-panel="{panel}">
        <div class="links">{ls}</div>
        <div class="preview">
          <div class="pimg"><img src="{img}" alt="" loading="lazy"></div>
          <div><p class="ptitle">{title}</p><p>{desc}</p><a href="{cta_href}" class="btn btn-red {cta_cls}">{cta} {ARR}</a></div>
        </div>
      </div>'''

    return f'''
<div class="mega" id="mega" aria-hidden="true">
  <div class="container">
    <div class="mega-top">
      <a href="index.html"><img src="Reva-logo.svg" alt="REVA University Online" loading="lazy"></a>
      <button class="mega-close" id="megaClose">Close <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M2 2l12 12M14 2L2 14"/></svg></button>
    </div>
    <div class="mega-grid">
      <div class="mega-nav">
        <p class="mega-col-h">Navigate</p>
        <button data-panel="programmes"><b>Programmes</b><small>Explore PG &amp; UG ↗</small></button>
        <button data-panel="admissions"><b>Admissions</b><small>Apply now</small></button>
        <button data-panel="about"><b>About</b><small>Who we are</small></button>
        <button data-panel="student"><b>Student Corner</b><small>Services &amp; LMS</small></button>
        <button data-panel="resources"><b>Resources</b><small>Blogs &amp; Guides</small></button>
        <button data-panel="contact"><b>Support</b><small>Help &amp; Contact</small></button>
      </div>
      <div>
        <div class="panel" data-panel="programmes">
          <div class="levels">
            <p class="mega-col-h" style="margin-left:0">Browse by Level</p>
            <button class="on" data-level="pg"><b>Postgraduate</b><small>Programmes</small></button>
            <button data-level="ug"><b>Undergraduate</b><small>Programmes</small></button>
          </div>
          <div class="avail">
            <p class="mega-col-h" style="margin-left:0">Available</p>
            <div class="list on" data-level="pg">{"".join(pg)}</div>
            <div class="list" data-level="ug">{"".join(ug)}</div>
          </div>
          <div class="preview" id="pPreview">
            <div class="pimg"><img src="MCA2.webp" alt="" loading="lazy"></div>
            <div><div class="pmeta"></div><p class="ptitle"></p><p></p><a href="mca.html" class="btn btn-red">Explore Program</a></div>
          </div>
        </div>
        {simple("admissions", [("Begin Your Admission", "#enquire"), ("Admission Process", "index.html#admissions"), ("Eligibility", "index.html#programmes")],
                "admission-featured.webp", "Admissions, explained plainly.", "Transparent eligibility, a simple process, and counsellors who answer the question you actually asked.", "#", "Begin Application", "js-enquire")}
        {simple("about", [("Discover REVA Online", "index.html#why"), ("Why REVA Online", "index.html#why"), ("Recognition &amp; Accreditation", "index.html#top"), ("AI Certifications", "index.html#certifications")],
                "REVA_about_new.webp", "A modern online university.", "Built for learners who want flexibility without compromising on academic depth.", "index.html#why", "Know More")}
        {simple("student", [("Academic Calendar", "R/academic-calendar"), ("LMS Access", "R/student-corner"), ("Examinations", "R/examinations"), ("Grievance Redressal", "R/grievance-redressal"), ("Referral Policy", "R/explore-referal-policy")],
                "student-corner-featured.webp", "All your tools in one place.", "Stay informed with academic schedules, student services, and the dates and services you need during the programme.", "#", "Talk to a counsellor", "js-enquire")}
        {simple("resources", [("Blogs", "R/blog"), ("News", "R/news"), ("Mandatory Disclosures", "R/mandatory-disclosures"), ("Privacy Policy", "R/privacy-policy"), ("Terms &amp; Conditions", "R/terms-conditions")],
                "resource-featured.webp", "Ideas, stories &amp; guides.", "Access essential resources, helpful guides, and academic support while you study.", "#", "Talk to a counsellor", "js-enquire")}
        {simple("contact", [("Request a Call Back", "#enquire"), ("Talk to a Counsellor", "#enquire"), ("Help &amp; FAQs", "index.html#faq")],
                "support-featured.webp", "Talk to a real human.", "Average response under 24 hours from our student success team for timely support and assistance.", "#", "Contact Us", "js-enquire")}
      </div>
    </div>
  </div>
</div>'''

SKIP_LINK = ('<a class="skip-link" href="#main">Skip to main content</a>')


def chrome_top():
    tabs = [("programmes", "Programmes"), ("admissions", "Admissions"), ("about", "About Us"), ("apply", "Apply Now"), ("contact", "Contact")]
    lis = "\n".join(f'  <li data-panel="{p}"><button class="tab" aria-expanded="false">{t} {PLUS}</button></li>' for p, t in tabs)
    return f'''<header class="site-chrome">
<nav aria-label="Main navigation">
<button class="menu-toggle" id="menuToggle" aria-label="Toggle menu" aria-expanded="true"><span></span><span></span><span></span></button>
<div class="scrim" id="scrim"></div>
<ul class="side-nav" id="sideNav">
{lis}
</ul>
{mega_menu()}
</nav>
</header>
'''

def brand():
    return '<div class="brand"><div class="container"><a href="index.html" class="logo" aria-label="REVA University Online"><img src="Reva-logo.svg" alt="REVA University Online" loading="lazy"></a></div></div>'

def cta_block():
    return f'''
<section class="cta-wrap">
  <div class="container">
    <div class="cta rv">
      <div>
        <h2>Speak to a counsellor before you decide.</h2>
        <p>Connect with our admissions counsellors to explore programmes and get guidance on your admission journey.</p>
        <div class="btns">
          <a href="#" class="btn btn-dark js-enquire">Apply Now {ARR}</a>
          <a href="#" class="btn btn-line-w js-enquire">Talk to a Counsellor</a>
        </div>
      </div>
      <div class="cta-img"><img src="footerApplication.webp" alt="REVA students collaborating in the library" loading="lazy"></div>
    </div>
  </div>
</section>'''

def footer():
    mba = "\n".join(f'        <li><a href="mba.html#{s}">MBA – {e(n)}</a></li>' for s, n, _, _ in MBA_SPECS)
    return f'''
<footer class="pattern-bg">
  <div class="container f-grid">
    <div>
      <a href="index.html" class="f-logo"><img src="reva-logo-white.svg" alt="REVA University Online" loading="lazy"></a>
      <p class="f-about">A future-focused, UGC-entitled online learning institution from REVA University, Bangalore.</p>
      <div class="f-row"><img src="location.svg" alt="" loading="lazy"><span>Rukmini Knowledge Park, Kattigenahalli, Yelahanka, Bangalore, Karnataka, India, 560 064</span></div>
      <div class="f-row"><img src="calling.svg" alt="" loading="lazy"><a href="tel:+918951960141">+91 89519 60141</a></div>
      <div class="f-row"><img src="mail.svg" alt="" loading="lazy"><a href="mailto:admissions@revaonline.in">admissions@revaonline.in</a></div>
      <h2 style="margin:22px 0 0">Follow Us</h2>
      <div class="f-social">
        <a href="https://www.facebook.com/REVAUniversityofficial/" target="_blank" rel="noopener" aria-label="Facebook"><img src="facebook.svg" alt="" loading="lazy"></a>
        <a href="https://www.youtube.com/@revauniversity_official" target="_blank" rel="noopener" aria-label="YouTube"><img src="youtube.svg" alt="" loading="lazy"></a>
        <a href="https://www.instagram.com/revauniversity_online" target="_blank" rel="noopener" aria-label="Instagram"><img src="instagram.svg" alt="" loading="lazy"></a>
        <a href="https://www.linkedin.com/in/reva-online-1426b1448" target="_blank" rel="noopener" aria-label="LinkedIn"><img src="linkden.svg" alt="" loading="lazy"></a>
      </div>
    </div>
    <div>
      <h2>Programmes</h2>
      <h3>Post Graduate</h3>
      <ul>
        <li><a href="mca.html">MCA</a></li>
{mba}
      </ul>
      <h3>Under Graduate</h3>
      <ul><li><a href="bca.html">BCA</a></li><li><a href="bba.html">BBA – Finance and Banking</a></li></ul>
    </div>
    <div>
      <h2>Explore</h2>
      <ul>
        <li><a href="index.html#why">About REVA Online</a></li>
        <li><a href="index.html#admissions">Admission Process</a></li>
        <li><a href="index.html#certifications">AI Certifications</a></li>
        <li><a href="index.html#faq">FAQs</a></li>
      </ul>
    </div>
    <div>
      <h2>Admissions</h2>
      <ul>
        <li><a href="#" class="js-enquire">Apply Now</a></li>
        <li><a href="#" class="js-enquire">Free Counselling</a></li>
        <li><a href="#" class="js-enquire">Request a Call Back</a></li>
      </ul>
    </div>
  </div>
  <div class="container f-bottom">
    <span>© 2026 REVA University Online. All rights reserved.</span>
    <span><b>Official Partner of REVA University</b></span>
  </div>
</footer>

<div class="m-bar" id="mbar">
  <a href="#" class="btn btn-line js-enquire">Free Counselling</a>
  <a href="#" class="btn btn-red js-enquire">Apply Now</a>
</div>

<div class="modal" id="modal" role="dialog" aria-modal="true" aria-labelledby="mTitle">
  <div class="sheet">
    <button class="close" id="mClose" aria-label="Close">×</button>
    <form id="lead" novalidate>
      <div id="formBody">
        <div class="hp" aria-hidden="true"><label for="hp_ref">Leave this field empty</label><input id="hp_ref" name="hp_ref" type="text" tabindex="-1" autocomplete="off" aria-hidden="true"></div>

        <h3 id="mTitle">Begin Your Application</h3>
        <p class="sub">Share your details and an admissions counsellor will call you back.</p>
        <div class="field"><label for="name">Full Name <span class="req" aria-hidden="true">*</span></label><input id="name" name="name" autocomplete="name" placeholder="Enter your full name"></div>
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
          <select id="ccMore" class="cc-more" aria-label="Country" hidden>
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
          <div class="hint" id="phoneHint">10 digit mobile number</div>
          <div class="err" id="phoneErr" role="alert" hidden>Enter a 10-digit number starting with 6-9.</div></div>
          <div class="field"><label for="email">Email <span class="req" aria-hidden="true">*</span></label><input id="email" name="email" type="email" autocomplete="email" placeholder="you@email.com" aria-describedby="emailHint"><div class="hint" id="emailHint" hidden>That email looks incomplete. We will still call you on your mobile.</div></div>
          <div class="field"><label for="programme">Programme</label>
            <select id="programme" name="programme"><option value="">Select</option><option>MBA</option><option>MCA</option><option>BBA</option><option>BCA</option></select></div>
          <div class="field"><label for="city">City</label><input id="city" name="city" autocomplete="address-level2" placeholder="Your city"></div>
        <div class="field"><label for="startWhen">When would you like to start?</label>
          <select id="startWhen" name="start_when"><option value="">Select</option><option value="immediately">Immediately</option><option value="within_1_month">Within a month</option><option value="within_3_months">Within 3 months</option><option value="undecided">Not decided yet</option></select></div>
        <label class="consent"><input type="checkbox" id="consent" name="consent" value="yes" required> I authorise REVA University and its official partner to contact me via call, SMS, email or WhatsApp.</label>
        <button class="btn btn-red" type="submit">Submit {ARR}</button>
      </div>
      <div class="failed" id="failed" role="alert" hidden>
        <div class="tick tick-warn">!</div>
        <b>We could not submit that</b>
        <span id="failedWhy">Something went wrong on our side. Your details are still in the form, so you can try again.</span>
        <button type="submit" class="btn btn-red">Try again</button>
        <a class="btn btn-line" id="failedCall" href="tel:+918951960141">Call an admissions counsellor</a>
        <a class="btn btn-line" id="failedWa" href="#" target="_blank" rel="noopener">Message on WhatsApp</a>
      </div>
      <div class="ok" id="ok"><div class="tick">✓</div><b>Thank you!</b><span>Our admissions counsellor will call you shortly.</span><a class="btn btn-red wa" id="waBtn" href="https://wa.me/918951960141" target="_blank" rel="noopener">Chat with a counsellor on WhatsApp</a></div>
    </form>
  </div>
</div>

<script src="main.js"></script>
</body>
</html>
'''

# ------------------------------------------------------------------ programme content
LEARN_TILES = [("Learn-1.svg", "Recorded Lectures"), ("Learn-2.svg", "Live Sessions"), (None, None),
               ("Learn-4.svg", "Discussion Forums"), ("Learn-5.svg", "LMS Access"), ("Learn-6.svg", "Digital Library"), ("Learn-7.svg", "Proctored Exams")]

PROGRAMMES = {
 "mca": dict(
    code="MCA", title="Master of Computer Applications (MCA)", meta_title="Online MCA | REVA University Online",
    desc="A two year online MCA designed to build future ready technology professionals through programming, cloud computing, AI driven learning, and industry focused projects.",
    student="mca_reva_student.webp", microsoft=True,
    duration=("24 Months", "4 Sem"), elig=("Bachelor's Degree", "(Min. 50%)"), fee="₹1,40,000",
    about_h='Build <em>Future-Ready Computing</em> Expertise', about_img="about-mca.webp",
    about=["Advanced Programming & Development", "Cloud Computing & AI Technologies", "Artificial Intelligence & Machine Learning",
           "Database Design & Data Engineering", "Cyber Security & Secure Computing", "Industry Ready Projects & Problem Solving"],
    curr_intro="Explore a semester-wise curriculum designed to build practical knowledge, leadership skills, and industry expertise.",
    sems=[
      ("Programming Foundations & Software Engineering", [("Mathematics for Computer Applications", 4), ("Object Oriented Programming using JAVA", 4), ("Relational Database Management Systems", 4), ("Operating Systems", 4), ("Software Engineering", 4), "Practical Courses", ("JAVA Lab", 2), ("RDBMS Lab", 2)], 24),
      ("Development & Intelligent Systems", [("Design and Analysis of Algorithm", 4), ("Python Programming", 4), ("Computer Networks", 4), ("Web Development Framework", 4), ("Artificial Intelligence", 4), "Practical Courses", ("Python Lab", 2), ("Web Programming Lab", 2)], 24),
      ("Emerging Technologies & Analytics", [("Machine Learning", 4), ("Cloud Computing", 4), ("Big Data Analytics", 4), ("Internet of Things", 4), ("Elective Course-1", 4), "Practical Courses", ("Machine Learning Lab in Python", 2), ("Data Analytics using R Lab", 2)], 24),
      ("Research, Innovation & Industry Project", [("Research Methodology", 4), ("Deep Learning", 4), ("Elective Course-2", 4), ("Elective Course-3", 4), "Project", ("Major Project Work and Viva-voce", 8)], 24),
    ],
    eval_intro="Continuity from Semester III to IV — go deep in the domain that maps to your career goals.",
    learn_intro="Practice through virtual coding labs, cloud environments, AI tools, and hands on software development projects.",
    learn_cards=[("learning-mca-1.webp", "Coding & Practical Learning", "Build real world expertise through virtual coding labs, cloud platforms, AI powered tools, and hands on projects that strengthen technical and problem solving skills."),
                 ("learning-mca-2.webp", "Engage, Learn & Collaborate", "Learn with faculty and peers through live classes, mentorship, coding activities, and collaborative projects.")],
    tile3=("code-3.svg", "Coding Labs"),
    career_intro="Graduates can build careers in software engineering, AI, cloud computing, cybersecurity, full stack development, and data analytics.",
    roles=["Software Developer", "Full Stack Developer", "Cloud Engineer", "AI Engineer", "Cyber Security Associate"],
    fit=[("Working Professionals", "Advance your tech career."), ("Startup Aspirants", "Launch tech driven products."), ("IT Graduates", "Strengthen software development expertise."),
         ("Career Switchers", "Transition into tech careers."), ("Specialization Focused Learners", "Strengthen technical skills and employability."), ("Remote Learners", "Access quality technology education anywhere.")],
    faqs=[("Is the Online MCA degree UGC-entitled?", "Yes, the Online MCA programme is UGC-entitled and designed in accordance with the guidelines for online education, ensuring credibility and industry recognition."),
          ("What is the duration of MCA?", "The programme spans 24 months across 4 semesters."),
          ("Does the curriculum include practical learning?", "Yes. Students work on projects, programming exercises, labs, and industry relevant applications."),
          ("Are emerging technologies covered?", "Yes. The programme includes AI, Machine Learning, Cloud Computing, Cybersecurity, and modern software technologies."),
          ("Can MCA graduates pursue technical leadership roles?", "Yes. The programme prepares learners for both technical specialist and leadership positions.")]),
 "mba": dict(
    code="MBA", title="Master of Business Administration", meta_title="Online MBA | REVA University Online",
    desc="A two year online MBA with dual specialisations, built for working professionals who want to lead across finance, marketing, HR, operations, analytics and international business.",
    student="mba_reva_student.webp", microsoft=False,
    duration=("24 Months", "4 Sem"), elig=("Bachelor's Degree", ""), fee="₹1,40,000",
    about_h='Build <em>Business Leadership</em> Expertise', about_img="about-mba.webp",
    about=["Management Principles & Organizational Behaviour", "Strategic Management", "Marketing & Human Resource Management",
           "Applied Business Research", "Dual Specialization in Your Career Track", "Major Industry Project"],
    curr_intro="A four-semester curriculum that moves from management foundations to dual specialization and a major industry project.",
    sems=[
      ("Management Foundations & Business Essentials", [("Management Principles & Organizational Behaviour", 4), ("Managerial Economics & Business Environment", 4), ("Accounting for Managers", 4), ("Quantitative Techniques for Business Decisions", 4), ("Digital Business & Enterprise Systems", 4), ("Business Communication & Managerial Skills", 3)], 23),
      ("Core Business Functions & Contemporary Practices", [("Marketing Management", 4), ("Human Resource Management", 4), ("Corporate Social Responsibility & Global Ethics", 4), ("Applied Business Research", 4), ("International Business Law & Regulatory Compliance", 4), ("Contemporary Business Case Studies", 3)], 23),
      ("Strategy & Specialized Expertise", [("Strategic Management", 4), ("Indian Knowledge System", 2), ("Entrepreneurship and International Startup Ecosystem", 1), ("Specialization-1 Course-1", 3), ("Specialization-1 Course-2", 3), ("Specialization-1 Course-3", 3), ("Specialization-2 Course-1", 3), ("Specialization-2 Course-2", 3), ("Specialization-2 Course-3", 3)], 24),
      ("Advanced Practice & Industry Project", [("Major Project / Industry Project", 8), ("Specialization-1 Course-4", 3), ("Specialization-1 Course-5", 3), ("Specialization-1 Course-6", 3), ("Specialization-2 Course-4", 3), ("Specialization-2 Course-5", 3), ("Specialization-2 Course-6", 3)], 26),
    ],
    eval_intro="Build knowledge through business assessments, case studies, projects, and semester-end examinations.",
    learn_intro="Learn through digital strategy, business cases, markets, and leadership practice.",
    learn_cards=[("learning-mba-1.webp", "Business & Practical Learning", "Develop a business perspective through market examples, real scenarios, business challenges, and practical applications."),
                 ("learning-mba-2.webp", "Engage, Learn & Collaborate", "Learn with faculty and peers through live classes, academic discussions, mentorship, and collaborative activities.")],
    tile3=("global-ler.svg", "Business Cases"),
    career_intro="Graduates can explore roles across finance, marketing, human resources, operations, analytics, and international business.",
    roles=["Business Development Manager", "Financial Analyst", "Marketing Manager", "HR Manager", "Operations Manager"],
    fit=[("Working Professionals", "Advance into management roles."), ("Aspiring Managers", "Build leadership and business skills."), ("Entrepreneurs", "Grow and scale your business."),
         ("Career Switchers", "Move into a new business function."), ("Finance Professionals", "Deepen financial decision-making."), ("Graduates", "Start a management career.")],
    faqs=[("Is the Online MBA degree UGC-entitled?", "Yes. All online degree programmes are offered by REVA University in accordance with applicable UGC regulations."),
          ("What is the duration of the MBA?", "The programme spans 24 months across 4 semesters."),
          ("How many specialization courses are included?", "Six courses in each of your two specializations."),
          ("Does the programme include a Major Project?", "Yes. The programme includes a Major Project."),
          ("Who can pursue this MBA?", "Graduates with a bachelor's degree, including working professionals, entrepreneurs, and aspiring business leaders.")]),
 "bba": dict(
    code="BBA", title="Bachelor of Business Administration", meta_title="Online BBA – Finance & Banking | REVA University Online",
    desc="A three year online BBA with a specialization in Finance and Banking, building strong business fundamentals for careers in banking and financial services.",
    student="bba_reva_student.webp", microsoft=False, spec_chip="BBA – Finance and Banking",
    duration=("36 Months", "6 Sem"), elig=("10+2", "/ equivalent qualification"), fee="₹1,30,000",
    about_h='Build Your Foundation for a <em>Career in Finance and Banking</em>', about_img="about-bba.webp",
    about=["Banking Management", "International Banking Operations", "Corporate Banking", "Banking Technology & Operations", "Investment Banking", "Banking Regulation & Risk Management"],
    curr_intro="The BBA curriculum combines business fundamentals with progressive specialization learning across six semesters.",
    sems=[
      ("Business Foundations & Management Essentials", [("Business Organisation and Environment", 4), ("Introduction to Management", 4), ("Financial Accounting for Executives", 4), ("Microeconomics", 4), ("Business Communication", 4), ("Negotiation and Leadership Skills", 3)], 23),
      ("Core Business Functions & Professional Skills", [("Financial Management", 4), ("Marketing Management", 4), ("Human Resource Management", 4), ("Business Statistics", 4), ("Business Law", 4)], 20),
      ("Business Economics & Banking Fundamentals", [("Macro Economics", 4), ("Cost Accounting for Executives", 4), ("Income Tax", 4), ("Indian Knowledge System", 2), ("Specialization-1 Course-1", 3), ("Specialization-2 Course-1", 3)], 20),
      ("Global Business & Banking Practice", [("Global Business Management", 4), ("Management Accounting", 4), ("Goods and Service Tax", 4), ("Capstone Project – I", 2), ("Specialization-1 Course-2", 3), ("Specialization-2 Course-2", 3)], 20),
      ("Business Research, Entrepreneurship & Banking Expertise", [("Business Research Methods", 4), ("Entrepreneurship and Startup Development", 4), ("Specialization-1 Course-3", 3), ("Specialization-1 Course-4", 3), ("Specialization-2 Course-3", 3), ("Specialization-2 Course-4", 3)], 20),
      ("Capstone Project & Advanced Banking Practice", [("Capstone Project – II", 5), ("Indian Constitution", 1), ("Specialization-1 Course-5", 3), ("Specialization-1 Course-6", 3), ("Specialization-2 Course-5", 3), ("Specialization-2 Course-6", 3)], 17),
    ],
    eval_intro="Your learning journey combines academic study with application-oriented activities designed to reinforce business and banking concepts.",
    learn_intro="Learn banking operations, corporate banking, investment banking, risk management, and banking technology.",
    learn_cards=[("learning-bba-1.webp", "Banking & Practical Learning", "Build practical understanding through banking scenarios, financial services examples, customer-focused situations, and applications of banking concepts."),
                 ("learning-bba-2.webp", "Engage, Learn & Collaborate", "Learn with faculty and peers through live classes, academic discussions, mentorship, and collaborative activities.")],
    tile3=("Banking-Case.svg", "Banking Case Studies"),
    career_intro="Graduates can explore roles across banking, financial services, corporate banking, and operations.",
    roles=["Banking Operations Executive", "Relationship Executive", "Investment Banking Associate", "Financial Services Executive", "Banking Operations Professional"],
    fit=[("Aspiring Banking Professionals", "Build skills for a banking career."), ("Banking Services Aspirants", "Explore banking operations and services."), ("Investment Banking Aspirants", "Develop investment banking knowledge."),
         ("Future Entrepreneurs", "Understand banking and financial institutions."), ("Commerce & Business Students", "Build business and banking expertise."), ("Career-Focused Learners", "Prepare for diverse banking opportunities.")],
    faqs=[("How many credits is the BBA in Banking?", "The BBA programme comprises 120 credits across six semesters."),
          ("How long is the BBA in Banking?", "The programme is structured across six semesters over three years."),
          ("What subjects are included in the Banking specialization?", "Management of Banks and Financial Institutions, Corporate Banking, Investment Banking, Banking Regulation and Risk Management, Banking Technology and Operations, and International Banking Operations."),
          ("When does the Banking specialization begin?", "The specialization begins from Semester III and continues through Semesters IV, V, and VI."),
          ("Does the programme include projects?", "Yes. The curriculum includes Capstone Project – I and Capstone Project – II.")]),
 "bca": dict(
    code="BCA", title="Bachelor of Computer Applications (BCA)", meta_title="Online BCA | REVA University Online",
    desc="A three-year online BCA designed to build strong programming, software development, and emerging technology skills for the digital future.",
    student="bca_reva_student.webp", microsoft=True,
    duration=("36 Months", "6 Sem"), elig=("10+2", "/ Equivalent"), fee="₹1,30,000",
    about_h='Build <em>Future-Ready Computing</em> Expertise', about_img="about-bca.webp",
    about=["Advanced Programming & Development", "Artificial Intelligence & Machine Learning", "Cloud Computing & Distributed Systems",
           "Database Design & Data Engineering", "Web & Mobile App Development", "Industry Ready Projects & Problem Solving"],
    curr_intro="Explore a semester-wise curriculum designed to build practical knowledge, leadership skills, and industry expertise.",
    sems=[
      ("Computing Foundations & Problem Solving", [("Communicative English", 2), ("Digital Fundamentals and Computer Architecture", 4), ("Mathematics for Computer Applications-I", 4), ("Problem Solving using C", 5), ("Indian Knowledge System", 2)], 17),
      ("Data Structures & Object-Oriented Systems", [("Data Structures using C", 5), ("Object Oriented Programming using Java", 5), ("Operating Systems", 4), ("Mathematics for Computer Applications-II", 4), ("Indian Constitution", 2)], 20),
      ("Database Systems, Networking & Software Design", [("Relational Database Management System", 4), ("Python Programming", 4), ("Computer Networks", 4), ("Elective Course-1", 4), "Practical Courses", ("Python Programming Lab", 2), ("RDBMS Lab", 2)], 20),
      ("Web Frameworks, Cloud Infrastructure & Modern Engineering", [("Cloud Computing", 4), ("Web Application Development Framework", 4), ("Software Engineering", 4), ("Design Thinking and Innovation", 2), ("Elective Course-2", 4), "Practical Courses", ("Cloud Computing Lab", 2), ("Web Application Development Framework Lab", 2)], 22),
      ("Applied AI, Blockchain & Mobile Systems", [("Blockchain Technology", 4), ("Machine Learning", 4), ("Mobile App Development", 4), ("Entrepreneurship and Startup Ecosystem", 2), ("Elective Course-3", 4), "Practical Courses", ("Machine Learning Lab", 2)], 20),
      ("Generative AI, IoT & Major Project", [("Generative AI", 4), ("Internet of Things", 4), ("Elective Course-4", 4), ("Elective Course-5", 4), "Project", ("Major Project", 5)], 21),
    ],
    eval_intro="Build knowledge through assignments, coding projects, practical assessments, and semester-end examinations.",
    learn_intro="Learn anytime, connect with experts, and access tools designed for flexible and engaging online education.",
    learn_cards=[("learning-bca-1.webp", "Learn Beyond the Classroom", "Industry experts, live coding sessions, and guided practical learning."),
                 ("learning-bca-2.webp", "Engage, Learn & Collaborate", "Peer learning, coding communities, discussion forums, and collaborative projects.")],
    tile3=("code-3.svg", "Coding Exercises"),
    career_intro="Graduates can build careers in software engineering, AI, cloud computing, cybersecurity, full stack development, and data analytics.",
    roles=["Software Developer", "Full Stack Developer", "Cloud Engineer", "AI Engineer", "Cyber Security Associate"],
    fit=[("Higher Secondary Graduates", "Start your journey in computing."), ("Aspiring Software Developers", "Build industry ready coding skills."), ("Future IT Professionals", "Prepare for rewarding technology careers."),
         ("Tech Enthusiasts", "Turn your passion into expertise."), ("Problem Solvers", "Create software for real world challenges."), ("Future Innovators", "Learn technologies shaping tomorrow.")],
    faqs=[("Who should pursue an Online BCA?", "The programme is ideal for students interested in software development, programming, technology, and digital innovation."),
          ("What technologies are covered in the curriculum?", "Programming, Databases, Web Technologies, Cloud Computing, Cybersecurity, AI, and Machine Learning."),
          ("Does BCA include practical learning?", "Yes. The programme includes coding exercises, projects, labs, and practical assignments."),
          ("Can I pursue MCA after completing BCA?", "Yes. The programme provides a strong foundation for advanced studies such as MCA and related postgraduate programmes."),
          ("Are emerging technologies included?", "Yes. Students are introduced to AI, Cloud Computing, Cybersecurity, Blockchain, and Generative AI concepts.")]),
}

ORD = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth"]

def sem_html(i, name, rows, total):
    body, n = [], 0
    for r in rows:
        if isinstance(r, str):
            body.append(f'<tr class="grp"><td colspan="3">{e(r)}</td></tr>')
        else:
            n += 1
            body.append(f'<tr><td>{n}</td><td>{e(r[0])}</td><td>{r[1]}</td></tr>')
    return f'''<details class="sem rv"{" open" if i == 0 else ""}>
        <summary><span class="badge-s">Sem {i+1}</span>{e(name)}<span class="pm">+</span></summary>
        <div class="inner"><h3>{ORD[i]} Semester</h3>
          <table class="ctable"><thead><tr><th>Sl. No</th><th>Course Title</th><th>Credits</th></tr></thead>
          <tbody>{"".join(body)}<tr class="tot"><td colspan="2">Total Credits</td><td>{total}</td></tr></tbody></table>
        </div>
      </details>'''

def programme_page(key, d):
    code = d["code"]
    certs = f'''<div class="cchip"><span class="lg"><img src="Pearson_logo.webp" alt="Pearson" loading="lazy"></span><span><small>Free Certificate</small><b>Gen AI Certificate</b><i>from Pearson</i></span></div>'''
    if d["microsoft"]:
        certs += f'''<span class="or">Or</span><div class="cchip"><span class="lg"><img src="microsoft-logo.png" alt="Microsoft" loading="lazy"></span><span><small>Free Certificate</small><b>AI Certification</b><i>from Microsoft</i></span></div>'''
    specs = ""
    if key == "mba":
        specs = '<p class="crumb" style="margin:0 0 10px">Specializations</p><div class="specs-inline">' + "".join(
            f'<a href="#{s}">{e(n)}</a>' for s, n, _, _ in MBA_SPECS) + '</div>'
    chip = f'<span class="spec-chip" style="margin:0 0 22px;background:rgba(226,42,39,.2);border-color:rgba(226,42,39,.5);color:#fff">{e(d["spec_chip"])}</span><br>' if d.get("spec_chip") else ""
    title_html = f'<h1 id="specTitle">{e(d["title"])}</h1>' if key == "mba" else f'<h1>{e(d["title"])}</h1>'
    fee_note = "With Free Gen AI certificate from Pearson" + (" / Free Microsoft AI certification" if d["microsoft"] else "")
    total = sum(s[2] for s in d["sems"])
    tiles = list(LEARN_TILES); tiles[2] = d["tile3"]
    tiles_html = "".join(f'<div><i><img src="{ic}" alt="" loading="lazy"></i>{e(t)}</div>' for ic, t in tiles)
    about = "".join(f"<li>{e(x)}</li>" for x in d["about"])
    roles = "".join(f"<li>{e(r)}</li>" for r in d["roles"])
    fit = "".join(f'<div class="rv"><img src="z{i+1}.svg" alt="" loading="lazy"><span><h3>{e(t)}</h3><p>{e(p)}</p></span></div>' for i, (t, p) in enumerate(d["fit"]))
    faqs = "".join(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(d["faqs"]))
    steps = [("Counselling", "Get guidance on programmes and eligibility."), ("Registration", "Complete the online registration form."),
             ("Upload Documents", "Submit documents for verification."), ("Document Verification", "Get your documents verified."),
             ("Fee Payment", "Pay fees through flexible options."), ("Enrolment &amp; LMS Access", "Access your LMS and begin learning.")]
    steps_html = "".join(f'<div class="step rv"><div class="ic" data-n="0{i+1}"><img src="step-{i+1}.svg" alt="" loading="lazy"></div><h3>{t}</h3><p>{p}</p></div>' for i, (t, p) in enumerate(steps))
    check = '<img src="check-red.svg" alt="" loading="lazy">'

    body = f'''<body data-prog="{code}">
{SKIP_LINK}
{chrome_top()}
<main id="main">
<section class="p-hero" id="top">
  {brand()}
  <div class="bg"></div>
  <img class="knot" src="Banner-logo-gradint.webp" alt="" aria-hidden="true" loading="lazy">
  <div class="container p-hero-grid">
    <div class="p-hero-copy">
      <p class="crumb"><a href="index.html">Home</a> / <a href="index.html#programmes">Programmes</a> / {code}</p>
      {title_html}
      {chip}
      <p class="sub">{e(d["desc"])}</p>
      {specs}
      <div class="certs-row">{certs}</div>
      <div class="hero-ctas">
        <a href="#" class="btn btn-red js-enquire">Apply Now {ARR}</a>
        <a href="#curriculum" class="link-u">View Curriculum</a>
      </div>
    </div>
    <div class="p-hero-visual">
      <img src="{d["student"]}" alt="REVA University Online {code} learner" fetchpriority="high">
    </div>
  </div>
</section>

<div class="facts-wrap">
  <div class="container">
    <div class="facts-bar">
      <div><small>Duration</small><b>{d["duration"][0]}<span class="sep"></span>{d["duration"][1]}</b></div>
      <div><small>Eligibility</small><b>{e(d["elig"][0])}</b><i>{e(d["elig"][1])}</i></div>
      <div><small>Programme Fee</small><b>{d["fee"]}</b><i>{fee_note}</i></div>
    </div>
    <span class="adm-open"><i></i>Admission Open <span class="seats"><b>75%</b> Seats Filled<span class="sbar"><span></span></span></span></span>
  </div>
</div>

<section class="benefits" style="border-top:0;padding-top:40px">
  <div class="container">
    <div class="rv"><p class="kicker">Programme Overview</p><h2>Why Learn with <span style="color:var(--red)">REVA</span> Online?</h2>
    <p class="lead" style="margin-top:12px">Experience flexible, industry-focused online learning designed to help you grow academically, professionally, and personally.</p></div>
    <div class="why4">
      <div class="rv"><img src="Flexible-Learning.svg" alt="" loading="lazy"><h3>Flexible Learning</h3><p>Attend live or recorded classes anytime, anywhere.</p></div>
      <div class="rv"><img src="Career-Support.svg" alt="" loading="lazy"><h3>Career Support</h3><p>Get guidance for resumes, interviews, and career opportunities.</p></div>
      <div class="rv"><img src="Expert-Faculty.svg" alt="" loading="lazy"><h3>Expert Faculty</h3><p>Gain insights from experienced faculty and industry professionals.</p></div>
      <div class="rv"><img src="Industry-Aligned-Curriculum.svg" alt="" loading="lazy"><h3>Industry-Aligned Curriculum</h3><p>Learn with practical projects and real-world industry insights.</p></div>
    </div>
    <div class="about-grid" style="margin-top:80px">
      <div class="rv">
        <p class="kicker">About the Programme</p>
        <h2 class="abt">{d["about_h"].replace("<em>", '<span style="color:var(--red)">').replace("</em>", "</span>")}</h2>
        <ul class="spec-list">{about}</ul>
        <a href="#" class="btn btn-red js-enquire">Enroll Now {ARR}</a>
      </div>
      <div class="about-img rv"><img src="{d["about_img"]}" alt="" loading="lazy"></div>
    </div>
  </div>
</section>

<section class="programs grid-bg" id="curriculum">
  <div class="container">
    <div class="rv"><p class="kicker">Curriculum</p><h2>Industry-Focused Curriculum for <em>Real-World Learning</em></h2>
    <p class="lead" style="margin-top:12px">{e(d["curr_intro"])} <b style="color:var(--ink)">{total} credits in total.</b></p></div>
    <div class="curr">
      {"".join(sem_html(i, *s) for i, s in enumerate(d["sems"]))}
    </div>
  </div>
</section>

{electives_section(key, MBA_SPECS)}

<section class="journey">
  <div class="container">
    <div class="rv"><p class="kicker">Evaluation</p><h2>A Transparent &amp; Credible <span style="color:var(--red)">Evaluation Process</span></h2>
    <p class="lead" style="margin-top:12px">{e(d["eval_intro"])}</p></div>
    <div class="eval">
      <div class="ev rv"><div class="ev-h"><small>Internal Assessment</small><b>30%</b></div><div class="bar"><i style="width:30%"></i></div>
        <ul><li>{check}Assignments &amp; Assessments</li><li>{check}Case Studies, Research &amp; Insights</li><li>{check}Quizzes &amp; Tests</li><li>{check}Projects &amp; Practical Learning</li></ul></div>
      <div class="ev dark rv"><div class="ev-h"><small>External Assessment</small><b>70%</b></div><div class="bar"><i style="width:70%"></i></div>
        <h3>Online AI Enabled Proctored Assessment</h3><p>Semester end examinations conducted online with secure AI driven proctoring, ensuring credible, scalable, fair and transparent assessment standards throughout the programme for all learners and batches.</p></div>
    </div>
  </div>
</section>

<section class="benefits grid-bg">
  <div class="container">
    <div class="head rv" style="margin-bottom:0"><div><p class="kicker">Learning Experience</p><h2>Experience <span style="color:var(--red)">Technology Driven</span> Online Learning</h2>
    <p class="lead" style="margin-top:12px">{e(d["learn_intro"])}</p></div><a href="#" class="btn btn-red js-enquire">Enroll Now {ARR}</a></div>
    <div class="learn2">{"".join(f'<div class="li rv"><img src="{im}" alt="" loading="lazy"><div class="b"><h3>{e(t)}</h3><p>{e(p)}</p></div></div>' for im, t, p in d["learn_cards"])}</div>
    <div class="tiles rv">{tiles_html}</div>
  </div>
</section>

<section class="faq">
  <div class="container">
    <div class="rv"><p class="kicker">Career Relevance</p><h2>Designed for Long-Term <em>Career Growth</em></h2></div>
    <div class="career">
      <div class="cbox rv"><h3>Career Opportunities <em>After {code}</em></h3><p>{e(d["career_intro"])}</p><h4 style="font-size:14px;margin-bottom:6px">Career Roles</h5><ul>{roles}</ul></div>
      <div class="csup">
        <div class="rv"><b>01</b><h3>Career Support</h3><p>Resume-building, interview preparation, and career guidance support.</p></div>
        <div class="rv"><b>02</b><h3>Industry Exposure</h3><p>Guest lectures, webinars, and practical industry insights.</p></div>
      </div>
    </div>
    <div class="rv" id="eligibility" style="margin-top:96px"><p class="kicker">Eligibility &amp; Target Learners</p><h2>Is This {code} <span style="color:var(--red)">Right For You?</span></h2></div>
    <div class="fit">{fit}</div>
  </div>
</section>

<section class="p-steps grid-dark">
  <div class="container">
    <div class="head rv"><div><p class="kicker">Admission Process</p><h2>A Simple &amp; Hassle-Free <em>Admission Process</em></h2></div><a href="#" class="btn btn-red js-enquire">Enroll Now {ARR}</a></div>
    <div class="steps">{steps_html}</div>
  </div>
</section>

<section class="faq" id="faq">
  <div class="container faq-grid">
    <div class="rv">
      <p class="kicker">FAQ</p>
      <h2>Frequently Asked <em>Questions</em></h2>
      <p class="lead">Find answers to common questions about admissions, learning, examinations, and programme eligibility.</p>
      <a href="#" class="faq-help js-enquire"><img src="footerfaq.webp" alt="" loading="lazy"><div><b>Talk to a counsellor</b><span>Request a free call back</span></div></a>
    </div>
    <div class="rv">{faqs}</div>
  </div>
</section>
{cta_block()}
</main>
{footer()}'''
    return head(d["meta_title"], d["desc"], f"{key}.html", programme_jsonld(key, d)) + body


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
        marker = f'href="{key}.html" class="btn btn-red btn-sm"'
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
    body = body.replace('<section class="hero grid-dark" id="top">', '<section class="hero grid-dark" id="top">\n  ' + brand(), 1)
    # CTA + footer come from templates
    i = body.find('<!-- ============ CTA ============ -->')
    if i != -1:
        body = body[:i]
    return (head("REVA University Online | UGC-Entitled Online MBA, MCA, BBA & BCA",
                 "Earn a UGC-entitled online degree from NAAC A+ accredited REVA University, Bengaluru. Online MBA, MCA, BBA and BCA with free AI certifications.",
                 "", home_jsonld())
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
CONSENT_VERSION = "2026-12-27.1"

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
    # Generated from PROGRAMMES so a new programme cannot be forgotten here.
    # No <lastmod>: it is optional, and stamping today's date on every build
    # would assert the pages changed when they did not. A false freshness
    # signal is worse than no signal.
    urls = [("", "1.0")] + [(f"{k}.html", "0.8") for k in PROGRAMMES]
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
  <section class="section" style="padding:140px 0 100px">
    <div class="container" style="max-width:620px">
      <h1 style="font-size:clamp(30px,4vw,44px);margin-bottom:16px">This page does not exist</h1>
      <p class="lead" style="margin-bottom:28px">The link may be out of date, or the address
        mistyped. The programmes below are a good place to start.</p>
      <div class="btns" style="display:flex;gap:12px;flex-wrap:wrap">
        <a href="/" class="btn btn-red">Go to the homepage {ARR}</a>
        <a href="#" class="btn btn-line js-enquire">Talk to a counsellor</a>
      </div>
      <div style="margin-top:40px">
        <h2 style="font-size:17px;margin-bottom:14px">Our programmes</h2>
        <ul style="list-style:none;padding:0;margin:0;display:grid;gap:10px">
          {links}
        </ul>
      </div>
    </div>
  </section>
</main>
"""
    links = "\n          ".join(
        f'<li><a href="/{k}.html" style="color:var(--red);font-weight:600">Online {v["code"]}</a></li>'
        for k, v in PROGRAMMES.items()
    )
    body = body.replace("{ARR}", ARR).replace("{links}", links)
    return (head("Page not found | REVA University Online",
                 "The page you are looking for does not exist. Explore REVA University Online "
                 "programmes in business and computing.",
                 "404.html", home_jsonld())
            + "<body>\n" + SKIP_LINK + "\n" + chrome_top() + body + footer())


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

    /api/ is excluded so the lead function keeps working and does not need
    reconfiguring on restore. It receives nothing while no page is reachable.
    """
    import json as _json
    if APPROVED_FOR_PUBLIC:
        # Return None so the caller deletes vercel.json entirely. There was no
        # vercel.json before the takedown, so emitting one with cleanUrls or
        # trailingSlash settings would change URL canonicalisation against what
        # search engines have already crawled. Going live must restore the exact
        # prior behaviour, not an approximation of it.
        return None
    if False:
        cfg = {}
    else:
        cfg = {
            "routes": [
                # robots.txt must stay readable: the holding page carries a
                # noindex meta tag, but a crawler that cannot fetch robots.txt
                # gets no directive at all. Belt and braces while unapproved.
                {"src": "/robots.txt", "dest": "/robots.txt"},
                # The lead function keeps working so it needs no reconfiguring
                # on restore. It receives nothing while no page is reachable.
                {"src": "/api/(.*)", "dest": "/api/$1"},
                {"src": "/(.*)", "dest": "/holding.html"},
            ]
        }
    return _json.dumps(cfg, indent=2) + "\n"


# ------------------------------------------------------------------ image sizes
# Intrinsic size of every image used in an <img>. Kept here, not read from the
# files, so the build gives the same bytes with or without the images present.
# When the image is present the build checks it against this table.
IMG_SIZES = {
    "about-bba.webp": (494, 324),
    "about-bca.webp": (494, 324),
    "about-mba.webp": (494, 324),
    "about-mca.webp": (494, 324),
    "admission-featured.webp": (566, 308),
    "AI_Digital_Skills_icon.png": (22, 22),
    "Banking-Case.svg": (20, 24),
    "Banner-logo-gradint.webp": (655, 664),
    "bba-home.webp": (400, 150),
    "bba_reva_student.webp": (514, 612),
    "bca-home.webp": (400, 151),
    "bca_reva_student.webp": (512, 611),
    "benefits-person.webp": (484, 305),
    "Business_Professional_Skills_icon.png": (22, 20),
    "calling.svg": (20, 20),
    "Career-Support.svg": (38, 38),
    "Career_Industry_Readiness_icon.png": (22, 22),
    "CCS.svg": (158, 74),
    "Certiport.svg": (160, 74),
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
    "footerApplication.webp": (503, 403),
    "footerfaq.webp": (46, 46),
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
    "learning-bba-1.webp": (653, 402),
    "learning-bba-2.webp": (555, 402),
    "learning-bca-1.webp": (653, 402),
    "learning-bca-2.webp": (555, 402),
    "learning-mba-1.webp": (653, 402),
    "learning-mba-2.webp": (555, 402),
    "learning-mca-1.webp": (653, 402),
    "learning-mca-2.webp": (555, 402),
    "linkden.svg": (16, 15),
    "location.svg": (20, 20),
    "mail.svg": (20, 20),
    "mba-home.webp": (599, 485),
    "mba_reva_student.webp": (457, 578),
    "mca-home.webp": (401, 145),
    "MCA2.webp": (388, 241),
    "mca_reva_student.webp": (481, 576),
    "medal.svg": (18, 26),
    "mentorship2.svg": (27, 22),
    "microsoft-logo.png": (240, 78),
    "Microsoft.svg": (158, 74),
    "Pearson.svg": (158, 74),
    "Pearson_logo.webp": (240, 78),
    "PMI.svg": (160, 74),
    "PrimeSol.svg": (160, 74),
    "Registration.svg": (26, 27),
    "resource-featured.webp": (560, 315),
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
    "REVA-University-student.webp": (613, 749),
    "REVA_about_new.webp": (561, 256),
    "step-1.svg": (23, 23),
    "step-2.svg": (22, 22),
    "step-3.svg": (23, 23),
    "step-4.svg": (24, 22),
    "step-5.svg": (24, 24),
    "step-6.svg": (22, 22),
    "student-corner-featured.webp": (560, 315),
    "support-featured.webp": (560, 316),
    "Upload.svg": (23, 28),
    "Verification.svg": (23, 28),
    "youtube.svg": (19, 15),
    "z1.svg": (23, 23),
    "z2.svg": (22, 22),
    "z3.svg": (19, 23),
    "z4.svg": (19, 23),
    "z5.svg": (24, 22),
    "z6.svg": (24, 24),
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


if __name__ == "__main__":
    (ROOT / "index.html").write_text(with_image_sizes(home_page()))
    for k, d in PROGRAMMES.items():
        (ROOT / f"{k}.html").write_text(with_image_sizes(programme_page(k, d)))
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
    print("built:", "index.html", *[f"{k}.html" for k in PROGRAMMES],
          "404.html", "robots.txt", "sitemap.xml", "holding.html", "vercel.json")
    print("state:", state)
