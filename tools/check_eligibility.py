#!/usr/bin/env python3
"""Fail if homepage card eligibility disagrees with PROGRAMMES in build.py.

These lines were once hand-written and MBA and MCA ended up swapped, which is a
factual error about who is allowed to apply. They are now generated, and this
check exists so a future edit cannot quietly reintroduce the drift.
"""
import html as htmllib
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(root / "build.py").read_text()

truth = {}
for blk in re.split(r'\n    code="', src)[1:]:
    code = blk[:3]
    m = re.search(r'elig=\("([^"]*)",\s*"([^"]*)"\)', blk)
    if m:
        truth[code] = " ".join(x for x in m.groups() if x).strip()

page = pathlib.Path(root / "index.html").read_text()
failures = []

for key, code in [("mca", "MCA"), ("bba", "BBA"), ("bca", "BCA")]:
    i = page.find(f'href="{key}.html" class="btn btn-line btn-sm"')
    if i == -1:
        failures.append(f"{code}: card link not found on homepage")
        continue
    m = re.search(r'<p class="card-elig">Eligibility: ([^<]*)</p>', page[max(0, i - 400):i])
    got = htmllib.unescape(m.group(1)) if m else None
    if got != truth.get(code):
        failures.append(f"{code}: card says {got!r}, PROGRAMMES says {truth.get(code)!r}")

m = re.search(r"<div><small>Eligibility</small><b>([^<]*)</b></div>", page)
got = htmllib.unescape(m.group(1)) if m else None
if got != truth.get("MBA"):
    failures.append(f"MBA featured: card says {got!r}, PROGRAMMES says {truth.get('MBA')!r}")

if failures:
    for f in failures:
        print(f"::error::eligibility mismatch - {f}")
    sys.exit(1)

print(f"Homepage eligibility matches PROGRAMMES for all {len(truth)} programmes.")
for code, crit in truth.items():
    print(f"  {code}: {crit}")
