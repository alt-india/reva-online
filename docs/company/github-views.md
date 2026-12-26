# GitHub Views — the Projects equivalent

GitHub Projects v2 could not be created: the authorised token carries
`gist, read:org, repo, workflow` but **not** `project`. Verified by a
`createProjectV2` mutation returning `INSUFFICIENT_SCOPES`.

**To unlock Projects**, the CEO runs this once and enters the code shown:
```bash
gh auth refresh -h github.com -s project,read:project
```

Until then, the brief's fallback is implemented: Issues, labels, milestones and
saved views. Every field the brief asked for is represented as a label, so
nothing is lost except the board visualisation.

## Field mapping
| Brief field | Implementation |
|---|---|
| Priority | `priority:P0…P3` |
| Severity | `severity:blocker/major/minor` |
| Department | `dept:*` (11 values) |
| Agent owner | issue body, "Agent owner" field in the template |
| Reviewing agent | issue body, "Reviewing agent" — template enforces it differs from owner |
| Initiative | milestone |
| Risk level | `risk:low/medium/high` |
| Target release | milestone |
| Workflow state | `state:*` (12 values, matching the brief's states exactly) |
| Dependencies | issue body + GitHub issue links |
| Estimated effort / expected impact | issue body |

## Views — saved searches
Each is a working URL. Substitute as needed.

| View | URL |
|---|---|
| CEO Dashboard | [`label:ceo:priority,ceo:hold,ceo:review is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Aceo%3Apriority%2Cceo%3Ahold%2Cceo%3Areview) |
| Product Roadmap | [`label:type:feature is:open sort:milestone`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Afeature+sort%3Amilestone-asc) |
| Engineering Sprint | [`label:dept:engineering is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Adept%3Aengineering) |
| Bug Tracker | [`label:type:bug is:open sort:priority`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Abug) |
| Design Review | [`label:type:design,state:design is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Adesign%2Cstate%3Adesign) |
| Research Backlog | [`label:type:research is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Aresearch) |
| Content and AEO | [`label:type:content,type:aeo is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Acontent%2Ctype%3Aaeo) |
| Technical Debt | [`label:type:debt is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Adebt) |
| Blocked Work | [`label:state:blocked is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Astate%3Ablocked) |
| Release Pipeline | [`label:state:ready-to-merge,state:deployed is:open`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aopen+label%3Astate%3Aready-to-merge%2Cstate%3Adeployed) |
| Completed Work | [`is:closed label:state:verified`](https://github.com/alt-india/reva-online/issues?q=is%3Aissue+is%3Aclosed) |

## On agent ownership
Ownership is recorded in labels and structured issue content. **No fake GitHub
user accounts have been or may be created.** All agents act as `alt-india`.
