"""Read-only smoke checks for the generated site. Run from the repository root."""

import ast
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit

PAGES = ("index.html", "mba.html", "mca.html", "bba.html", "bca.html",
         "about.html", "admissions.html", "contact.html", "404.html")
FORBIDDEN = {"aggregateRating", "review", "award", "ratingValue", "reviewCount"}
ROOT = Path.cwd()
SITE = "https://revaonline.in/"
OUTPUTS = PAGES + ("holding.html", "robots.txt", "sitemap.xml", "vercel.json")
SPECIALIZATIONS = ("finance-business-analytics", "finance-human-resource",
                   "finance-international-business", "finance-marketing",
                   "finance-operations-management", "hr-marketing")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = defaultdict(list)
        self.headings = []
        self.links = set()
        self.ids = set()
        self.in_lead = False
        self.spec_links = set()
        self.in_specs = False
        self.form_ids = set()
        self.consent = []
        self.titles = []
        self.blocks = []
        self.capture = None

    def handle_starttag(self, tag, attrs):
        a = {key: value or "" for key, value in attrs}
        self.tags[tag].append(a)
        ident = a.get("id", "")
        if ident:
            self.ids.add(ident)
        for key in ("href", "src"):
            if key in a:
                self.links.add(a[key].strip())
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append((int(tag[1]), self.getpos()[0]))
        if "specs-inline" in a.get("class", "").split():
            self.in_specs = True
        if self.in_specs and tag == "a":
            self.spec_links.add(a.get("href"))
        if tag == "form":
            self.in_lead = ident == "lead"
        if self.in_lead:
            self.form_ids.add(ident)
            if tag == "input" and ident == "consent" and a.get("type", "").lower() == "checkbox":
                self.consent.append(a)
        if tag == "title":
            self.capture = self.titles
            self.titles.append("")
        if tag == "script" and a.get("type", "").strip().lower() == "application/ld+json":
            self.capture = self.blocks
            self.blocks.append("")

    def handle_data(self, data):
        if self.capture is not None:
            self.capture[-1] += data

    def handle_endtag(self, tag):
        if tag == "div":
            self.in_specs = False
        if tag in ("script", "title"):
            self.capture = None
        if tag == "form":
            self.in_lead = False


def canonical(name):
    return SITE + ("" if name == "index.html" else name)


def canonicals(page):
    return [a.get("href") for a in page.tags["link"]
            if "canonical" in a.get("rel", "").lower().split()]


def parse(source):
    page = Page()
    page.feed(source)
    page.close()
    return page


@lru_cache(None)
def destination(path):
    return parse(path.read_text())


def check_specializations(page, check):
    tabs = [a["data-t"] for a in page.tags["button"] if "data-t" in a]
    panes = [a.get("data-t", "") for a in page.tags["div"]
             if "el-pane" in a.get("class", "").split()]
    for slug in SPECIALIZATIONS:
        check("#" + slug in page.spec_links and tabs.count(slug) == panes.count(slug) == 1,
              f"specialization #{slug} has link, tab and panel")
    js = Path("main.js").read_text()
    check(any(a.get("src", "").split("?")[0].lstrip("/") == "main.js"
              for a in page.tags["script"]) and "location.hash" in js and "hashchange" in js,
          "loads specialization hash handler")


def approved(source):
    flags = re.findall(r"^APPROVED_FOR_PUBLIC = (True|False)$", source, re.M)
    if len(flags) != 1:
        raise ValueError("expected one literal APPROVED_FOR_PUBLIC assignment")
    return flags[0] == "True"


def check_identity(source, public):
    page = parse(source)
    holding = "This site is not yet available." in source
    if public:
        return (not holding and canonicals(page) == [SITE] and
                len(page.tags["h1"]) == 1 and "lead" in page.ids and
                page.titles == destination(ROOT / "index.html").titles)
    return (holding and page.titles == ["REVA University Online"] and
            "<h1>REVA University Online</h1>" in source and
            not canonicals(page) and not page.tags["script"] and
            any(a.get("name") == "robots" and "noindex" in a.get("content", "")
                for a in page.tags["meta"]))


def check_release(folder, public, measurement, check):
    config = folder / "vercel.json"
    if public:
        check(not config.exists() and not config.is_symlink(), "no holding routes or vercel.json")
        check(Path("api/lead.js").is_file(), "lead function available without route override")
    else:
        routes = [{"src": r"^/robots\.txt$", "dest": "/robots.txt"},
                  {"src": "/(.*)", "dest": "/holding.html"}]
        actual = json.loads(config.read_text())
        check(actual == {"routes": routes}, "only robots.txt bypasses holding")
        for path in ("/", "/mba.html", "/api/lead", "/api/lead/", "/nested/missing"):
            target = next((r.get("dest") for r in actual["routes"]
                           if re.fullmatch(r["src"], path) and "POST" in r.get("methods", ["POST"])), None)
            check(target == "/holding.html", f"POST {path} masked")

    policy = ["User-agent: *"] + (["Allow: /", "Sitemap: " + SITE + "sitemap.xml"]
                                  if public else ["Disallow: /"])
    lines = (folder / "robots.txt").read_text().splitlines()
    check([s.strip() for s in lines if s.strip() and not s.startswith("#")] == policy,
          "robots matches approval")
    tree = ET.parse(folder / "sitemap.xml")
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    urls = [e.text for e in tree.findall(f"{ns}url/{ns}loc")]
    check(tree.getroot().tag == ns + "urlset" and
          sorted(urls) == sorted(map(canonical, PAGES[:-1])), "exact sitemap URLs")
    for filename in PAGES + ("holding.html",):
        html = (folder / filename).read_text()
        if filename == "holding.html":
            check(check_identity(html, False), "holding identity and noindex")
        else:
            page = parse(html)
            check(canonicals(page) == [canonical(filename)], filename + " exact canonical")
            if public and filename != "404.html":
                check(not any(a.get("name") == "robots" and "noindex" in a.get("content", "").lower()
                              for a in page.tags["meta"]), filename + " indexable")
        if public and measurement and filename != "holding.html":
            ok = ("googletagmanager.com/gtag/js?id=" + measurement in html and
                  "gtag('config','" + measurement + "'" in html)
        else:
            ok = not re.search(r"googletagmanager|google-analytics|gtag\s*\(|fbq\s*\(|connect\.facebook", html, re.I)
        check(ok, filename + " analytics policy")


def check_builds(check):
    source = Path("build.py").read_text()
    current = approved(source)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for item in ("home.html", "electives.py", "site_pages.py"):
            shutil.copyfile(item, folder / item)

        def build(code):
            (folder / "build.py").write_text(code)
            subprocess.run([sys.executable, "-B", "build.py"], cwd=folder, check=True)

        build(source)
        configured = next(ast.literal_eval(node.value) for node in ast.parse(source).body
                          if isinstance(node, ast.Assign) and
                          any(getattr(t, "id", None) == "GA4_MEASUREMENT_ID" for t in node.targets))
        check_release(folder, current, configured, check)
        for filename in OUTPUTS:
            local, fresh = Path(filename), folder / filename
            expected = filename != "vercel.json" or not current
            ok = (local.is_file() and fresh.is_file() and local.read_bytes() == fresh.read_bytes()
                  if expected else not local.exists() and not fresh.exists())
            check(ok and not local.is_symlink(), filename + " matches clean build including absence")

        # Build held first so public mode must actively remove a stale mask.
        for public, measurement in ((False, "G-OFFLINE123"), (True, ""), (True, "G-OFFLINE123")):
            code = re.sub(r"^APPROVED_FOR_PUBLIC = .*", f"APPROVED_FOR_PUBLIC = {public}", source, flags=re.M)
            code, count = re.subn(r"^GA4_MEASUREMENT_ID = .*", f'GA4_MEASUREMENT_ID = "{measurement}"',
                                  code, flags=re.M)
            check(count == 1, "configured temporary analytics fixture")
            build(code)
            check_release(folder, public, measurement, check)


def resolves(name, link):
    try:
        url = urlsplit(urljoin("https://revaonline.in/" + name, link))
        if url.scheme not in ("http", "https") or url.hostname not in (
            "revaonline.in", "www.revaonline.in"
        ):
            return True  # External or non-file URL.
        path = (ROOT / unquote(url.path).lstrip("/")).resolve()
        if path.is_dir():
            path = (path / "index.html").resolve()
        if ROOT not in path.parents or not path.is_file():
            return False
        if not url.fragment or path.suffix != ".html":
            return True
        fragment = unquote(url.fragment)
        if path == ROOT / "mba.html" and fragment in SPECIALIZATIONS:
            return True  # The six tab targets are checked separately.
        return fragment in destination(path).ids
    except (ValueError, OSError, RuntimeError):
        return False


def reject_constant(value):
    raise ValueError("invalid JSON constant " + value)


def check_page(name, source, check):
    page = parse(source)
    if name == "mba.html":
        check_specializations(page, check)
    tags = page.tags
    for tag in ("h1", "main", "nav", "header"):
        count = len(tags[tag])
        check(count == 1, f"exactly one <{tag}> (found {count})")
    check(page.headings and page.headings[0][0] == 1, "first heading is h1")
    jumps = [f"h{a} to h{b} at line {line}"
             for (a, _), (b, line) in zip(page.headings, page.headings[1:]) if b > a + 1]
    check(not jumps, "no skipped heading levels", jumps)
    check(any(a.get("lang", "").strip() for a in tags["html"]), "html language")
    for key in ("viewport", "description"):
        check(any(a.get("name", "").lower() == key and a.get("content", "").strip()
                  for a in tags["meta"]), key + " meta")
    check(any(t.strip() for t in page.titles), "non-empty title")
    check(any("canonical" in a.get("rel", "").lower().split() and a.get("href", "").strip()
              for a in tags["link"]), "canonical link")
    check(len(page.blocks) == 1, f"exactly one JSON-LD block (found {len(page.blocks)})")
    for i, block in enumerate(page.blocks, 1):
        keys = set()

        def collect_keys(obj):
            keys.update(obj)
            return obj

        try:
            json.loads(block, object_hook=collect_keys, parse_constant=reject_constant)
        except (ValueError, RecursionError) as exc:
            check(False, f"JSON-LD {i} parses ({exc})")
        else:
            check(True, f"JSON-LD {i} parses")
            banned = sorted(keys & FORBIDDEN)
            check(not banned, f"JSON-LD {i} has no forbidden keys", banned)

    check(any("skip-link" in a.get("class", "").split() and a.get("href", "").startswith("#")
              and unquote(a["href"][1:]) in page.ids for a in tags["a"]), "skip link targets an id")
    missing = [a.get("src", "(no src)") for a in tags["img"] if "alt" not in a]
    check(not missing, "all images have alt", missing)
    srcset = [entry.split()[0] for a in tags["img"] for entry in a.get("srcset", "").split(",") if entry.strip()]
    missing = [file for file in srcset if not Path(file.lstrip("/")).exists()]
    check(not missing, "srcset files exist", missing)
    eager = [a for a in tags["img"] if a.get("loading", "").lower() != "lazy"]
    check(len(eager) <= 2, f"at most two non-lazy images (found {len(eager)})")
    unexpected = [a.get("src", "(no src)") for a in eager
                  if a.get("fetchpriority", "").lower() != "high" and "knot" not in a.get("class", "").split()]
    check(not unexpected, "only hero images are non-lazy", unexpected)
    broken = sorted(link for link in page.links if not resolves(name, link))
    check(not broken, "internal files and fragments resolve", broken)
    check(len(page.consent) == 1, "one consent checkbox in #lead")
    for checkbox in page.consent:
        check(checkbox.get("name", "").strip(), "consent has a name")
        check("checked" not in checkbox, "consent starts unchecked")
    check("failed" in page.form_ids, "failure panel #failed in #lead")
    check("ok" in page.form_ids, "success panel #ok in #lead")
    check("script.google.com" not in source, "no literal lead endpoint host")


def main():
    passed = failed = 0

    def check(ok, reason, details=()):
        nonlocal passed, failed
        if ok:
            passed += 1
        else:
            failed += 1
        suffix = " — " + ", ".join(details) if details else ""
        print("PASS" if ok else "FAIL", name, reason + suffix)

    name = "release"
    check_builds(check)
    for name in PAGES:
        if Path(name).is_file():
            check_page(name, Path(name).read_text(), check)

    print(f"\n{passed + failed} checks: {passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--uptime":
        public = approved(Path("build.py").read_text())
        print("expected", "public" if public else "holding")
        raise SystemExit(0 if check_identity(Path(sys.argv[2]).read_text(), public) else 1)
    raise SystemExit(main())
