#!/usr/bin/env python3
"""Compare search metadata and JSON-LD with what each built page visibly says.

The chain is: each programme page's facts bar and credit tables must equal
PROGRAMMES in build.py, then every other statement of a fact (metadata, JSON-LD,
FAQ answers, homepage cards, related links) must equal that programme's facts.
Only the PROGRAMMES data is taken from build.py, none of the text it generates,
so a bug in the generator cannot agree with itself. Launch files are checked for
whichever state was built.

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

SITE = "https://revaonline.in/"
PROGRAMMES = ("mba", "mca", "bba", "bca")
INFO = {"about": "AboutPage", "admissions": None, "contact": "ContactPage"}
ap = argparse.ArgumentParser()
ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
root = ap.parse_args().root.resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
import build  # noqa: E402  (the build.py under test, which --root may move)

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


def criterion(s):
    """One spelling per eligibility rule, so wording may differ but the rule may not.

    "Bachelor's Degree (Min. 50%)" and "a bachelor's degree with a minimum of 50%"
    match; 60%, or a rule with the percentage missing, does not.
    """
    s = re.sub(r"\(min\. (\d+%)\)", r"with a minimum of \1", s.lower().replace("/", " or "))
    s = re.sub(r"\b(?:a|an)\b", " ", s).replace("equivalent qualification", "equivalent")
    return " ".join(s.split()).rstrip(".")


def by_code(pattern, said):
    """{'MBA': facts, 'MCA': facts} from a sentence naming "Online MBA and MCA".

    A programme stated twice is reported as a conflict instead of overwritten.
    """
    out = {}
    for m in re.finditer(pattern, said):
        found = m.groupdict()
        for code in found.pop("codes").split(" and "):
            out[code] = tuple(found.values()) if code not in out else "stated twice"
    return out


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
    for link in org.get("sameAs", []) + nodes["CollegeOrUniversity"].get("sameAs", []):
        check(name, f"{link} is linked on the page", f'href="{link}"' in source)
    return nodes, title, desc


def webpage(name, source, nodes, title, desc, canonical):
    page = nodes["WebPage"]
    check(name, "WebPage url, name, description", (page["url"], page["name"], page["description"]), (canonical, title, desc))
    check(name, "description length 110 to 160", 110 <= len(desc) <= 160 or len(desc))
    check(name, "WebPage image equals og:image", page["primaryImageOfPage"]["url"], meta(source, "og:image"))


def breadcrumb(name, source, nodes, depth):
    trail = [(text(t), h) for h, t in re.findall(r'(?:<a href="([^"]*)">)?([^<>/]+)(?:</a>)?(?: / |$)', one(r'<p class="crumb">(.*?)</p>', source))]
    items = nodes["BreadcrumbList"]["itemListElement"]
    check(name, "breadcrumb equals the visible trail", [(i["name"], i.get("item", "").replace(SITE, "/")) for i in items], trail)
    check(name, "breadcrumb positions", [i["position"] for i in items], list(range(1, depth + 1)))


def webpage_and_faq(name, source, nodes, title, desc, canonical):
    webpage(name, source, nodes, title, desc, canonical)
    visible = [(text(q), text(a)) for q, a in re.findall(
        r"<details[^>]*><summary>(.*?)</summary>(.*?)</details>", one(r'<section class="faq" id="faq">(.*?)</section>', source), re.S)]
    marked = [(q["name"], q["acceptedAnswer"]["text"]) for q in nodes["FAQPage"]["mainEntity"]]
    check(name, "FAQPage equals visible FAQ", marked, visible)
    check(name, "FAQ is not empty", len(visible) > 0)
    check(name, "duplicate FAQ questions", len(visible) - len({q for q, _ in visible}), 0)
    return dict(visible)


pages = {n: (root / f"{n}.html").read_text(encoding="utf-8") for n in ("index", "404", *PROGRAMMES, *INFO)}
facts, titles, descs = {}, [], []

for key in PROGRAMMES:
    source, url, code = pages[key], f"{SITE}{key}.html", key.upper()
    nodes, title, desc = common(key, source, url)
    faq = webpage_and_faq(key, source, nodes, title, desc, url)
    titles.append(title)
    descs.append(desc)

    bar = one(r'<div class="facts-bar">(.*?)<div class="adm-open">', source)
    fact = {label: text(one(rf"<small>{label}</small>(.*?)</div>", bar)) for label in ("Duration", "Eligibility", "Total programme fee")}
    fee = one(r"(₹[\d,]+)", fact["Total programme fee"])
    months, sems = re.findall(r"\d+", fact["Duration"])
    credits = sum(int(n) for n in re.findall(r"Total Credits</td><td>(\d+)</td>", source))
    facts[key] = dict(fee=fee, months=months, sems=sems, credits=str(credits), elig=criterion(fact["Eligibility"]))
    d = build.PROGRAMMES[key]
    check(key, "facts on the page equal PROGRAMMES", facts[key], dict(
        fee=d["fee"], months=digits(d["duration"][0]), sems=digits(d["duration"][1]),
        credits=str(sum(sem[2] for sem in d["sems"])), elig=criterion(" ".join(d["elig"]))))
    tables = re.findall(r'<table class="ctable">(.*?)</table>', source, re.S)
    check(key, "one credit table per semester", len(tables), int(sems))
    for n, table in enumerate(tables, 1):
        rows = [int(c) for c in re.findall(r"<tr><td>\d+</td><td>[^<]*</td><td>(\d+)</td></tr>", table)]
        check(key, f"semester {n} course credits add up to its total", [str(sum(rows))],
              re.findall(r"Total Credits</td><td>(\d+)</td>", table))
    check(key, "credits in the curriculum intro", f"{credits} credits in total." in text(source))

    p = nodes["EducationalOccupationalProgram"]
    check(key, "programme is also a Course", nodes.get("Course") is p)
    check(key, "name", p["name"], f"Online {code}")
    h1 = one(r"<h1[^>]*>(.*?)</h1>", source)
    check(key, "h1 names the programme", text(h1).startswith(f"Online {code} "))
    check(key, "credential equals the full name in h1", p["educationalCredentialAwarded"].replace(f" ({code})", ""), text(one(r"<span[^>]*>(.*?)</span>", h1)))
    check(key, "description is the visible intro", p["description"], text(one(r'<p class="sub">(.*?)</p>', source)))
    check(key, "credits", p["numberOfCredits"], credits)
    check(key, "duration", p["timeToComplete"], f"P{months}M")
    check(key, "prerequisites", criterion(p["programPrerequisites"]), facts[key]["elig"])
    check(key, "price", (p["offers"]["price"], p["offers"]["priceCurrency"]), (digits(fee), "INR"))
    check(key, "url", (p["url"], p["offers"]["url"]), (url, url))

    breadcrumb(key, source, nodes, 3)

    answers = {k: faq.get(q, "") for k, q in dict(
        fee=f"What is the total fee for the Online {code}?", elig=f"Who is eligible for the Online {code}?",
        length=f"What is the duration of the Online {code}, and how many credits does it carry?").items()}
    for where, said in (("description", desc), ("fee answer", answers["fee"])):
        check(key, f"{where} fee", re.findall(r"₹[\d,]*\d", said), [fee])
    check(key, "fee answer semesters", f"all {sems} semesters" in answers["fee"])
    check(key, "length answer", re.findall(r"\d+", answers["length"]), [months, sems, str(credits)])
    check(key, "description months and credits", f"{months} months, {credits} credits" in desc)
    check(key, "description eligibility", criterion(one(r"Eligibility: (.*)$", desc)), facts[key]["elig"])
    check(key, "eligibility answer", criterion(one(r"^Applicants require (.*)$", answers["elig"])), facts[key]["elig"])

related = {k: re.findall(r'<li><a href="(\w+)\.html"><b>Online (\w+)</b><span>(\d+) Months · (\d+) credits · (₹[\d,]+) total fee',
                         one(r'<section class="related">(.*?)</section>', pages[k])) for k in PROGRAMMES}
for key, items in related.items():
    want = {(k, k.upper(), facts[k]["months"], facts[k]["credits"], facts[k]["fee"]) for k in PROGRAMMES if k != key}
    check(key, "related programmes match those programmes' pages", set(items), want)

# About, Admissions and Contact: the same metadata rules, and only the FAQ each one shows.
for key, kind in INFO.items():
    source, url = pages[key], f"{SITE}{key}.html"
    nodes, page_title, page_desc = common(key, source, url)
    has_faq = 'id="faq"' in source
    (webpage_and_faq if has_faq else webpage)(key, source, nodes, page_title, page_desc, url)
    check(key, "FAQPage only where a FAQ is shown", "FAQPage" in nodes, has_faq)
    check(key, "page type", kind is None or nodes.get(kind) is nodes["WebPage"])
    breadcrumb(key, source, nodes, 2)
    titles.append(page_title)
    descs.append(page_desc)

cards = re.findall(r'<article class="fee-card.*?</article>', pages["admissions"], re.S)
check("admissions", "one fee card per programme", len(cards), len(PROGRAMMES))
for key in PROGRAMMES:
    card = "".join(c for c in cards if f'href="{key}.html"' in c)
    said = {text(t): text(v) for t, v in re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", card)}
    check("admissions", f"{key} card facts", (said.get("Total programme fee"), digits(said.get("Duration", "")), said.get("Credits"), criterion(said.get("Eligibility", ""))),
          tuple(facts[key][x] for x in ("fee", "months", "credits", "elig")))

home = pages["index"]
nodes, title, desc = common("home", home, SITE)
faq = webpage_and_faq("home", home, nodes, title, desc, SITE)
items = nodes["ItemList"]["itemListElement"]
check("home", "ItemList positions and urls", (sorted(i["url"] for i in items), [i["position"] for i in items]),
      (sorted(f"{SITE}{k}.html" for k in PROGRAMMES), [1, 2, 3, 4]))

# Homepage: each programme's own card, and its own entry in every shared sentence.
articles = re.findall(r"<article.*?</article>", one(r'<section[^>]*id="programmes"[^>]*>(.*?)</section>', home), re.S)
for key in PROGRAMMES:
    own = [text(a) for a in articles if f'href="{key}.html"' in a]
    check("home", f"{key} has one card", len(own), 1)
    card = " ".join(own)
    f = facts[key]
    check("home", f"{key} card months", re.findall(r"(\d+) months", card), [f["months"]])
    check("home", f"{key} card credits", re.findall(r"(\d+) credits", card), [f["credits"]])
    check("home", f"{key} card fee", re.findall(r"₹[\d,]*\d", card), [f["fee"]])
    stated = [text(x) for a in articles if f'href="{key}.html"' in a
              for x in re.findall(r"Eligibility: ([^<]*)<|<small>Eligibility</small><b>([^<]*)<", a) for x in x if x]
    check("home", f"{key} card eligibility", [criterion(x) for x in stated], [f["elig"]])

CODES = r"(?P<codes>[A-Z]{3}(?: and [A-Z]{3})*)"
for where, said, pattern, fields in (
    ("description", desc, rf"Online {CODES}: total fee (?P<fee>₹[\d,]*\d), (?P<m>\d+) months, (?P<c>\d+) credits\.", ("fee", "months", "credits")),
    ("fee answer", faq.get("What is the total fee for each programme?", ""), rf"(?P<fee>₹[\d,]*\d) for the Online {CODES}", ("fee",)),
    ("eligibility answer", faq.get("Who is eligible to apply?", ""), rf"Online {CODES}: (?P<elig>.*?)\.(?= Online |$)", ("elig",)),
    ("length answer", faq.get("What is the duration of each programme, and how many credits does it carry?", ""),
     rf"Online {CODES} take (?P<m>\d+) months across (?P<s>\d+) semesters and carry (?P<c>\d+) credits each\.", ("months", "sems", "credits")),
):
    got = by_code(pattern, said)
    if fields == ("elig",):
        got = {c: tuple(map(criterion, v)) for c, v in got.items()}
    for key in PROGRAMMES:
        check("home", f"{key} in the {where}", got.get(key.upper()), tuple(facts[key][x] for x in fields))
    check("home", f"{where} names only real programmes", sorted(got), sorted(k.upper() for k in PROGRAMMES))
check("site", "titles and descriptions are unique", len({*titles, title}) + len({*descs, desc}), 2 * (1 + len(PROGRAMMES) + len(INFO)))

nf = pages["404"]
common("404", nf, f"{SITE}404.html")
check("404", "robots", meta(nf, "robots"), "noindex")
check("404", "relative paths (break on nested URLs)", re.findall(r'\b(?:href|src|data-img)="(?![/#]|[a-z]+:)[^"]+"', nf), [])

for name in ("index", *PROGRAMMES, *INFO):
    check(name, "indexable", "noindex" not in pages[name].lower() and meta(pages[name], "robots"), "max-image-preview:large")

locs = re.findall(r"<loc>(.*?)</loc>", (root / "sitemap.xml").read_text())
check("sitemap", "exactly the canonicals", sorted(locs), sorted([SITE] + [f"{SITE}{k}.html" for k in (*PROGRAMMES, *INFO)]))

public = build.APPROVED_FOR_PUBLIC
rules = [line for line in (root / "robots.txt").read_text().splitlines() if line and not line.startswith("#")]
config = root / "vercel.json"
if public:
    check("launch", "robots.txt", rules, ["User-agent: *", "Allow: /", f"Sitemap: {SITE}sitemap.xml"])
    check("launch", "vercel.json is gone", config.exists(), False)
else:
    check("holding", "robots.txt", rules, ["User-agent: *", "Disallow: /"])
    # The whole file, in order: an extra or earlier route could expose a page.
    check("holding", "vercel.json", json.loads(config.read_text()) if config.exists() else None, {"routes": [
        {"src": r"^/robots\.txt$", "dest": "/robots.txt"},
        {"src": "/(.*)", "dest": "/holding.html"},
    ]})
    check("holding", "holding page is noindex", "noindex" in (root / "holding.html").read_text())

for f in failures:
    print(f"::error::{f}")
print(f"{count} SEO checks, {len(failures)} failed. State: {'PUBLIC' if public else 'HOLDING'}")
sys.exit(bool(failures))
