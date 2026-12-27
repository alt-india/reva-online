# 0003: One launch switch, with main held and review public

**Status:** accepted · **Decided:** 2026-12-27 (`e5a328d`, `f6dfd2b`, `d08e3d7`), extended by `8caa1e8`

## Context
The site was public before the university had approved it, and the CEO told us to take it down.
Work had to continue, and the university still needed to see the real site.

## Decision
- One constant, `APPROVED_FOR_PUBLIC` in `build.py`, controls public visibility.
- `main` keeps it `False`: production serves a holding page on every path except `/robots.txt`.
- `review` keeps it `True`: the full site on a preview behind Vercel login.
- When public, `vercel.json` is deleted, which restores the URL behaviour from before the takedown.

## Alternatives rejected
- **Detaching the domains.** This was the first plan. `vercel domains remove` removes a
  domain from the team, not just the project, and Vercel does not let an agent approve it.
- **`rewrites` in `vercel.json`.** Vercel checks the filesystem before rewrites, so the real
  pages would still have been served. `routes` run first.

## Consequences
- Merging to `main` is safe while the switch is `False`, and **going live is a one-line change**.
  The [`/golive`](../../.claude/skills/golive/SKILL.md) steps exist to protect that line.
- The two branches differ on purpose. Merging `review` into `main` would publish the site.
- Since `8caa1e8` the enquiry function is masked too. Before that it could be reached while held.
- CI builds both states, so the public state is tested before anyone needs it.
