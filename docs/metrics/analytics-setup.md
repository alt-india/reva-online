# Analytics and Search Console setup

**Status:** instrumentation built and waiting; **two values are needed from the
CEO's Google account** before anything measures.

## Why it is not finished
Creating a GA4 property and a Search Console property requires access to the
Google account that owns them. This environment does not have it, and the
Google connectors available here (Gmail, Drive, Docs, Sheets, Calendar) do not
grant Analytics or Search Console administration. Everything downstream of the
identifiers — the snippet, the funnel events, the verification hook, the
documentation — is built.

## What the CEO needs to supply

### 1. GA4 Measurement ID
At <https://analytics.google.com> → Admin → Create property → add a **Web** data
stream for `https://onlinereva.in`. Copy the Measurement ID, which looks like
`G-XXXXXXXXXX`, and paste it here:

```python
# build.py
GA4_MEASUREMENT_ID = "G-XXXXXXXXXX"
```

### 2. Search Console verification
At <https://search.google.com/search-console> → Add property.

**Preferred: Domain property** (covers every subdomain and both protocols).
It needs one DNS TXT record on `onlinereva.in`. DNS is at Hostinger
(`dns-parking.com` nameservers), not GoDaddy — that was checked.

**Alternative: URL-prefix property** verified by meta tag. Paste the token:
```python
# build.py
SEARCH_CONSOLE_TOKEN = "<the google-site-verification value>"
```

Then submit `https://onlinereva.in/sitemap.xml` in Search Console.

## Two safety gates built in
1. **Nothing is emitted while `GA4_MEASUREMENT_ID` is empty.** The site ships
   with no analytics script at all, so no measurement happens by accident.
2. **Nothing is emitted while `APPROVED_FOR_PUBLIC` is `False`.** An unapproved
   site should not be sending traffic data anywhere, and the holding page is not
   a measurement surface. Both conditions must be true.

## The funnel being measured
Pageviews alone cannot answer "why don't people enquire". These events are
instrumented to find where students drop:

| Event | Fires when | Question it answers |
|---|---|---|
| `enquiry_open` | the modal opens, with the programme and the element that opened it | Which CTA actually drives intent? |
| `enquiry_submit` | a submission is accepted | The conversion itself |
| `enquiry_invalid` | validation blocks submission, with the field that failed | **Where the form loses people.** The highest-value signal here |
| `enquiry_failed` | delivery did not confirm | Are we losing enquiries to errors? |
| `whatsapp_click` | the WhatsApp counsellor CTA is used | Do students prefer chat to a call? |
| `menu_open` | a mega-menu panel opens, with the panel name | What are people looking for that they cannot find? |

`enquiry_invalid` matters most. A student who tries to submit and is bounced by
a validation rule is someone who *wanted* to enquire and could not. That is a
recoverable loss, and today it is completely invisible.

## Privacy — must be settled before launch
This site collects name, phone, email and city. Adding measurement is a
data-sharing decision about prospective students, not a technical one.

- `anonymize_ip` is set on the GA4 config.
- No advertising signals, no remarketing, no user-id.
- **The privacy policy lives on `online.reva.edu.in/privacy-policy`, which this
  repository does not control.** Whatever is enabled must be reflected there.
  Flagging it rather than assuming someone else will.

## Deliberately not added
- **No Google Tag Manager.** It is another script, another consent surface and
  another way for untracked tags to appear later. Direct `gtag` is enough for a
  five-page static site.
- **No heatmap or session-recording tool.** Every credible option is paid, and
  recording sessions on a page where students type their phone number is a
  privacy decision nobody has made.
- **No A/B testing tool.** With no baseline traffic data, there is nothing to
  split yet. Revisit once GA4 has a few weeks of data.
