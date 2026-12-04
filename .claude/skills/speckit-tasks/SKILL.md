---
name: speckit-tasks
description: Turn one work item's approved plan into an executable, dependency-ordered tasks.md for its stack repo — organized by user story, each code task with its file path, the repo skill to use and a short before/after impact snippet; starts with Approval Status Pending (gate 2). User-invoked; run on the work item's branch after plan.md is Approved.
argument-hint: "[optional guidance, e.g. MVP only]"
disable-model-invocation: true
---

# speckit-tasks

Ported from the `speckit-tasks` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). It replaces the hub's former `/speckit.tasks` command. Every stack-specific value comes from the stack profile. Differences are listed at the end.

`tasks.md`'s **Approval Status** is the hub's second formal gate ([constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)).

## Step 0 — Check gate 1

1. Locate the work item, stack, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. Read `<refinementDir>/plan.md`. If it's missing, refuse and point to `/speckit-plan`.
3. If its Approval Status isn't `Approved`, stop and say gate 1 is pending.
   - Only an explicit, in-the-moment override from the user lets you continue.
   - Record the override in `tasks.md`'s Approval Notes (constitution §5); never proceed silently.

## Step 1 — Load

- **Required:** `plan.md`, `<descriptionDir>/spec.md` (user stories with priorities, FR/SC, Clarifications).
- **When present:**
  - `research.md` (decisions), `data-model.md` (entities), `contracts/` (interfaces);
  - `quickstart.md`, including its Evidence Matrix;
  - `checklists/` (report unchecked items; they don't block this step).
- **From the profile:** `## Architecture and layer order`, `## Build, lint and test`, `## Test policy`, `## Repo skills`, `## Localization`, `## Feature flags`, `## Quality gates`.
- **The stack constitution**, when there is one ([contract](../speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills)): no task may break a principle or Hard Constraint (e.g. on iOS, a file created empty, a hand-written service, a fixture without its `#if !APPSTORE` guard).

## Step 2 — Existing `tasks.md` guard

If `<refinementDir>/tasks.md` exists, never overwrite it silently.
1. Count its `[X]` and `[ ]` tasks and tell the user.
2. Ask with `AskUserQuestion`:
   - **Update in place** (recommended when any task is done): keep every completed task, its ID and its `[X]`; change only open or new tasks; continue the `T###` numbering.
   - **Regenerate**: warn that the progress is lost.
   - **Stop**.
3. If the file was `Approved` and the update is material, set it back to `Pending` and note why in Approval Notes.

## Step 3 — Generate the tasks

Use [`templates/tasks-template.md`](templates/tasks-template.md). Tasks must be specific enough that an agent can do each one without extra context.

1. **Header and Approval block** (`Pending`).
2. **Skills & Gates block**, built from the profile's `## Repo skills`:
   - each repo skill this work item needs, the task type it covers, and the task IDs that must use it;
   - the test policy;
   - who runs builds and tests.

   Omit skills the work item doesn't use. A task covered by a repo skill names the skill; it is never hand-written.
3. **Phases:**
   - Setup.
   - Foundational: what every story needs, e.g. feature flag, shared models, endpoints.
   - One phase per user story, in priority order, each with a goal and an independent test.
   - Polish & validation.
4. **Within a story,** follow the profile's layer order. Then add tests as its test policy says:
   - **The profile has a test gate** (e.g. iOS): end the story with a gate task, "Ask the user whether to generate/update tests for this story's changes; record the answer", followed by the test tasks that run only on "yes".
   - **The profile has no gate** (e.g. Android): add the test tasks right after the code they cover, using the profile's test skill.
5. **Format:** `- [ ] T### [P?] [US#?] Description with the exact file path`.
   - `[P]` only when the task touches different files and has no dependency on an open task.
   - `[US#]` only inside story phases.
6. **Impact snippet.** Every code-touching task is followed by a short fenced block, indented under the task, in the repo's language.
   - **Existing code:** a minimal `// before` / `// after` of only the lines that change, read from the real file first. Never invent the "before".
   - **New code:** only the new lines, in the context of the declaration they join.
   - **Size:** a few lines; a preview, not the change (constitution §4 allows short excerpts only).
   - **Unresolved details:** if the code depends on something still open, say so in the snippet instead of inventing it.
   - **Generated code:** a task fully done by a generator skill from the profile's `## Repo skills` (e.g. iOS `screen`, `service`, `fixture`, `feature-flag`) gets one line instead of a snippet: `Generated by <skill>: <inputs>` (e.g. the YAML path and operation, the screen name). A hand edit the task makes on top of the generated code still gets its snippet. A hand-written snippet would only guess at what the skill produces.
   - Tasks without a code edit (confirmations, design references, manual checks) have no snippet.
7. **Polish & validation phase:**
   - lint and unit tests with the profile's exact commands, saying who runs each;
   - one task per automated Evidence Matrix row;
   - observability tasks for new analytics events or PII masking named in the plan;
   - localization for every new string, in the profile's locales.

   Manual-smoke rows are left to `/speckit-smoke-tests`; list them in a note.
8. **Field constraints.** When `data-model.md` defines constrained fields (length, required, allowed values, validation, or a constraint carried by the field's type), cite each one in at least one implementing task as `data-model.md` `Entity.field`.
   - `data-model.md` is the source of truth. Cite it; don't copy the constraint into the task.
   - State a constraint in the task only when the task narrows or adds to it, and never contradict it.
   - Before saving, check that every constrained field has a citation, and add the missing ones.
9. **Hub updates:** `[HUB]` tasks to update `docs/engineering/api-contracts.md` or the parity table in `docs/product/README.md`, only when the plan changes a contract or flow they document. `/speckit-implement` does them with the Polish phase.
10. **Cross-stack dependencies** from the plan are not tasks here. List them in the Dependencies section with their work item.
11. **Closing sections:** dependencies and execution order, parallel opportunities, MVP and incremental strategy.

## Step 4 — Report

- Path; total tasks; tasks per story; parallel opportunities; suggested MVP.
- **Format check:**
  - every task has a checkbox, an ID and a file path;
  - every code task has a snippet, or a `Generated by` line when a repo skill generates the code;
  - the Skills & Gates block is present;
  - the test policy is applied per story;
  - every constrained field in `data-model.md` is cited by a task.
- Unchecked checklist items, if any.
- Next steps:
  1. `/speckit-analyze` to check spec, plan and tasks consistency.
  2. The user approves `tasks.md`.
  3. `/speckit-implement`.

## Rules

- Writes only `<refinementDir>/tasks.md`. Never edits product code; never commits or pushes.
- Never invents a path, command or skill: everything comes from the plan, the real files or the profile.
- Artifacts in English. One work item, one stack, one repo.

## Differences from the iOS skill

| iOS `speckit-tasks` | Here | Why |
|---|---|---|
| `check-prerequisites.sh` + `.specify/feature.json` | Folder contract | No `.specify/` in the hub |
| Skills & gates block hard-codes `screen`, `service`, `unit-test`… | Built from the profile's `## Repo skills` | Same skill works for Android (`create-feature-screen`, `add-api-call`, `add-tests`) |
| ViewModel test gate always | Test policy per profile: gate on iOS, tests-after-code without a gate on Android | Each repo's own rule |
| "Models → Services → ViewModel → Views" | The profile's layer order | Android has more layers (IsnApi, Repository, UseCase, StateConverter…) |
| No approval | `Approval Status` block (gate 2) and gate 1 check | Constitution §6 |
| Validation implicit | Polish phase with the profile's commands and the Evidence Matrix | Absorbs the hub's validation tasks |
| Calls `study-topics list` | Not yet (optional later phase) | Deferred by decision |
| Extension hooks | Removed | No extension system in the hub |
| Field constraints not tracked | Each constrained field in `data-model.md` cited by a task as `Entity.field` | Adopted from upstream Spec Kit 1.4.5 |
