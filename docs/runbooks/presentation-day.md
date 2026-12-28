# Presentation day checklist

**For:** showing the site to the university, 07:00 IST on 28 December 2026 (01:30 UTC).
Written 2026-12-27. Nothing here changes the public site.

**Present this:** https://reva-online-git-review-alt-india.vercel.app
It opens only for someone logged in to our Vercel account. `onlinereva.in` shows
"This site is not yet available", which is correct.

> **Do not submit the enquiry form.** Treat the preview's form as live: a valid
> submission can send a real enquiry. Open it, show it, close it.

## 1. Get the final site onto the preview (orchestrator only)
- [ ] Every branch to be shown is merged to `main` after someone other than its author reviewed it.
- [ ] Checks pass on the latest `main`: `gh run list --branch main --limit 5`
- [ ] `main` is merged into `review`, keeping `APPROVED_FOR_PUBLIC = True` there, then
      `python3 build.py` is run. It should end with `state: PUBLIC`.
- [ ] **Expect a conflict on `vercel.json`.** `review` deleted it and `main` changed it. It must
      stay deleted, or the preview shows the holding page. `build.py` deletes it, but the
      deletion still has to be staged.
- [ ] `python3 tools/smoke_test.py` passes before the merge is committed and pushed.
- [ ] Read all of `git fetch origin && git diff origin/main origin/review`. The only differences
      are the switch line in `build.py`, `robots.txt`, the deleted `vercel.json`, and the
      analytics snippet if an ID is set. A list of file names is not enough.
- [ ] Checks pass on `review`, and Vercel reports success for that commit:
      `gh api repos/alt-india/reva-online/commits/$(git rev-parse origin/review)/status --jq '.state'`
- [ ] **Freeze.** Nothing more goes to `review` until the presentation is over. Write down the
      full SHA from `git rev-parse origin/review`. Going live needs it.

The conflict was found with `git merge-tree` on `c2e2d75` and `af7ff03`, which changes no
branch. The full sync was not rehearsed.

## 2. Look at it (someone who did not build it)
On the preview link, on the laptop that will present and on a real phone:
- [ ] Homepage, MBA, MCA, BBA and BCA, top to bottom. No missing images, nothing cut off.
- [ ] Menu, programme links, footer links and specialisation tabs work.
- [ ] The enquiry form opens and closes. **Not submitted.**
- [ ] Fees, eligibility and duration match `online.reva.edu.in` on each programme page.
- [ ] A made-up address shows our "This page does not exist" page.
- [ ] `https://revaonline.in` still shows the holding page.

## 3. The presenter, 30 minutes before
- [ ] Logged in to Vercel in the browser being used, and the link opens. Test after a restart.
- [ ] Notifications off, laptop charging, phone hotspot ready.
- [ ] All five pages open in tabs.
- [ ] Backup saved on the laptop: a full-page screenshot of each page, in case the network
      or the login fails.

## 4. In the room
Say plainly:
- The site is not public, and goes live only when the university approves it.
- Facts come from `online.reva.edu.in`. The university should confirm fees, eligibility and
  approvals before launch.
- We have no visitor numbers or results to show yet.

Ask for:
- [ ] Approval, or a list of changes. Write down who approved, when, and the full SHA
      written down in step 1. If the site changes after this, the new version needs approval.
- [ ] Answers to the open questions in [#31](https://github.com/alt-india/reva-online/issues/31):
      instalments, extra charges, refunds, class times, start dates, and the partner's name.

## 5. Afterwards
- [ ] Turn each requested change into a GitHub issue.
- [ ] Approval in the room does not publish the site. The CEO gives a separate go-live
      instruction, then [`/golive`](../../.claude/skills/golive/SKILL.md) is followed.
