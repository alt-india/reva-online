# Claims Register — source of truth for every factual assertion
**Owner:** `academic-counsellor` · **Created:** 2026-12-26 · **Status:** incomplete

Every factual claim the website makes must appear here with a verifiable source.
A claim that is not in this register, or is marked `UNVERIFIED`, **must not
appear on the site**. No agent may add, soften or invent an entry.

This register was created by extracting the claims **currently live** on the
site. Extraction is complete for the homepage; source verification has **not**
begun. Nothing below should be treated as verified merely because it is live.

## Status values
| Status | Meaning |
|---|---|
| `VERIFIED` | Traced to an official source, with URL and date |
| `UNVERIFIED` | Live on the site, no source confirmed yet — **liability** |
| `DISPUTED` | Source contradicts the claim as written |
| `WITHDRAWN` | Removed from the site pending verification |

---

## Recognition and accreditation

| # | Claim | Where | Source | URL | Verified | Status |
|---|---|---|---|---|---|---|
| R1 | "UGC Entitled" / "UGC-entitled online degree" | homepage hero, meta description, all programme pages | REVA / UGC-DEB official list | — | — | `UNVERIFIED` |
| R2 | "NAAC A+ accredited" | homepage hero, about section | NAAC institutional grading | — | — | `UNVERIFIED` |
| R3 | "AICTE-approved MCA programme" | MCA meta description | AICTE approval record | — | — | `UNVERIFIED` |
| R4 | "internationally evaluated by WES" | homepage | WES institution record | — | — | `UNVERIFIED` |
| R5 | "in accordance with UGC regulations" | FAQ | UGC ODL regulations (state version and date) | — | — | `UNVERIFIED` |

**These five are the highest-consequence claims on the site.** Recognition is
the single question this audience cares most about, and a wrong statement
harms a student who enrols on the strength of it. Verify against UGC-DEB and
NAAC primary records, not against REVA's own marketing restatement.

## Institutional facts

| # | Claim | Where | Source | URL | Verified | Status |
|---|---|---|---|---|---|---|
| I1 | "16,000+ on-campus students" | homepage about | REVA official | — | — | `UNVERIFIED` |
| I2 | "two decades of academic rigour" | homepage about | REVA founding date | — | — | `UNVERIFIED` |

Note on I2: REVA University was granted university status relatively recently.
"Two decades" may refer to predecessor institutions. If the university's own
founding date does not support twenty years, this phrasing is misleading even
if technically defensible through a predecessor body. Check before keeping it.

## Fees

| # | Claim | Where | Source | URL | Verified | Status |
|---|---|---|---|---|---|---|
| F1 | Online MBA — ₹1,40,000 | homepage, mba.html | REVA official fee schedule | — | — | `UNVERIFIED` |
| F2 | Online MCA — ₹1,40,000 | homepage, mca.html | REVA official fee schedule | — | — | `UNVERIFIED` |
| F3 | Online BBA — ₹1,30,000 | homepage, bba.html | REVA official fee schedule | — | — | `UNVERIFIED` |
| F4 | Online BCA — ₹1,30,000 | homepage, bca.html | REVA official fee schedule | — | — | `UNVERIFIED` |

**Unresolved and student-critical:** these figures are presented without
stating whether they are total programme fees or per-year, whether examination,
registration, convocation or re-attempt charges are extra, whether instalments
are available, and which intake they apply to. A working professional deciding
whether they can afford this cannot answer "how much will I actually pay?" from
the current page. See issue tracker.

## Outcome claims — ⚠ immediate attention required

| # | Claim | Where | Source | URL | Verified | Status |
|---|---|---|---|---|---|---|
| O1 | **"2.4x average salary uplift within 2 years"** | homepage hero float-stat (`index.html:145`) and benefits badge (`index.html:282`) | none found | — | — | `UNVERIFIED` |

This is a quantified employment-outcome claim published twice on the homepage
with **no source, no methodology, no cohort definition, no sample size and no
time period beyond "within 2 years of graduation"**. It is the most specific
promise on the site and the least substantiated.

Three separate problems:
1. **Student trust.** This audience is specifically sceptical of online-degree
   marketing. An unsourced multiplier is the exact signal that triggers that
   scepticism.
2. **Regulatory exposure.** Quantified outcome claims in Indian education
   advertising attract scrutiny from UGC and from advertising-standards bodies.
3. **Our own operating rules.** `CLAUDE.md` and the CEO brief both prohibit
   unsupported employment outcome claims. This predates the organisation, but
   it is now our responsibility.

**Recommendation:** withdraw or substantiate before any further marketing work
builds on it. If a real study exists, publish the methodology alongside the
number. If it does not, the claim must come down — a site cannot ask students
for trust while making a promise it cannot evidence.

## Programme structure

| # | Claim | Where | Source | URL | Verified | Status |
|---|---|---|---|---|---|---|
| P1 | MBA — 24 months, 96 credits | homepage, mba.html | REVA curriculum | — | — | `UNVERIFIED` |
| P2 | MCA — 24 months, 96 credits | homepage, mca.html | REVA curriculum | — | — | `UNVERIFIED` |
| P3 | BBA — 36 months, 120 credits | homepage, bba.html | REVA curriculum | — | — | `UNVERIFIED` |
| P4 | BCA — 36 months, 120 credits | homepage, bca.html | REVA curriculum | — | — | `UNVERIFIED` |
| P5 | MBA specialisations as listed in `MBA_SPECS` | mba.html | REVA programme list | — | — | `UNVERIFIED` |

## How to verify an entry
1. Find the **primary** source — REVA official, UGC-DEB, NAAC, AICTE or WES.
   A competitor, aggregator or listing site restating a regulation is not a source.
2. Record the exact URL and the date you accessed it.
3. Record which programme and intake the claim applies to — fees and approvals
   are intake-specific and go stale.
4. Set a review date. Recognition and fee claims must be rechecked each intake.
5. If the source contradicts the live wording, mark `DISPUTED` and raise an
   issue immediately. Do not quietly reword the site to fit.

## Rule
Never delete an `UNVERIFIED` entry to make a page shippable. The register
exists to make missing evidence visible, not to be tidied away.
