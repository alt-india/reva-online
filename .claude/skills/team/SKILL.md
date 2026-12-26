---
name: team
description: Show the actual agent directory — all 32 agents, their responsibilities, models, tool permissions and current availability. Use to see who exists and who can do what.
---

# /team — Agent directory

## Read the real state, not the documentation
```bash
cd ~/Projects/reva-online
ls .claude/agents/*.md | wc -l          # expect 32
cat docs/company/agent-directory.md
```

Then verify agents are actually **callable** in this session by attempting one
delegation. The registry loads at session start: if the agent files were created
after this session began, they will not be available and you must say so plainly
rather than listing them as though they work.

## Report
- Specialists (16) and researchers (16), with model and write permission.
- Which are callable **in this session** versus merely defined on disk.
- Least-privilege posture: researchers are read-only; only `chief-of-staff`
  holds delegation; only `release-manager` merges.
- Note that nested delegation is unsupported — researchers cannot spawn agents,
  so `chief-of-staff` brokers every specialist↔researcher handoff.
