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

## Claims found by the 2026-12-26 brand critique — all UNVERIFIED

| # | Claim | Where | Source | Status | Issue |
|---|---|---|---|---|---|
| S1 | **"75% Seats Filled"** — identical and hard-coded on all four programme pages | `build.py:516`, bar fixed at `style.css:603` | **none — no data source exists** | `UNVERIFIED` | [#7](https://github.com/alt-india/reva-online/issues/7) |
| S2 | "Free Gen AI certificate from Pearson" | `mba.html:150` | third-party partnership, unsourced | `UNVERIFIED` | [#7](https://github.com/alt-india/reva-online/issues/7) |
| S3 | "Industry mentor paired with every learner for fortnightly conversations" | homepage benefits | operations — never confirmed | `UNVERIFIED` | — |
| S4 | "FREE AI Certifications" stated three times | homepage | issuer, eligibility and exam fees all unstated | `UNVERIFIED` | — |
| S5 | Imagery presented as real REVA students via alt text | hero `index.html:144`, library `index.html:343` | provenance not established — may be stock or generated | `UNVERIFIED` | — |

S1 is not merely unsourced — it is **fixed**, so it cannot be true for four
programmes simultaneously and permanently. S5 matters because the alt text
asserts these are REVA's own students; if the images are stock, the alt text
makes a false claim to screen-reader users specifically.

## Verification progress — 2026-12-26

Attempted against primary sources. Recorded honestly, including failures.

| Entry | Finding | Source quality |
|---|---|---|
| R1 UGC entitled | REVA's own site states "UGC Entitled" and links `assets/images/documents/UGC.pdf`. **The PDF is a scanned image and could not be read** — text extraction yielded nothing. Entitlement therefore remains unconfirmed from the primary document. | Primary document located, **not yet read** |
| R1 cross-check | The official UGC DEB list lives at `deb.ugc.ac.in/Home/HEI_Prog_List` and `deb.ugc.ac.in/pdf/OLEtl2024.pdf`. Text extraction from that PDF produced **garbage** (CID-encoded fonts) — a search returning zero matches for "REVA" also returned zero for "Karnataka", "University" and every control term, so **no conclusion may be drawn from it**. | **Extraction failed — inconclusive** |
| R2 NAAC A+ | Multiple secondary sources state NAAC A+. **No primary NAAC record checked.** | Secondary only |
| I2 "two decades" | REVA Group of Institutions founded 2004; university status 2013 under the REVA University Act 2012. As of 2026 that is 22 years as a group, **13 years as a university**. The phrase attributes the predecessor group's age to the university. | Secondary — needs primary confirmation |
| O1 2.4x salary uplift | **Also published on REVA's own `online.reva.edu.in`**, in identical wording. Still no methodology, cohort, sample size or source anywhere. | Confirmed present, **still unsourced** |
| F1–F4 fees | REVA's own site shows the same figures. It does **not** state whether they are total or periodic, and lists **no** examination, registration or convocation charges. The absence of a breakdown is not evidence that none exist. | Primary for the figure, **silent on the substance** |

**Blocker:** confirming R1 and R2 against primary records requires reading two
scanned or CID-encoded PDFs. `poppler` is being installed to enable this. Until
then, recognition — the single most important claim on the site — is
**unconfirmed from any primary source**.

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
