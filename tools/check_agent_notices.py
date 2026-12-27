#!/usr/bin/env python3
"""Require the complete site-status notice at the start of every agent definition.

The approval gate was once recorded only in build.py, the /golive skill and a
runbook -- none of which an agent necessarily reads. It now lives in every
agent's own system prompt. This check exists so adding a new agent, or editing
an existing one, cannot quietly drop it.
"""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
agents = sorted((root / ".claude" / "agents").glob("*.md"))
if not agents:
    print("::error::no agent definitions found")
    sys.exit(1)

NOTICE = """# ⛔ SITE STATUS — NOT LIVE

REVA University has **not approved this site for public release**. Production
serves a holding page on every path; the real site is visible only on the
protected review preview. `build.py` has `APPROVED_FOR_PUBLIC = False` and
**you must not change it** — only the CEO flips it, after university review,
via `/golive`.

Normal work continues: branch, PR, CI, independent review, merge. Merging to
`main` is safe because production is masked, so do not stop working on this
account. Nothing you do makes the site publicly visible.

Never run `vercel domains remove` — it strips the domain's ownership from the
Vercel team, and taking the site down does not require it."""
missing, malformed = [], []

for f in agents:
    text = f.read_text()
    # Frontmatter must survive any edit: name has to match the filename.
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        malformed.append(f"{f.name}: no frontmatter")
        continue
    if not text[m.end():].lstrip().startswith(NOTICE):
        missing.append(f.name)
    fm = m.group(1)
    name = next((l.split(": ", 1)[1].strip() for l in fm.splitlines()
                 if l.startswith("name:")), None)
    if name != f.stem:
        malformed.append(f"{f.name}: name is {name!r}")
    for key in ("description:", "tools:", "model:"):
        if key not in fm:
            malformed.append(f"{f.name}: missing {key}")

for n in missing:
    print(f"::error::{n} must start with the complete site-status notice")
for n in malformed:
    print(f"::error::{n}")

if missing or malformed:
    sys.exit(1)

print(f"All {len(agents)} agent definitions carry the site-status notice "
      f"and have valid frontmatter.")
