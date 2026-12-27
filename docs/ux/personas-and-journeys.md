# Personas and journeys

**Owner:** `ux-designer` · **Updated:** 2026-12-27 · **Issue:** #39

> **These personas are assumptions, not research.** No student has been interviewed, no usability test has been run, and analytics is not switched on. They were inferred from the site's own content: programmes, eligibility, the "Who is this for" lists and the FAQs. Use them to ask better questions. Do not quote them as evidence, and do not add names, ages, incomes or quotations.

## Assumed personas

| | A. Working graduate | B. School leaver | C. Career switcher | D. Parent or sponsor |
|---|---|---|---|---|
| **Likely programme** | MBA | BCA or BBA | MCA | BCA or BBA |
| **Wants** | To move up without leaving work | A recognised first degree, studied from home | A way into technology | To know the money is well spent |
| **Main worry** | Time, and what the employer will think | Whether an online degree counts | Whether they qualify and can keep up | Whether the university is genuine, and the full cost |
| **Looks for first** | Class times, fee, specialisations | Eligibility, validity, subjects | Eligibility, bridge courses, projects | Recognition, total fee, someone to call |
| **Basis in the site** | "Working Professionals" and weekend classes | "Higher Secondary Graduates"; 10+2 entry | "Career Switchers"; MCA bridge courses | **None.** A guess to test first |

## What they need to know, and whether the site tells them

| Question | Answered? | Where, or what is missing |
|---|---|---|
| Is the degree recognised? | Partly | Homepage, MBA and MCA. The BBA and BCA FAQs do not cover it |
| What is the total fee? | Yes | "Total programme fee" on cards; being added to programme pages |
| Are there other charges or instalments? | No | Only "flexible options". Needs the university |
| Am I eligible? | Mostly | MCA states 50%; the MBA page gives no minimum |
| When are classes? | Partly | "Weekend live classes", with no days or hours |
| How many hours a week? | No | Needs the university |
| What will I study? | Yes | Full curriculum with credits |
| How are exams held? | Yes | Online and proctored; 30% internal, 70% final |
| When does the next intake start, and when does it close? | No | Needs the university |
| Who will call me, and when? | Partly | "Shortly" after the form; "within 24 hours, every weekday" in the FAQ |

The "No" rows matter most. Get answers from the university; never fill them with guesses.

## The journey today

| Step | What the visitor does | Where it goes wrong | What to do |
|---|---|---|---|
| 1. Arrive | Opens the homepage or a programme page, probably on a phone | The heading is general; the menu tab covers content | A normal header bar, in progress. State degree, fee and recognition early |
| 2. Check trust | Looks for UGC and NAAC | Moving logos with no descriptions | A static strip with alt text, in progress |
| 3. Compare | Reads the four programmes | No side-by-side view; long pages | Same facts in the same order on every card |
| 4. Check fit | Opens curriculum, eligibility, fee | Up to 14,600px of scrolling at 390 | Shorter pages with facts first, in progress |
| 5. Decide to ask | Taps a button | About ten names for the same form | Two labels, in progress |
| 6. Fill in the form | Name, mobile, email; optional programme, city and start date; consent | The title says "Begin Your Application", but it requests a call | Title: "Talk to a counsellor". Ask only for what the call needs |
| 7. Send | Sees thanks, or a clear failure | On failure, two submit buttons show | Keep one. Typed details are already kept |
| 8. Wait | Expects a call | "Shortly" sets no expectation | State the real response time once the team confirms it |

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
