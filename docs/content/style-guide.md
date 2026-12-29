# Content style guide

**Owner:** `copywriter` · **Updated:** 2026-12-29 · **Issues:** #39, #61

For anyone writing or editing words on this site. Facts come from online.reva.edu.in and are recorded in the [claims register](../admissions/claims-register.md). This guide covers how to say them.

## Voice
Write in the formal, professional register of the official REVA site. The CEO asked for this on 2026-12-29 (issue #61). Clear and specific, but never chatty: no slang, no contractions, no rhetorical questions in headings.

1. **Answer first.** Put the fact in the first few words.
2. **Be specific.** If a sentence would suit any university, replace it with a number, a name or a step.
3. **Name the subject.** Headings name what the section covers: "Programme structure", "Eligibility and learner profiles". Keep sentences short. Many readers use English as a second language and are on a phone.
4. **Do not oversell.** Say what the programme teaches and how it works. Never promise a job, salary or result.

| Instead of | Write |
|---|---|
| A faculty council sets each curriculum and reviews it every year | Each curriculum is curated by a faculty council and undergoes an annual review |
| Which two fields will you study? | Select your MBA dual specialization |
| Industry-Focused Curriculum for Real-World Learning | 96 credits over four semesters |
| A Transparent & Credible Evaluation Process | 30% coursework, 70% final examination |
| A Simple & Hassle-Free Admission Process | Six steps from counselling to enrolment |
| Ensuring credible, scalable, fair and transparent assessment standards | Examinations are taken online and proctored |

**Avoid:** unlock, empower, transform, seamless, hassle-free, world-class, cutting-edge, future-ready, holistic, journey, "in today's world". Avoid adjectives in threes.

## Buttons
Two labels open the enquiry form. Use them exactly.

| Label | Use |
|---|---|
| **Apply Now** | Main action |
| **Talk to a counsellor** | Second action |

- Links to a programme page say "Explore programme".
- Do not use Enroll Now, Begin Application, Free Counselling, Request a Call Back or Know More.
- The form's title and submit button both say "Request a callback". It does not complete an application, so nearby text must not suggest that it does.
- A link must lead to what it names. "Eligibility" goes to eligibility, never to the form.

## Spelling and style
British and Indian spelling, with one exception: **specialization** takes a z, as on the official site (CEO, 2026-12-29).

| Write | Not |
|---|---|
| programme | program, except computer programs |
| specialization, specialized | specialisation, specialised |
| enrol, enrolment, enrolled | enroll, enrollment |
| postgraduate, undergraduate | post graduate, under graduate |
| two-year, AI-driven, hands-on, industry-focused, before a noun | two year, AI driven, hands on |
| Java, Big Data, UI/UX | JAVA, Bigdata, UI / UX |
| Finance and Banking (the BBA specialization) | Banking & Finance, Finance & Banking |
| Bengaluru | Bangalore, unless quoting an official address |

- **Headings and labels:** sentence case. "Apply Now" and official programme and course names are the exceptions.
- **Ampersands:** only in official names and course titles. Specialization pairs use "and".
- **Dashes:** prefer a full stop or comma to a long dash.
- **First use:** give the full name with the short form, such as Master of Computer Applications (MCA). Then use MCA. Explain LMS as "the online learning portal (LMS)".

Course titles follow the official site, except for the corrections in the table above.

## Numbers
| Item | Format |
|---|---|
| Fees | **Total programme fee: ₹1,40,000.** Indian commas, no space after ₹, always "total" |
| Duration | 24 months, 4 semesters |
| Credits | 96 credits |
| Percentages | 30%, not "30 per cent" |
| Phone | +91 89519 60141 |

Table rows must add up to the total shown.

## Recognition
- "UGC-entitled" and "NAAC A+ accredited". Do not write "UGC approved" or "UGC accredited".
- "AICTE-approved" is for the MCA only.
- NIRF, QS and THE are rankings, not accreditations.
- If a page does not have an answer, say so and offer a counsellor. The MBA page states no minimum percentage; do not guess one.

## Forms and errors
- Labels stay visible above the field. An example goes below it, not only inside it.
- An error says what to do: "Enter a 10-digit number starting with 6-9."
- If sending fails, say so, confirm their details are still there, and offer the phone and WhatsApp.
- Never show a thank-you message unless the enquiry was accepted.
- Consent is never ticked in advance. **Changing its wording needs legal review and a new `CONSENT_VERSION` in `build.py`.**

## Alt text
Describe what matters in the picture: "Student working at a laptop with finance charts". For a logo, give the organisation and what it shows: "NAAC A+". Leave alt text empty only when the picture adds nothing.

## Before publishing
1. Is every fact in the claims register?
2. Could another university use this sentence? If so, make it specific or cut it.
3. Read it aloud. Would a counsellor say it?
4. Run `python3 build.py`. Edit `home.html`, `build.py`, `electives.py` or `site_pages.py`, never the generated pages.
