#!/usr/bin/env python3
"""Compare search metadata and JSON-LD with what each built page visibly says.

Facts are read from the rendered HTML (facts bar, credit tables, breadcrumb,
FAQ, homepage cards), never from build.py, so a bug in the generator cannot
agree with itself. Launch files are checked for whichever state was built.

    python3 tools/check_seo.py              # this checkout
    python3 tools/check_seo.py --root DIR   # a go-live rehearsal copy
"""
import argparse
import html
import json
import re
import struct
import sys
from pathlib import Path

SITE = "https://onlinereva.in/"
PROGRAMMES = ("mba", "mca", "bba", "bca")
ap = argparse.ArgumentParser()
ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
root = ap.parse_args().root.resolve()

count, failures = 0, []


def check(name, what, got, want=True):
    global count
    count += 1
    if got != want:
        failures.append(f"{name}: {what}: got {got!r}, want {want!r}")


def text(fragment):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def one(pattern, source):
    m = re.search(pattern, source, re.S)
    return m.group(1) if m else ""


def same_elig(s):
    """'10+2 / Equivalent' and '10+2 or equivalent' are the same criterion."""
    return " ".join(s.lower().replace("/", " or ").split())


def digits(s):
    return re.sub(r"\D", "", s)


def meta(source, key):
    found = re.findall(rf'<meta (?:name|property)="{re.escape(key)}" content="([^"]*)">', source)
    return html.unescape(found[0]) if len(found) == 1 else f"<{len(found)} tags>"


def jpeg_size(path):
    data = path.read_bytes()
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + length
    return None


def refs(node):
    """Every {"@id": x} that is only a reference."""
    if isinstance(node, list):
        return [r for n in node for r in refs(n)]
    if isinstance(node, dict):
        if set(node) == {"@id"}:
            return [node["@id"]]
        return [r for v in node.values() for r in refs(v)]
    return []


def common(name, source, canonical):
    """Head checks shared by every page; returns JSON-LD nodes keyed by type."""
    check(name, "canonical", re.findall(r'<link rel="canonical" href="([^"]*)">', source), [canonical])
    check(name, "og:url equals canonical", meta(source, "og:url"), canonical)
    title, desc = text(one(r"<title>(.*?)</title>", source)), meta(source, "description")
    for prefix in ("og", "twitter"):
        check(name, f"{prefix}:title equals title", meta(source, f"{prefix}:title"), title)
        check(name, f"{prefix}:description equals description", meta(source, f"{prefix}:description"), desc)
    check(name, "twitter card", meta(source, "twitter:card"), "summary_large_image")
    image = meta(source, "og:image")
    check(name, "twitter image equals og:image", meta(source, "twitter:image"), image)
    path = root / image.removeprefix(SITE)
    check(name, f"{image} is a 1200x630 JPEG on disk", path.is_file() and jpeg_size(path), (1200, 630))
    check(name, "og:image size tags", (meta(source, "og:image:width"), meta(source, "og:image:height")), ("1200", "630"))
    check(name, "links to index.html (home is /)", re.findall(r'href="[^"]*index\.html[^"]*"', source), [])

    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S)
    check(name, "JSON-LD blocks", len(blocks), 1)
    graph = json.loads(blocks[0])["@graph"]
    ids = [n["@id"] for n in graph]
    check(name, "duplicate @id", len(ids) - len(set(ids)), 0)
    check(name, "dangling @id references", [r for r in refs(graph) if r not in ids], [])
    nodes = {}
    for n in graph:
        for t in n["@type"] if isinstance(n["@type"], list) else [n["@type"]]:
            nodes[t] = n
    footer = text(one(r"<footer.*?>(.*?)</footer>", source))
    org = nodes["EducationalOrganization"]
    check(name, "organisation phone is in the footer", org["contactPoint"]["telephone"][3:] in footer.replace(" ", ""))
    check(name, "organisation email is in the footer", org["contactPoint"]["email"] in footer)
    for part in ("streetAddress", "addressLocality", "addressRegion"):
        check(name, f"organisation {part} is in the footer", org["address"][part] in footer)
    for link in org["sameAs"] + nodes["CollegeOrUniversity"]["sameAs"]:
        check(name, f"{link} is linked on the page", f'href="{link}"' in source)
    return nodes, title, desc


def webpage_and_faq(name, source, nodes, title, desc, canonical):
    page = nodes["WebPage"]
    check(name, "WebPage url, name, description", (page["url"], page["name"], page["description"]), (canonical, title, desc))
    check(name, "description length 110 to 160", 110 <= len(desc) <= 160 or len(desc))
    check(name, "WebPage image equals og:image", page["primaryImageOfPage"]["url"], meta(source, "og:image"))
    visible = [(text(q), text(a)) for q, a in re.findall(
        r"<details[^>]*><summary>(.*?)</summary>(.*?)</details>", one(r'<section class="faq" id="faq">(.*?)</section>', source), re.S)]
    marked = [(q["name"], q["acceptedAnswer"]["text"]) for q in nodes["FAQPage"]["mainEntity"]]
    check(name, "FAQPage equals visible FAQ", marked, visible)
    check(name, "FAQ is not empty", len(visible) > 0)
    check(name, "duplicate FAQ questions", len(visible) - len({q for q, _ in visible}), 0)
    return dict(visible)


pages = {n: (root / f"{n}.html").read_text(encoding="utf-8") for n in ("index", "404") + PROGRAMMES}
facts, titles, descs = {}, [], []

for key in PROGRAMMES:
    source, url, code = pages[key], f"{SITE}{key}.html", key.upper()
    nodes, title, desc = common(key, source, url)
    faq = webpage_and_faq(key, source, nodes, title, desc, url)
    titles.append(title)
    descs.append(desc)

    bar = one(r'<div class="facts-bar">(.*?)<span class="adm-open">', source)
    fact = {label: text(one(rf"<small>{label}</small>(.*?)</div>", bar)) for label in ("Duration", "Eligibility", "Programme Fee")}
    fee = one(r"(₹[\d,]+)", fact["Programme Fee"])
    months, sems = re.findall(r"\d+", fact["Duration"])
    credits = sum(int(n) for n in re.findall(r"Total Credits</td><td>(\d+)</td>", source))
    rows = sum(int(n) for n in re.findall(r"<tr><td>\d+</td><td>[^<]*</td><td>(\d+)</td></tr>", one(r'id="curriculum">(.*?)</section>', source)))
    facts[key] = dict(fee=fee, months=months, credits=credits, elig=fact["Eligibility"])
    check(key, "facts bar was read", all([fee, months, sems, credits, fact["Eligibility"]]))
    if rows != credits:                   # curriculum content, not metadata: warn
        print(f"::warning::{key}: course rows add up to {rows} credits but the semester totals say {credits}")
    check(key, "credits in the curriculum intro", f"{credits} credits in total." in text(source))

    p = nodes["EducationalOccupationalProgram"]
    check(key, "programme is also a Course", nodes.get("Course") is p)
    check(key, "name", p["name"], f"Online {code}")
    check(key, "credential equals h1", p["educationalCredentialAwarded"], text(one(r"<h1[^>]*>(.*?)</h1>", source)))
    check(key, "description is the visible intro", p["description"], text(one(r'<p class="sub">(.*?)</p>', source)))
    check(key, "credits", p["numberOfCredits"], credits)
    check(key, "duration", p["timeToComplete"], f"P{months}M")
    check(key, "prerequisites", same_elig(p["programPrerequisites"]), same_elig(fact["Eligibility"]))
    check(key, "price", (p["offers"]["price"], p["offers"]["priceCurrency"]), (digits(fee), "INR"))
    check(key, "url", (p["url"], p["offers"]["url"]), (url, url))

    trail = [(text(t), h) for h, t in re.findall(r'(?:<a href="([^"]*)">)?([^<>/]+)(?:</a>)?(?: / |$)', one(r'<p class="crumb">(.*?)</p>', source))]
    marked = [(i["name"], i.get("item", "").replace(SITE, "/")) for i in nodes["BreadcrumbList"]["itemListElement"]]
    check(key, "breadcrumb equals the visible trail", marked, trail)
    check(key, "breadcrumb positions", [i["position"] for i in nodes["BreadcrumbList"]["itemListElement"]], [1, 2, 3])

    percent = one(r"Min\. (\d+%)", fact["Eligibility"])
    level = "bachelor's degree" if "Bachelor" in fact["Eligibility"] else "10+2"
    answers = {k: faq.get(q, "") for k, q in dict(
        fee=f"What is the total fee for the Online {code}?", elig=f"Who is eligible for the Online {code}?",
        length=f"How long is the Online {code}, and how many credits is it?").items()}
    for where, said in (("description", desc), ("fee answer", answers["fee"])):
        check(key, f"{where} fee", re.findall(r"₹[\d,]*\d", said), [fee])
    check(key, "fee answer semesters", f"all {sems} semesters" in answers["fee"])
    check(key, "length answer", re.findall(r"\d+", answers["length"]), [months, sems, str(credits)])
    check(key, "description months and credits", f"{months} months, {credits} credits" in desc)
    for where, said in (("description", desc), ("eligibility answer", answers["elig"])):
        check(key, f"{where} eligibility", level in said and percent in said and ("%" in said) == bool(percent))

related = {k: re.findall(r'<li><a href="(\w+)\.html"><b>Online (\w+)</b><span>(\d+) Months · (\d+) credits · (₹[\d,]+) total fee',
                         one(r'<section class="related">(.*?)</section>', pages[k])) for k in PROGRAMMES}
for key, items in related.items():
    want = {(k, k.upper(), facts[k]["months"], str(facts[k]["credits"]), facts[k]["fee"]) for k in PROGRAMMES if k != key}
    check(key, "related programmes match those programmes' pages", set(items), want)

home = pages["index"]
nodes, title, desc = common("home", home, SITE)
faq = webpage_and_faq("home", home, nodes, title, desc, SITE)
items = nodes["ItemList"]["itemListElement"]
check("home", "ItemList positions and urls", (sorted(i["url"] for i in items), [i["position"] for i in items]),
      (sorted(f"{SITE}{k}.html" for k in PROGRAMMES), [1, 2, 3, 4]))
cards = text(one(r'<section[^>]*id="programmes"[^>]*>(.*?)</section>', home))
for a, b in (("mba", "mca"), ("bba", "bca")):
    f = facts[a]
    check("home", f"{a} and {b} can share a sentence", {k: f[k] for k in ("fee", "months", "credits")},
          {k: facts[b][k] for k in ("fee", "months", "credits")})
    names = f"Online {a.upper()} and {b.upper()}"
    check("home", f"{names} in the description", f"{names}: total fee {f['fee']}, {f['months']} months, {f['credits']} credits." in desc)
    check("home", f"{names} fee answer", f"{f['fee']} for the {names}" in faq.get("What is the total fee for each programme?", ""))
    check("home", f"{names} length answer", re.search(rf"{names} take {f['months']} months .*?carry {f['credits']} credits",
          faq.get("How long are the programmes, and how many credits are they?", "")) is not None)
    for k in (a, b):
        check("home", f"{k} eligibility on its card", same_elig(facts[k]["elig"]) in same_elig(cards))
check("home", "cards mention no credit figure the programme pages lack",
      set(re.findall(r"(\d+) credits", cards)) <= {str(f["credits"]) for f in facts.values()})
check("site", "titles and descriptions are unique", len({*titles, title}) + len({*descs, desc}), 10)

nf = pages["404"]
common("404", nf, f"{SITE}404.html")
check("404", "robots", meta(nf, "robots"), "noindex")
check("404", "relative paths (break on nested URLs)", re.findall(r'\b(?:href|src|data-img)="(?![/#]|[a-z]+:)[^"]+"', nf), [])

for name in ("index",) + PROGRAMMES:
    check(name, "indexable", "noindex" not in pages[name].lower() and meta(pages[name], "robots"), "max-image-preview:large")

locs = re.findall(r"<loc>(.*?)</loc>", (root / "sitemap.xml").read_text())
check("sitemap", "exactly the canonicals", sorted(locs), sorted([SITE] + [f"{SITE}{k}.html" for k in PROGRAMMES]))

public = re.search(r"^APPROVED_FOR_PUBLIC = (True|False)$", (root / "build.py").read_text(), re.M).group(1) == "True"
rules = [line for line in (root / "robots.txt").read_text().splitlines() if line and not line.startswith("#")]
config = root / "vercel.json"
if public:
    check("launch", "robots.txt", rules, ["User-agent: *", "Allow: /", f"Sitemap: {SITE}sitemap.xml"])
    check("launch", "vercel.json is gone", config.exists(), False)
else:
    check("holding", "robots.txt", rules, ["User-agent: *", "Disallow: /"])
    routes = json.loads(config.read_text())["routes"] if config.exists() else [{}]
    check("holding", "last route masks everything", routes[-1], {"src": "/(.*)", "dest": "/holding.html"})
    check("holding", "holding page is noindex", "noindex" in (root / "holding.html").read_text())

for f in failures:
    print(f"::error::{f}")
print(f"{count} SEO checks, {len(failures)} failed. State: {'PUBLIC' if public else 'HOLDING'}")
sys.exit(bool(failures))
