# Online degree providers: how they present fees, eligibility, recognition and enquiry

**Observed:** 2026-12-27, about 14:50 to 15:00 UTC · **Role:** product-manager-researcher
**Status:** awaiting independent review

## Research question
How do comparable Indian online degree sites present fees, eligibility,
recognition, enquiry forms and their mobile layout, and what should change here?

## Executive summary
Most of the pages we opened give a whole-programme price and a per-period price,
and several state the charges on top. Our programme pages give one figure without
saying it is the total. Recognition is missing from our programme heroes, and on
a phone our fee sits below a decorative portrait. All three can be fixed with
facts we already hold. This shows what competitors display. It does not show what
works, or how REVA students behave.

## Method and limits
- Public pages only, one visit each, in headless Chrome emulating a 390x844 phone.
  No real device was used. No form was submitted.
- Manipal (`www.onlinemanipal.com`, S13) returned HTTP 403 to every request, so it
  is **not covered**. Chandigarh University and UPES were added in its place.
- Mostly MBA pages. Prices change often: several were tied to dated offers.
- Prices are what each page displayed, not verified charges.

## Sources, all accessed 2026-12-27
| ID | URL |
|---|---|
| S1 | https://amityonline.com/ |
| S2 | https://amityonline.com/master-of-business-administration-online |
| S3 | https://onlinejain.com/online-mba |
| S4 | https://onlinejain.com/fees |
| S5 | https://online.nmims.edu/ |
| S6 | https://online.nmims.edu/programs/hub/mba-online |
| S7 | https://www.lpuonline.com/online-mba-course |
| S8 | https://www.lpuonline.com/approval-and-recognitions |
| S9 | https://www.onlinecu.in/online-mba.php |
| S10 | https://www.onlinecu.in/recognitions-approvals.php |
| S11 | https://upesonline.ac.in/ |
| S12 | https://upesonline.ac.in/online-mba-courses |
| S13 | https://www.onlinemanipal.com/ (403, not read) |
| S14 | https://online.reva.edu.in/mba (the official site, for comparison) |

## Observed

### Fees (MBA)
| Provider | Whole programme | Per period | Stated extras | Source |
|---|---|---|---|---|
| Amity | ₹2,07,000 paid once, against ₹2,25,000 | ₹1,06,880 a year; ₹56,300 a semester; ₹8,906 a month for 24 months | None seen in the text read | S2 |
| Jain (Finance) | ₹1,60,000, the same on every plan | ₹80,000 a year; ₹40,000 a semester; EMI from ₹6,917 a month | ₹2,500 registration; ₹3,000 a year examination | S4 |
| NMIMS | ₹1,96,000 paid in full | ₹1,05,000 a year; ₹55,000 a semester | ₹1,200 processing; ₹800 per subject per exam attempt; ₹800 project; late fees | S6 |
| LPU | Not seen in the default view; a "Lumpsum" option exists | ₹40,400 a semester, against ₹50,000, "valid until 31st Dec '26" | ₹1,000 registration; ₹2,000 a semester examination fee is included | S7 |
| Chandigarh | ₹1,90,400, against ₹2,38,000 | ₹95,200 a year; ₹47,600 a semester. The page also shows ₹43,781 a semester | None seen in the text read | S9 |
| UPES | No price found in the text read | none found | none found | S12 |

Jain has a separate fees page with a calculator for degree, specialisation and
payment plan, and answers "What do I pay apart from the program fee?" (S4).

### Eligibility (MBA)
| Provider | What is stated | Source |
|---|---|---|
| Amity | Any graduate with at least 40%; below that, an admission test. English proficiency | S2 |
| Jain | Three-year bachelor's, 50% aggregate, 5% relaxation for SC/ST; final-semester students may apply. Behind a "Who can apply" control beside the price | S4 |
| NMIMS | Bachelor's (10+2+3) with 50%; 45% for SC/ST/OBC/PwD | S6 |
| LPU | Any bachelor's degree or equivalent, or CS, CA or CMA. In a tab beside the fee | S7 |
| Chandigarh | Any bachelor's degree; CA/ICWA graduates also eligible | S9 |

### Recognition
- Jain's MBA hero lists "UGC Entitled Program" (S3). Amity's homepage hero shows
  "UGC Entitled" (S1). NMIMS's homepage introduction names NAAC A++ (S5).
- LPU has "Recognitions" and "DEB-ID" links in its top bar (S7). Its recognition
  page covers UGC, UGC-DEB with years, NAAC score, AICTE and WES (S8).
- Chandigarh has a recognition page (S10) and links a UGC-DEB approval PDF.

### Enquiry forms
| Provider | Fields seen | Consent on load | OTP field | Source |
|---|---|---|---|---|
| Amity homepage | Name, mobile, email | **Ticked** | Not seen | S1 |
| Jain MBA | Name, phone, email, current qualification | No checkbox seen | Not seen | S3 |
| LPU MBA | Name, email, mobile, state, defence status | **Ticked** | Yes | S7 |
| Chandigarh MBA | Mobile, name, email, qualification, course | **Ticked** | Yes, hidden at first | S9 |
| NMIMS MBA | Email only, low on the page; "Enquire Now" was not opened | None seen | Not seen | S6 |

### Mobile layout
- LPU shows the semester fee and deadline on the first screen (S7).
- NMIMS, Chandigarh, UPES and LPU's recognition page have a bar fixed to the
  bottom of the screen (S5, S6, S8, S9, S11).
- Amity showed a push-notification request covering its header, and a scholarship
  pop-up with a closing date (S1, S2).
- Jain stacks a phone button and a chat button over the content (S3, S4).

### This site, same method
Measured at commit `1c8de7b`, width 390, pixels from the top of the page.

| Page | Fee starts at | Portrait starts at | UGC or NAAC in hero |
|---|---|---|---|
| MBA | 1498 | 880 | No |
| MCA | 1268 | 650 | No |
| BBA | 1212 | 596 | No |
| BCA | 1239 | 623 | No |

The programme page label is "Programme Fee"; only the homepage cards say "total
programme fee". Consent starts unticked and there is no OTP.

## Inferred
1. **An unlabelled fee is ambiguous here** (medium confidence). In a market that
   quotes by semester, year and programme, ₹1,40,000 alone could be misread.
2. **Our total is low against those seen** (medium). ₹1,40,000 is below every
   whole-programme MBA price above. We do not know what ours excludes, so this must
   **not** become a public claim.
3. **Recognition is treated as an early question** (medium). Four providers place it
   in a hero, introduction or top bar.
4. **Unticked consent and no pop-ups set us apart** (low as to effect on students).

## Contradictory evidence
- UPES showed no price in the text we read, so publishing fees is not universal.
- NMIMS puts its fee far down a long page, so an early fee is not universal either.
- Chandigarh shows two different semester figures on one page. We did not establish
  why.
- A search result gave Manipal's MBA as ₹1,56,400 after a concession. It came from a
  secondary site and is not used here.

## Recommended application to REVA
1. Label the programme page fee "Total programme fee". Confirmed by the CEO, see
   the [claims register](../admissions/claims-register.md).
2. Put "UGC Entitled · NAAC A+" in each programme hero, as on the homepage.
3. On phones, put duration, eligibility and fee above the portrait. That saves
   about 400px.
4. Stop the menu button covering the end of the "Seats Filled" bar at 390px.

Items 1 to 3 went to WS2 and item 4 to WS5 on 2026-12-27.
**Do not copy:** ticked consent, countdown offers, notification requests, pop-ups.

## Open questions
- Instalments, extra charges and refunds: only the university can answer
  ([#31](https://github.com/alt-india/reva-online/issues/31)). Most competitors
  here answer at least the first.
- "75% Seats Filled" appears on the official MBA page (S14), so it is allowed, but
  the same figure is fixed on all four of our pages. With the CEO.
- Manipal remains unobserved.
