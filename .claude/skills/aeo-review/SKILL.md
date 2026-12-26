---
name: aeo-review
description: Audit search accessibility and answer-engine readiness — metadata, structured data, crawlability, internal linking, canonicals, sitemap and robots. Use for discoverability work.
---

# /aeo-review

Agent: `aeo-expert`.

## Always separate these two classes — never conflate them
- **ESTABLISHED** — crawlability, valid schema, canonicals, internal linking,
  page speed. Documented in Google Search Central and schema.org. Low risk.
- **EXPERIMENTAL** — what makes an answer engine cite a source. Largely
  unverified. A hypothesis, and must be labelled as one.

Presenting a hypothesis as a known mechanism is the main failure mode here.

## Checklist
- [ ] Unique, accurate title and meta description per page
- [ ] Canonical URLs correct and self-consistent
- [ ] `robots.txt` exists and blocks nothing important
- [ ] `sitemap.xml` exists, valid, canonical URLs only
- [ ] All structured data validates with **zero errors** — attach validator output
- [ ] No schema property asserts anything absent from the claims register
- [ ] No review, rating or award markup unless genuinely sourced
- [ ] Headings form a real outline
- [ ] Descriptive internal anchors, not "click here"
- [ ] Entity naming identical across every page
- [ ] Every recommendation labelled ESTABLISHED or EXPERIMENTAL

## Known current state
`robots.txt` and `sitemap.xml` both **404 in production**. Metadata exists;
canonical URLs are missing from all five pages.

## Never
Guarantee rankings or AI citations. Add schema misdescribing a page, invented
review markup, fabricated FAQ entries, hidden text or keyword stuffing. Invent
traffic, impression or citation metrics — no free tool provides them. Write `UNKNOWN`.
