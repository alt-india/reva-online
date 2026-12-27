# Capability Matrix
**Date:** 2026-12-26, domains, previews and browser tooling rows updated 2026-12-27 · **Status:** verified by command output

Legend — **Available**: verified working. **Partial**: works with stated limits.
**Unavailable**: verified absent. Evidence is the command or response that proved it.

| Capability | Status | Verified evidence | Limitations | Fallback | Cost |
|---|---|---|---|---|---|
| GitHub repo access | Available | `gh auth status` → `alt-india`, scopes `repo, read:org, gist, workflow` | Single identity; multiple agents share it | — | ₹0 |
| GitHub Issues | Available | `has_issues=true` | — | — | ₹0 |
| GitHub Projects (v2) | Available | `has_projects=true`; GraphQL `viewer` responds | `project` scope absent from current token → needs re-auth to write | Issues + labels + milestones as the tracker | ₹0 |
| GitHub Actions | Available | `actions/permissions` → `enabled:true, allowed_actions:all` | Free tier: unlimited minutes on **public** repos | Local execution | ₹0 |
| Branch protection / rulesets | Available | `branches/main/protection` → 404 "not protected" (settable) | Not yet configured | Internal review gates | ₹0 |
| Vercel deploys | Available | 7 Ready production deployments listed | **Hobby plan**; non-commercial terms | — | ₹0 |
| Vercel preview deploys | Available | Git integration active on `main` | Behind Vercel login | Local serve | ₹0 |
| Vercel custom domains | Available | 5 domains in team; all six hosts answer, 2026-12-27 | The cause of the 26 December failure is not established | Vercel alias | ₹0 |
| Codex CLI delegation | Available | `codex exec` write-mode test created and verified a file | Separate ChatGPT quota; approval policy must be set to `never`; stdin must be closed | Claude does the work | ₹0 (subscription) |
| Claude Code subagents | Available | `Agent` tool present; `.claude/agents/` is the supported path | Nested delegation unsupported — researchers cannot spawn researchers | Chief of Staff coordinates both tiers directly | ₹0 |
| Claude Code skills | Available | `.claude/skills/` is the supported project path | Must not shadow native commands | — | ₹0 |
| `/loop` | Available | Listed in session skill roster | Consumes the same quota it monitors | Manual `/resume-work` | ₹0 |
| `/goal` | **Unavailable** | Not in skill roster; not in `claude --help` | Not present in v2.1.358 in this configuration | Goal tracked in `docs/company/10-current-goal.md` + a GitHub milestone | ₹0 |
| Claude Design integration | **Unavailable** | No Claude Design tool or MCP exposed in this session | Cannot create or sync design files | Version-controlled design specs + tokens in `docs/design/` | ₹0 |
| Browser checks | Available | Puppeteer in `tools/package.json`; `tools/visual_check.js` drives local Chrome | axe and Lighthouse are being added in #36 and #37 | Manual checks | ₹0 |
| Python 3 | Available | `build.py` runs under Python 3 | — | — | ₹0 |
| Web research | Available | `WebSearch` / `WebFetch` deferred tools present | Rate limits unknown | Manual source review | ₹0 |
| Real-device testing | **Unavailable** | No device cloud; paid services excluded by policy | Emulation only | Browser emulation, **labelled as emulation** | ₹0 |
| Field / RUM performance data | **Unavailable** | No analytics installed; CrUX requires a key | No real-user data exists | Lab results only, labelled as lab | ₹0 |
| Email / WhatsApp sending | **Excluded by policy** | — | Prohibited by brief §17 | — | — |

## Consequences for the operating model
Three unavailable capabilities change how this organisation must work:

1. **No `/goal`.** The bounded objective lives in `docs/company/10-current-goal.md`
   and as a GitHub milestone, not in a native goal tracker.
2. **No Claude Design.** The brief names it the primary design workspace. It is
   not exposed here, so design authority moves to version-controlled
   specifications and tokens under `docs/design/`. No agent may ever claim a
   design was saved to Claude Design.
3. **No separate GitHub identities.** All agents act as `alt-india`. Agent
   reviews are therefore recorded as durable review records in the repository
   and as issue comments — never as fabricated GitHub review approvals.
