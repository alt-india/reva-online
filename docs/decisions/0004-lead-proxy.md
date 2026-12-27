# 0004: Enquiries go through our own function to Google Apps Script

**Status:** accepted · **Decided:** 2026-12-26 (`11409a3`, PR #11)

## Context
`main.js` posted straight to a Google Apps Script address, readable in a public repository.
Anyone could send junk into the admissions list (#3). The script receives real student
enquiries and is not in this repository.

## Decision
The browser posts to `/api/lead` on our own domain. That Vercel function checks the enquiry and
forwards it to the address in the `LEAD_ENDPOINT` environment variable. The script stays as it is.

## Alternatives
- **Keep the direct address as a fallback.** Removed before merge, because it would have kept
  the address public.
- **Check the origin in the script, or use a shared token.** Listed in #3. No reason for not
  using them is recorded.
- **Replace the script with a database.** The history does not show that it was considered.

## Consequences
- **The old address is still in git history.** The history does not show that it was changed. If it
  was not, anyone can still post to it and bypass every check here. Changing it needs whoever
  owns the script, and care that no real enquiries are lost.
- We cannot see inside the script. Success means "accepted", not "saved".
- The rate limit is per running instance, because a shared store would be another service.
- `dryRun` tests everything except delivery, which only a real enquiry can prove.
