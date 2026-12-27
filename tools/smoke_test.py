"""Read-only smoke checks for the generated site. Run from the repository root."""

import json
import xml.etree.ElementTree as ET
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

PAGES = ("index.html", "mba.html", "mca.html", "bba.html", "bca.html", "404.html")
FORBIDDEN = {"aggregateRating", "review", "award", "ratingValue", "reviewCount"}
ROOT = Path.cwd()


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = defaultdict(list)
        self.headings = []
        self.links = set()
        self.ids = set()
        self.in_lead = False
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
        if tag in ("script", "title"):
            self.capture = None
        if tag == "form":
            self.in_lead = False


def resolves(name, link):
    try:
        url = urlsplit(urljoin("https://onlinereva.in/" + name, link))
        if url.scheme not in ("http", "https") or url.hostname not in (
            "onlinereva.in", "www.onlinereva.in"
        ):
            return True  # External or non-file URL.
        path = (ROOT / unquote(url.path).lstrip("/")).resolve()
        if path.is_dir():
            path = (path / "index.html").resolve()
        return ROOT in path.parents and path.is_file()
    except (ValueError, OSError, RuntimeError):
        return False


def reject_constant(value):
    raise ValueError("invalid JSON constant " + value)


def check_page(name, source, check):
    page = Page()
    page.feed(source)
    page.close()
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
    eager = [a for a in tags["img"] if a.get("loading", "").lower() != "lazy"]
    check(len(eager) <= 2, f"at most two non-lazy images (found {len(eager)})")
    unexpected = [a.get("src", "(no src)") for a in eager
                  if a.get("fetchpriority", "").lower() != "high" and "knot" not in a.get("class", "").split()]
    check(not unexpected, "only hero images are non-lazy", unexpected)
    broken = sorted(link for link in page.links if not resolves(name, link))
    check(not broken, "internal href/src files exist", broken)
    check(len(page.consent) == 1, "one consent checkbox in #lead")
    for checkbox in page.consent:
        check(checkbox.get("name", "").strip(), "consent has a name")
        check("checked" not in checkbox, "consent starts unchecked")
    check("failed" in page.form_ids, "failure panel #failed in #lead")
    check("ok" in page.form_ids, "success panel #ok in #lead")
    check("script.google.com" not in source, "no literal lead endpoint host")


def absolute_https(value):
    try:
        url = urlsplit(value)
        _ = url.port  # Validate any explicit port.
        return url.scheme == "https" and url.hostname and not any(c.isspace() for c in value)
    except ValueError:
        return False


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

    for name in PAGES + ("sitemap.xml", "robots.txt"):
        try:
            source = Path(name).read_text(encoding="utf-8")
            if name == "robots.txt":
                check(source.strip(), "exists and is non-empty")
            elif name == "sitemap.xml":
                root = ET.fromstring(source)
                check(True, "parses as XML")
                locations = [(e.text or "").strip() for e in root.iter()
                             if e.tag.split("}")[-1] == "loc"]
                check(locations, "contains loc elements")
                for i, value in enumerate(locations, 1):
                    valid = absolute_https(value)
                    check(valid, f"loc {i} is absolute HTTPS", [] if valid else [repr(value)])
            else:
                check_page(name, source, check)
        except (OSError, ValueError, ET.ParseError, AssertionError) as exc:
            check(False, f"cannot read or parse file ({exc})")

    print(f"\n{passed + failed} checks: {passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
