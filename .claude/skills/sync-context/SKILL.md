---
name: sync-context
description: Audit the hub for drift — docs vs. real code, and hub files vs. each other and the governance ledger — then apply only the fixes the user approves.
argument-hint: "[optional focus, e.g. governance, docs/engineering/api-contracts.md, Mockoon]"
allowed-tools: Read, Glob, Grep, Edit, Bash(ls:*), Bash(find:*), Bash(git -C * log:*), Bash(git -C * status:*)
---

# sync-context

Drift-control command. **Audit first: every run produces a drift report and stops. It never edits a file before the user approves.**

## What it reads

- `constitution/hub/hub-current-decisions.md` — the ledger everything else is checked against
- `constitution/**/*.md` (hub and per-stack), `CLAUDE.md`, `README.md`
- `docs/product/` (`README.md`, `features/*`) and `docs/engineering/` (`architecture`, `api-contracts`, `observability`, `style-guide`, `<stack>-current-state`)
- `.claude/agents/` (+ `agents.md`), `.claude/skills/*/SKILL.md`, `.claude/hooks/`
- `workspace.config.json`, `.ai/repo.yaml`, `.ai/symbols.yaml`, `CHANGELOG.md`
- Product repos (read-only, paths from `workspace.config.json`; use `graphify query` first when `<repo>/graphify-out/graph.json` exists) — only to verify `docs/` claims

If an argument is given, audit only that area.

## Audit checks

**A. Hub-internal drift**

| Check | Finding if... |
|---|---|
| Broken links / referenced files | a path in `CLAUDE.md`, `README.md`, or a doc does not exist |
| Catalog vs. disk | an agent or skill exists but is missing from `agents.md` / `README.md` / `.ai/symbols.yaml` — or listed but absent; a `symbols.yaml` description that no longer matches the file's frontmatter |
| Release notes | a command/agent/skill/hook exists with no `CHANGELOG.md` entry |
| Ledger vs. rules | a rule in the ledger contradicts the constitution, a command, or a hook |
| Duplicated rules | the same governance rule is restated in full in more than one file (the owning file per [`hub-lean-artifact-policy.md`](../../../constitution/hub/hub-lean-artifact-policy.md) keeps it; others should link) |
| Workflow consistency | `CLAUDE.md` / `README.md` workflow steps, gate names, or branch convention differ from the `speckit-*` skills; a skill names a section, path or skill that no longer exists |
| Language | a hub artifact is not in English |

**B. Hub-vs-reality drift**

| Check | Finding if... |
|---|---|
| `docs/engineering/architecture.md`, `docs/product/README.md`, `docs/product/features/*` | they describe modules, screens, or flows that the product repos no longer have — or omit ones they now have |
| `docs/engineering/api-contracts.md` | an endpoint or mock contract differs from `repos/Mockoon/mockoon-configs` or the app clients |
| `docs/engineering/style-guide.md` | tokens differ from the Android/iOS design-token files |
| `docs/engineering/*-current-state.md`, `constitution/*/*-speckit-profile.md` | older than the repo's recent commits (`git -C <path> log -1 --format=%cd`) |

Classify every finding **Stale** (says something now false) or **Incomplete** (true but missing something). Do not report stylistic differences.

## Output

```markdown
# Drift Report

## Summary
<n> findings — <n> stale, <n> incomplete. Areas audited: ...

## Findings
| # | Type | File | Evidence | Proposed fix |
|---|---|---|---|---|

## Not Checked
- <anything skipped, e.g. a repo not cloned>

## Approval Required
Reply with the finding numbers to apply (e.g. "1, 3") or "all".
```

## Applying fixes

Only after approval, and only the approved findings:

- Respect the lean limits: more than 2 files → show the file list and confirm; more than 5 → ask to split into phases.
- Fix the **owning** file; replace duplicates with a link.
- Never rewrite `constitution/` or past `CHANGELOG.md` entries automatically — report them and propose wording only.
- Documentation Update Rule applies: touch a global file only if its trigger fired.

## Rules

- Read-only on product repos. Never invent evidence — if a repo is not cloned, list it under **Not Checked**.
- Do not commit or push.
