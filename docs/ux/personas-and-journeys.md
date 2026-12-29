# Personas and journeys

**Owner:** `ux-designer` · **Updated:** 2026-12-27 · **Issue:** #39

> **These personas are assumptions, not research.** No student has been interviewed, no usability test has been run, and analytics is not switched on. They were inferred from the site's own content: programmes, eligibility, the "Who is this for" lists and the FAQs. Use them to ask better questions. Do not quote them as evidence, and do not add names, ages, incomes or quotations.

## Assumed personas

| | A. Working graduate | B. School leaver | C. Career switcher | D. Parent or sponsor |
|---|---|---|---|---|
| **Likely programme** | MBA | BCA or BBA | MCA | BCA or BBA |
| **Wants** | To move up without leaving work | A recognised first degree, studied from home | A way into technology | To know the money is well spent |
| **Main worry** | Time, and what the employer will think | Whether an online degree counts | Whether they qualify and can keep up | Whether the university is genuine, and the full cost |
| **Looks for first** | Class times, fee, specializations | Eligibility, validity, subjects | Eligibility, bridge courses, projects | Recognition, total fee, someone to call |
| **Basis in the site** | "Working professionals" and weekend classes | "Class 12 graduates" on BCA; 10+2 entry | "Career switchers"; MCA bridge courses | **None.** A guess to test first |

## What they need to know, and whether the site tells them

| Question | Answered? | Where, or what is missing |
|---|---|---|
| Is the degree recognised? | Yes | Homepage and all four programme pages, including their FAQs |
| What is the total fee? | Yes | "Total programme fee" on cards and in the facts bar of each programme page |
| Can I pay in instalments? | Mostly | By term, or through an EMI plan. No amounts or EMI terms |
| Are there other charges? | No | Needs the university |
| Am I eligible? | Mostly | MCA states 50%; the MBA page gives no minimum |
| When are classes? | Partly | "Live classes are at weekends", with no hours |
| How many hours a week? | No | Needs the university |
| What will I study? | Yes | Full curriculum with credits |
| How are exams held? | Yes | Online and proctored; 30% internal, 70% final |
| When does the next intake start, and when does it close? | No | Needs the university |
| Who will call me, and when? | Partly | The form says it requests a call from an admissions counsellor. No time is given |

The "No" rows matter most. Get answers from the university; never fill them with guesses.

## The journey today

| Step | What the visitor does | Where it goes wrong | What to do |
|---|---|---|---|
| 1. Arrive | Opens the homepage or a programme page, probably on a phone | The homepage heading names the degrees and the university, but the fee comes later | Keep degree, recognition and fee near the top |
| 2. Check trust | Looks for UGC and NAAC | The strip mixes approvals, rankings and a membership under one heading | Agree the heading with the university |
| 3. Compare | Reads the four programmes | No side-by-side view; long pages | Same facts in the same order on every card |
| 4. Check fit | Opens curriculum, eligibility, fee | Programme pages are still about 12,500 to 12,900px long at 390 | Facts come first now. Keep cutting repetition |
| 5. Decide to ask | Taps a button | Fixed: two labels, "Apply Now" and "Talk to a counsellor" | Do not add a third |
| 6. Fill in the form | Name, mobile, email; optional programme, city and start date; consent | Fixed: the title and the button both say "Request a callback" | Ask only for what the call needs |
| 7. Send | Sees thanks, or a clear failure | Fixed: the failure panel replaces the form and keeps the details | Never show thanks unless the enquiry was accepted |
| 8. Wait | Expects a call | No time is given | State the real response time once the team confirms it |

**The most important route:** programme page, then fee, eligibility and curriculum, then "Talk to a counsellor". It should work with one thumb and without the menu.

## Rules that follow
1. Answer a question on the page before asking for a phone number.
2. A link goes to what it names. Only the two agreed buttons open the form.
3. Never use pressure. A visitor who decides REVA is not for them has still been served well.
4. If sending fails, keep everything typed and offer the phone and WhatsApp.
5. Everything works by keyboard and with a screen reader.

## How to replace these assumptions
Cheapest first. None of it should start without the CEO's approval, and participants must give consent.

1. **Ask the counsellors** which ten questions they hear most, and why people do not enrol.
2. **Read past enquiries** with names and contact details removed. Compare programme, city and start date.
3. **Switch on analytics** after launch. `main.js` already records menu opens, form opens with the button used, submissions, failures and WhatsApp taps. It needs a GA4 ID; see [`../metrics/analytics-setup.md`](../metrics/analytics-setup.md).
4. **Watch five people** use the site on their own phones: "Find out whether you qualify and what it costs in total."
5. **Interview five to eight** recent enquirers, including some who did not enrol.

When there is evidence, record it under `docs/research/`, then change this page and mark each persona confirmed, changed or dropped.
