#!/usr/bin/env python3
"""Fail if any agent definition is missing the site-status notice.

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

MARKER = "SITE STATUS"
missing, malformed = [], []

for f in agents:
    text = f.read_text()
    if MARKER not in text:
        missing.append(f.name)
    # Frontmatter must survive any edit: name has to match the filename.
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        malformed.append(f"{f.name}: no frontmatter")
        continue
    fm = m.group(1)
    name = next((l.split(": ", 1)[1].strip() for l in fm.splitlines()
                 if l.startswith("name:")), None)
    if name != f.stem:
        malformed.append(f"{f.name}: name is {name!r}")
    for key in ("description:", "tools:", "model:"):
        if key not in fm:
            malformed.append(f"{f.name}: missing {key}")

for n in missing:
    print(f"::error::{n} is missing the site-status notice")
for n in malformed:
    print(f"::error::{n}")

if missing or malformed:
    sys.exit(1)

print(f"All {len(agents)} agent definitions carry the site-status notice "
      f"and have valid frontmatter.")
