---
name: speckit-specify
description: Start the Spec Kit flow for ONE Azure DevOps work item of ONE stack (iOS, Android or Mockoon) — fetch it through the Azure DevOps MCP, create the same branch in the hub and in the stack repo, archive a verbatim copy of the work item, and write spec.md. User-invoked only; run from the hub root on its default branch.
argument-hint: "#<work-item-id>"
disable-model-invocation: true
---

# speckit-specify

Ported from the skill of the same name in `MyIsn.iOS` (spec-kit 0.5.0, a local, untracked copy there that no longer exists). What changed and why is listed under [Differences from the iOS skill](#differences-from-the-ios-skill).

## Input

Exactly one argument: `#<digits>`, e.g. `/speckit-specify #405696`. A bare number is accepted too. Refuse anything else: no argument, several IDs, or free text. Ask for one ID and stop. This skill never asks for the matching work item on another stack: one run = one work item = one stack.

## Paths — never hardcode them

Read `workspace.config.json` at the hub root:

| Key | Meaning |
|---|---|
| `artifacts.pbiRoot` | Root for every work item folder except bugs (e.g. `specs/pbis`) |
| `artifacts.bugRoot` | Root for `Bug` work item folders (e.g. `specs/bugs`) |
| `artifacts.descriptionDir` | Subfolder for `pbi.md` + `spec.md` |
| `artifacts.refinementDir` | Subfolder for every other Spec Kit artifact |
| `repos.<name>.path` | Repo path; confirm presence with `ls` |
| `repos.<name>.stack` | Stack id, which is also the folder name under each sprint folder |
| `repos.<name>.profile` | The stack's Spec Kit profile: rule sources, commands, repo skills, conventions |

Below, `<pbiRoot>`, `<bugRoot>`, `<descriptionDir>`, `<refinementDir>` and `<stack>` mean these resolved values. `<root>` is `<bugRoot>` for a `Bug` and `<pbiRoot>` for everything else.

### Folder contract (shared with the later Spec Kit skills)

```
<root>/<sprint>/<stack>/ADO-<id>-<slug>/
├── <descriptionDir>/pbi.md      verbatim copy of the work item
├── <descriptionDir>/spec.md     the specification
└── <refinementDir>/             every other Spec Kit artifact for this work item only
    └── checklists/requirements.md
```

**`<sprint>`** is the work item's sprint as a folder name, from `System.IterationPath`: drop the first two segments (project and team, e.g. `ISN\Ninja Storm`), join the rest with `-`, drop any parenthesized date range, then lowercase and turn every run of non-alphanumerics into `-`. `ISN\Ninja Storm\PI16 S5 (Nov 17 - Dec 2)` → `pi16-s5`. If nothing is left (the item sits on the project or team root, i.e. the backlog), use `_backlog`. The sprint is read once, when the folder is created. If the work item later moves to another sprint in Azure DevOps, the folder stays where it is; moving it with `git mv` is optional and breaks nothing, because every skill finds the folder by its ID across all sprints. Other `_`-prefixed folders at the sprint level (`_sprint-pulls`, `_drafts`) are not sprints and never hold work item folders.

The hub branch is `<prefix>/ADO-<id>-<slug>`. There is no "active feature" state file. Every later Spec Kit skill locates its work item the same way:

1. Read `<id>` from the current hub branch. If the branch doesn't match `<prefix>/ADO-<id>-<slug>`, refuse and point to `/speckit-specify #<id>`.
2. Glob `<pbiRoot>/*/*/ADO-<id>-*/` and `<bugRoot>/*/*/ADO-<id>-*/`. Exactly one folder must match across both roots; otherwise refuse and list what was found.
3. The folder's parent name is `<stack>` (its grandparent is the sprint). The repo is the one whose `stack` matches; read its `profile` before doing anything stack-specific.

### Stack profile (shared with the later Spec Kit skills)

Spec Kit skills stay stack-agnostic: every stack-specific rule, command, skill name or path comes from the stack's profile (`repos.<name>.profile`). Each profile uses these sections, in this order, so skills can cite them by name:

| Section | Used for |
|---|---|
| `## Identity` | Default branch, hosting, PR tool and template, work-item linking |
| `## Rule sources` | Files to read before planning, implementing or reviewing |
| `## Quality gates` | The numbered rules checked by plan, analyze and finish |
| `## Architecture and layer order` | Task ordering and plan structure |
| `## Build, lint and test` | Who runs them (agent or user) and the exact commands |
| `## Test policy` | Framework, location, naming, and when tests are written |
| `## Repo skills` | Which repo skill covers each task type |
| `## Localization`, `## Feature flags`, `## Commit messages` | Stack conventions |
| `## Agent protocol` | Logs, hooks and pre-work the repo expects from agents |
| `## Smoke-test recipes` | How to reach states manually, temporary-code marker, source roots |
| `## Out-of-code checklist` | Changed paths that need an action outside the code |
| `## Open questions` | Contradictions and unconfirmed facts; never resolve them by guessing |

**Stack constitution.** A stack may also have a versioned constitution next to its profile, `constitution/<stack>/<stack>-constitution.md` (iOS today; Android planned; none for Mockoon), named in the profile's `## Rule sources`. When it exists, every skill that checks rules (plan, tasks, analyze, implement, converge, addition, finish) checks the constitution's principles and Hard Constraints alongside the profile's `## Quality gates`, and cites them as `<stack> constitution <principle | HC n>`. Breaking a Hard Constraint or a NON-NEGOTIABLE principle is as serious as breaking a quality gate. **On conflict with the repo's own docs, the stack constitution wins** for code in that stack (hub constitution §4). The only exceptions are the ones the profile's `## Open questions` records as a **known exception** (e.g. iOS SSL pinning): those follow the repo's docs until the stack's tech lead amends the constitution (`/speckit-constitution`).

The repo's own documentation wins over the profile on conflict (constitution §4). A profile that looks stale is reported, not silently corrected.

**Commands** in a profile are relative to the stack repo's root: run them from there (`cd <repo path> && <command>`), never from the hub root. A command that can't start (e.g. a runtime the profile lists as a prerequisite is missing) is reported as `Not run` with the reason, never as a pass.

## Step 1 — Preflight the hub (nothing is fetched or created yet)

1. Resolve the hub's default branch: `git symbolic-ref --short refs/remotes/origin/HEAD` (strip `origin/`). Today that is `main`.
2. The current branch must be that default branch, and `git status --porcelain --untracked-files=no` must be empty. Otherwise stop and tell the user.
3. **Untracked files:** an untracked work item folder (`<pbiRoot>/*/*/ADO-*/` or `<bugRoot>/*/*/ADO-*/`) belongs to another work item and would follow the user onto the new branch. Stop and ask the user to commit it on its own branch first (the hand-off at the end of `/speckit-pull-request`). Any other untracked file is a warning only.

## Step 2 — Fetch the work item (Azure DevOps MCP, read-only)

Use the `wit_work_item` tool of the hub's `azure-devops` MCP server (`.mcp.json`, pinned to `@azure-devops/mcp@2.11.0`; tool names change between package versions). If the server isn't connected, stop and tell the user to enable it with `/mcp`. Do not fall back to another channel.

| Call | Purpose |
|---|---|
| `action: "get"`, `id`, `project: "ISN"`, `expand: "All"` | All fields and relations |
| `action: "list_comments"`, `workItemId`, `project: "ISN"`, `top: 200` | Comments. Repeat with `continuationToken` until none is returned |
| `action: "list_revisions"`, `workItemId`, `project: "ISN"`, `top: 50`, `skip` | History. Page with `skip` += 50 until a page returns fewer than 50 |
| `action: "get_batch"`, `ids`, `project: "ISN"`, `fields: ["System.Title","System.WorkItemType","System.State","System.Tags"]` | Title, type and state of every related item (parent, children, related, duplicates) |

If any call fails, report the error and stop. Never fill a gap from memory or assumption.

## Step 3 — Classify type and stack

**Type → branch prefix and root**

| `System.WorkItemType` | Prefix | Root |
|---|---|---|
| `Bug` | `bugfix` | `<bugRoot>` |
| `Product Backlog Item`, `User Story`, `Task`, `Mobile Task` | `feature` | `<pbiRoot>` |
| `Spike` | `spike` when the stack profile's `Branch types` row lists `spike` (iOS); otherwise `feature` | `<pbiRoot>` |
| `Feature`, `Epic` | Refuse: too large for one spec. Ask the user to run `/speckit-specify` on a child work item instead | — |
| Anything else | Ask the user | — |

The prefixes follow the Android repo's convention, which every repo accepts. Android's pre-commit hook allows only `feature|bugfix|release|hotfix|chore`, so `fix/` or `spike/` would block the first commit there. The one exception is `spike`, used only where the stack's profile allows it. A Spike's prefix is settled once the stack is known (below).

**Stack.** Stop at the first rule that gives exactly one stack. Matching ignores case.

1. **Title prefix**: `iOS:` / `[iOS]`, `Android:` / `[Android]`, `Mockoon:` / `[Mockoon]`. Real work items use the `Android:` / `iOS:` form, e.g. 406736 and 406739.
2. **Tags** (`System.Tags`): `iOS`, `Android`, `Mockoon`.
3. **Child tasks** (from the `get_batch` call): a `Mobile Task` whose title or tags name iOS or Android, or a `Task` tagged or prefixed `Mockoon`. Use this rule only if every platform child points to the same stack.
4. Otherwise, or if two stacks match, ask the user which **one** stack this run is for.

Do not use `System.AreaPath`: in ISN it names a team (e.g. `ISN\Ninja Storm`), not a platform.

Map the stack to the repo whose `stack` value matches in `workspace.config.json`. Confirm the repo with `ls`.

## Step 4 — Preflight the stack repo, then derive the names

1. **Stack repo**: resolve its default branch the same way as in Step 1. It must be checked out, with no tracked changes. Otherwise stop. Never stash on the user's behalf.
2. **Fetch**: run `git -C <repo> fetch origin` for both the hub and the stack repo. This only updates remote-tracking refs. If the local default branch is ahead of `origin/<default>` in either repo, stop and ask, because those commits would not be on the new branch.
3. **Slug**: build it from the title with the platform prefix removed. Lowercase it, transliterate accents, and turn every run of non-alphanumerics into `-`. Drop `a`, `an`, `the`, `of`, `for`, `to`, `in`, `on`, `and`, `with`. Keep at most 40 characters, cutting at a word boundary. The slug must stay descriptive: `course-closing-on-connection-loss`, not `bug`.
4. **Names**:
   - Branch: `<prefix>/ADO-<id>-<slug>`, identical in both repos. It must match `^(feature|bugfix|spike)/ADO-[0-9]+-[a-z0-9-]+$`, with `spike` only on a stack whose profile allows it.
   - Sprint: `<sprint>` from the work item's `System.IterationPath`, as in the [folder contract](#folder-contract-shared-with-the-later-spec-kit-skills).
   - Folder: `<root>/<sprint>/<stack>/ADO-<id>-<slug>/`.
5. **Collisions**: stop and ask if the branch exists locally (`git rev-parse --verify --quiet refs/heads/<branch>`) or remotely (`refs/remotes/origin/<branch>`) in either repo. Do the same if any folder `<pbiRoot>/*/*/ADO-<id>-*/` or `<bugRoot>/*/*/ADO-<id>-*/` already exists, in any sprint.

## Step 5 — Pause point (mandatory)

Show this summary before creating anything:

```
## ADO-<id> fetched
Title: <title>                     Type: <type> → <prefix>/
State: <state>                     Stack: <stack> (from <title prefix | tags | child tasks | user>)
Sprint: <sprint> (from <System.IterationPath>)
Comments: <n>   Revisions: <n>   Related items: <n>
Branch (hub + <repo>): <branch>
Folder: <root>/<sprint>/<stack>/ADO-<id>-<slug>/
```

Offer three options: **Continue**, **Review data** (show every fetched field, then ask again), **Cancel** (nothing has been created). A different slug from the user counts as Continue with that slug; re-run the collision check first.

## Step 6 — Create the branches (before any file)

Run the git commands for each repo separately, hub first:

```bash
git -C <hub root> switch --no-track -c <branch> origin/<hub default>
git -C <stack repo> switch --no-track -c <branch> origin/<stack default>
```

`--no-track` keeps the new branch from tracking the default branch. If the second command fails, report it and leave the first branch alone. Offer to delete it (`git branch -d <branch>` after switching back), but only with approval. Never push, commit or stage.

## Step 7 — Write `<descriptionDir>/pbi.md` (verbatim copy)

A faithful copy of the work item. It is the only hub artifact that keeps the source language, so do not translate it. Convert the work item's HTML to Markdown, keeping headings, lists, tables and links. Keep text exactly as written, including typos.

```markdown
# ADO-<id>: <System.Title>

> Verbatim copy of Azure DevOps work item <id>, fetched <ISO timestamp> by `/speckit-specify`.
> Source language preserved. Email addresses omitted; secrets redacted as `[REDACTED: <kind>]`.

| Field | Value |
|---|---|
| Link | https://dev.azure.com/isnsoftware/ISN/_workitems/edit/<id> |
| Type / State / Reason | … |
| Area / Iteration | … |
| Priority / Effort / Value Area | … (only fields that have a value) |
| Tags | … or — |
| Assigned To / Created By / Changed By | display names only |
| Created / Changed | … |

## Description
## Acceptance Criteria
## Repro Steps / System Info   (Bug only, when present)
## Other Fields                (every remaining non-empty field: name | value)
## Relations                   (parent, children, related, duplicates: id, type, title, state; hyperlinks; Git/PR links)
## Attachments                 (name + URL; never downloaded)
## Comments                    (oldest first: ### <author> — <date>, then the text)
## History                     (one row per revision: Rev | Date | Changed By | Changed fields as old → new)
```

- Use a section only when the work item has data for it.
- Images and attachments stay as links. Azure DevOps URLs need a login to open.
- History: skip bookkeeping fields (`System.Rev`, `System.Watermark`, `System.AuthorizedDate`, `System.RevisedDate`, `System.PersonId`, `System.AuthorizedAs`). Show scalar changes inline as `old → new`. For a rich-text field (Description, Acceptance Criteria, Repro Steps, comment text in `System.History`), write `changed`. Then add the full new value in a `<details><summary>Rev <n> — <field></summary>` block under the table.
- Redact passwords, tokens, keys, OTP codes and Authorization headers wherever they appear (constitution §7), and say how many were redacted.

## Step 8 — Write `<descriptionDir>/spec.md`

Start from [`templates/spec-template.md`](templates/spec-template.md) and fill it from `pbi.md`. Do not fetch again. Keep section order. Remove optional sections that don't apply instead of writing "N/A". Write in English, even when the work item isn't.

- **WHAT and WHY only.** No languages, frameworks, APIs or code structure. Write for a non-technical stakeholder.
- **User stories**: prioritize them (P1 first). Each must be independently testable, with Given/When/Then acceptance scenarios (see the `bdd-specification` skill).
- **Requirements** (`FR-###`): each must be testable. **Success criteria** (`SC-###`): measurable and technology-agnostic, e.g. "workers resume a course within 3 seconds", not "API responds in 200 ms".
- **Never guess** (constitution §5). An assumption is allowed only with a source: `[Source: ADO-<id> — <field | comment by <name>, <date> | Rev <n>>]`. Everything unsourced becomes either:
  - `[NEEDS CLARIFICATION: …]`, at most 3, and only where the answer changes scope, security/privacy or UX, in that priority; or
  - an entry under **Open Questions**.
- **Bug Details** (`Bug` only; remove the section otherwise): current and expected behavior, repro steps and environment, from `pbi.md`'s Repro Steps / System Info. A missing piece (e.g. no repro steps) goes to Open Questions.
- **Third-Party Contract Impact**: fill it only when the work item touches an API or Mockoon route. Name the consumers and say whether the change is additive or breaking (constitution §9).
- **Security & Privacy Considerations**: fill it only when the work item touches a sensitive flow (login/session, Jumio, the ISN ID wallet, geolocation, documents/certificates, worker forms, personal data). State in behavior terms what must never be shown, stored, logged or sent (constitution §10, `security-review` skill). `/speckit-finish` verifies each item.

## Step 9 — Quality check: `<refinementDir>/checklists/requirements.md`

Write the checklist below, then check the spec against each item:

```markdown
# Specification Quality Checklist: ADO-<id> <title>
**Created**: <date> · **Spec**: ../../<descriptionDir>/spec.md

## Content Quality
- [ ] No implementation details (languages, frameworks, APIs)
- [ ] Focused on user value and business needs; readable by non-technical stakeholders
- [ ] All mandatory sections completed
## Requirement Completeness
- [ ] No [NEEDS CLARIFICATION] markers remain
- [ ] Requirements are testable and unambiguous
- [ ] Success criteria are measurable and technology-agnostic
- [ ] All acceptance scenarios are defined; edge cases identified
- [ ] Scope is clearly bounded; every assumption cites its source
## Feature Readiness
- [ ] Every functional requirement maps to at least one acceptance scenario
- [ ] User stories cover the primary flows
## Notes
```

- **An item fails** (other than open clarifications): fix the spec, then re-check, up to 3 rounds. If items still fail after 3 rounds, list them under Notes and warn the user.
- **`[NEEDS CLARIFICATION]` markers remain**:
  - Ask about all of them together.
  - Use `AskUserQuestion` when the answer is a bounded choice, with up to 3 suggested answers and their implications.
  - Replace each marker with the answer and re-check.
  - If the user can't answer one, move it to Open Questions.
- Tick the checklist to match the final state.

## Step 10 — Report

- Branch created in both repos.
- The three file paths.
- Checklist result.
- Counts copied into `pbi.md` (comments, revisions, redactions).
- Next step: `/speckit-clarify`, always. Its scan covers risk areas this skill doesn't ask about (offline and error states, parity, flags, contracts, sensitive flows), and it ends in a few lines when nothing is worth asking.

## Rules

- Never commit, push, stage or open a PR. In the stack repo, this skill only creates the branch; it writes no files there.
- Create nothing before **Continue** at the pause point, and create the branches before any folder or file.
- Never invent a work item field, stack, ID or answer. A gap is an Open Question.
- One work item, one stack, one run.

## Differences from the iOS skill

| iOS `speckit-specify` | Here | Why |
|---|---|---|
| Free text or a PBI reference | Exactly one `#<id>` | Every run is tied to a work item |
| `.specify/scripts/bash/create-new-feature.sh`, `common.sh`, `.specify/feature.json` | No scripts and no state file; paths come from `workspace.config.json`; the folder is found from the branch's `ADO-<id>` | The hub has no `.specify/`, and the old scripts hardcoded `.specs/` |
| `.specs/<short-name>/` (gitignored, no ID) | `<pbiRoot or bugRoot>/<sprint>/<stack>/ADO-<id>-<slug>/`, with `description/` and `refinement/` split | Versioned; spec next to its source; bugs kept apart; grouped by sprint |
| Never creates branches (`AGENTS.md` does) | Creates `feature/`, `bugfix/` (or, for an iOS Spike, `spike/`) `ADO-<id>-<slug>` in the hub and the stack repo | Requested workflow; Android's pre-commit hook rejects other prefixes; the iOS constitution allows `spike` |
| MCP `ado_with_filtered_domains` from the iOS `.mcp.json`; get + comments | Hub `azure-devops` MCP, pinned; get + comments + revisions + related items | Hub needs its own server; history required |
| Fetched data only cited in the spec | Archived verbatim in `pbi.md` | Requested workflow |
| "Change Model" option at the pause | Removed | A skill can't switch models; use `/model` |
| "Make informed guesses" | Only sourced assumptions; the rest goes to Open Questions | Constitution §5 |
| Extension hooks (`.specify/extensions.yml`) | Removed | No extension system in the hub |
