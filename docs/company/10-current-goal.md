# Current goal

**Goal:** the REVA Online site on the preview is complete and ready to present to
the university. Target: 07:00 IST, 28 December 2026.

**Boundary:** preview only. The live domains keep the holding page until the CEO
has verified the site and says to go live.

**Models:** Claude agents run on Opus 5.6 (`claude-opus-5-6`); Codex runs on
`gpt-6.3-astra`.

## How to resume after an interruption

1. `gh issue list --state open`. Issues titled `WS1` to `WS11` are the workstreams.
2. `git worktree list`. Each workstream has a worktree in
   `~/Projects/reva-worktrees/` on a branch named `ws/<n>-<topic>`.
3. Look at each branch's commits and uncommitted changes, then continue it.
4. A branch merges only after someone other than its author has reviewed it and
   the gates pass: `tools/smoke_test.py`, `tools/visual_check.js`, CI.
5. After merging to `main`, merge `main` into `review`, keep
   `APPROVED_FOR_PUBLIC = True` there, run `build.py`, and push the preview.

Nothing else is needed from this file: issue state and git are the record.
