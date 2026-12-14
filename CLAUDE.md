# CLAUDE.md — Empower Workspace Hub

This repo is the cross-platform orchestration hub for the Empower product. It gives orchestration, specs and a product-wide view across repositories that are cloned as **children inside** this hub's `repos/` folder

```
empower/
└── repos/
    ├── Mockoon/
    ├── MyIsn.Android/
    └── MyIsn.iOS/
```

**`workspace.config.json`** is the authoritative source for every repo's real path — every command/agent here resolves paths from it instead of hardcoding `../<repo>`. Whether a repo is actually cloned is checked live with `ls <path>` — never invent output for a repo that isn't present on disk.

Read `constitution/hub/hub-constitution.md` and
`constitution/hub/hub-engineering-principles.md` before doing substantive work here — they are the governing rules and the why behind every `speckit-*` skill and agent in this repository.

**Lean Artifact Policy**: This hub is lean by default. Prefer fewer files, shorter files, less duplication, and proposal-before-bulk-editing. Ask before creating or updating more than 2 files unless the user explicitly requested a broad update. See `constitution/hub/hub-lean-artifact-policy.md`.

**Artifact Minimalism**: One primary artifact per workflow step by default; a second file only when the policy's criteria are met. Current governance decisions at a glance: `constitution/hub/hub-current-decisions.md`.

**Hub Release Notes**: Whenever a new hub command, agent, skill, workflow, or major capability is created, update `CHANGELOG.md` in the same change — Date, Functionality, Created By, and a Documentation link. Skip it for typo fixes or wording-only edits.

## Workspace Rules

- **Hard rules** (full text and reasoning: `constitution/hub/hub-constitution.md` §4–§5): no product source code in this hub; no deploy; no commit, push, or PR as a side effect of a workflow step (committing and opening PRs are separate, explicit user actions); no changes to CI/CD, signing, infrastructure, secrets, or release configuration; hub artifacts in English; missing information goes to Open Questions, never guessed; product code never references the hub.

- **Do not make cross-repository changes without a plan.** Run `/orchestrate-feature` before editing code in more than one repo for the same piece of work.
- Prefer small, incremental, backward-compatible changes. Additive third-party contract changes over breaking ones.

## Feature Workflow

For any feature or bug tied to a work item (PBI, Feature, or Bug), use the same convention for branch names in the hub and in the stack repo: `feature/ADO-<task-id>-<slug>`, `bugfix/ADO-<task-id>-<slug>`, and `spike/ADO-<task-id>-<slug>` for an iOS Spike (created by `/speckit-specify`; Android's pre-commit hook rejects any other prefix, so Android spikes use `feature/`):

**Fast path:** `/orchestrate-pbi #<id>` automates steps 2–5, pausing for the plan- and tasks-approval gates along the way, and asks for explicit confirmation before handing off to implementation. Use the manual steps below for more control. With no work item yet, draft one with `/po-functional-documentation` and create it with `po-work-item-publish` first.

1. `/orchestrate-feature` — cross-platform impact analysis (read-only)
2. `/speckit-specify #<id>` — fetch the work item, create the branches, write `pbi.md` + `spec.md` under `specs/pbis/<sprint>/<stack>/ADO-<id>-<slug>/` (bugs: `specs/bugs/<sprint>/<stack>/…`), `<sprint>` taken from the work item's Azure DevOps sprint (e.g. `pi16-s5`)
3. `/speckit-clarify` — resolve ambiguity in the spec (offers `/grill-me` for a deeper session)
4. `/speckit-plan` — research (for a bug, the root cause verified in code), design artifacts and `plan.md` for the work item's stack
   - `/speckit-checklist` (optional) — requirement-quality checklists, run before approving the plan
        ⏸ human gate — approve `plan.md` before `/speckit-tasks`
5. `/speckit-tasks` — executable tasks for the stack repo
   - `/speckit-analyze` (recommended) — read-only spec/plan/tasks consistency check
        ⏸ human gate — approve `tasks.md` before `/speckit-implement`
6. `/speckit-implement` — implement in the stack repo, phase by phase (the user commits)
   - `/speckit-converge` (recommended) — check the code against spec/plan/tasks; gaps become a Convergence phase for `/speckit-implement`
7. `/speckit-smoke-tests` — plan and drive manual smoke tests; `/speckit-addition` for each fix
8. `/speckit-finish` — mechanical checks + code review + QA, written to `finish.md`
        ⏸ human gate — a `Ready for PR` verdict before `/speckit-pull-request`
9. `/speckit-pull-request` — create the draft PR after confirmation, then hand off the commit of the hub's work item files (the user commits and merges the hub branch)

Everything stack-specific (rules, commands, repo skills, conventions) comes from `constitution/<stack>/<stack>-speckit-profile.md`.

These three gates are the hub's only formal human gates — see
`constitution/hub/hub-constitution.md` Section 6.

Specs, plans, tasks, and PR evidence for a work item live **once, in this hub** (`specs/pbis/<sprint>/<stack>/ADO-<id>-<slug>/` or `specs/bugs/<sprint>/<stack>/ADO-<id>-<slug>/`). Repo-local code changes stay in their own repos and their own branches.

## Sources of Truth

Before any non-trivial analysis or change, read what's relevant:

- `docs/product/README.md` — product (users, platforms), every feature with its Android/iOS parity, and links to each feature doc in `docs/product/features/`
- `docs/engineering/architecture.md` — how the repos fit together and how to run the apps against Mockoon; each app's own architecture is in `docs/engineering/<stack>-current-state.md`
- `docs/engineering/api-contracts.md` — third-party contracts and breaking changes
- `docs/engineering/observability.md` — logging/analytics conventions
- `docs/engineering/style-guide.md` — design system (colors, typography, spacing, components). **Mandatory** before UI changes.
- `constitution/hub/hub-lean-artifact-policy.md` — file-count limits and artifact-minimalism rules for this hub
- `README.md` — practical walkthrough of commands/agents/skills

## Code Exploration in Product Repos

Before grepping/reading through `repos/MyIsn.Android/` or `repos/MyIsn.iOS/` source to answer a question or ground an implementation, check whether that repo already has a graphify knowledge graph: `ls <repo>/graphify-out/graph.json`. If it exists, run (from inside that repo) `graphify query "<question>"` — or `graphify path "<A>" "<B>"` for a relationship, `graphify explain "<concept>"` for one node — before falling back to grep/Read. It returns a scoped subgraph instead of a full grep/read pass, at a fraction of the tokens. Grep/Read are still fine once graphify has oriented you, or for line-level edits.

This matters here specifically because a hub-rooted session does **not** run a product repo's own `.claude/settings.json` hooks or register its skills and MCP servers, even when it reads files under that path (reading a file there may pull in the repo's `CLAUDE.md`, but nothing else). So even though each repo with a graph already reminds itself to use graphify (via the hook `graphify claude install` adds), that reminder never fires from this hub session — this instruction is what makes it happen from here instead.

If a repo has no `graphify-out/graph.json` yet, this doesn't apply — explore normally.

## Available Agents

See `.claude/agents/agents.md` for the full catalog. The one to know about at this stage: **product-orchestrator** — the agent behind `/orchestrate-feature`.

## Repository Layout

| Path | Purpose |
|---|---|
| `constitution/hub/` | Hub-wide rules: the hub constitution, engineering principles, decisions ledger (`hub-current-decisions.md`), lean artifact policy, and Architecture Decision Records for cross-repo decisions (`adr/`) |
| `constitution/<stack>/` | Per-stack rules, one folder per `stack` in `workspace.config.json` (`ios`, `android`, `mockoon`): the Spec Kit profile, and the stack constitution when it has one (iOS) |
| `docs/product/` | What the product is and does: `README.md` (users, platforms, every feature with its Android/iOS parity) and `features/<feature>.md` |
| `docs/engineering/` | How it's built and run: architecture, API contracts, observability, style guide, cross-platform design-system analyses (`design-system/`), and one generated `<stack>-current-state.md` baseline per repo |
| `docs/translations/` | Android-vs-iOS string matrix, one `.xlsx` per feature, maintained by `/cross-platform-translation` |
| `specs/pbis/`, `specs/bugs/` | One folder per work item, grouped by sprint (`<sprint>/<stack>/ADO-<id>-<slug>/`) — spec through `finish.md` |
| `docs/po/` | PO drafts before a work item exists (`<feature-slug>/`), created on first use of `/po-functional-documentation` |
| `CHANGELOG.md` | Hub release notes (see Hub Release Notes above) |
| `.ai/` | LLM navigation index (`repo.yaml`, `symbols.yaml`). When a command, agent, skill, or ADR is added, regenerate/extend `.ai/symbols.yaml` in the same change (skip for typo fixes) |
| `.claude/agents/` | Specialized sub-agents |
| `.claude/skills/` | Every slash command — the `speckit-*` flow, orchestration and utilities (`/validate-workspace`, `/sync-context`, `/quick-fix`, `/bug-report`, `/observability-review`) — plus methodology skills loaded when relevant. There is no `.claude/commands/` folder |
