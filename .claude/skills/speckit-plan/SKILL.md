---
name: speckit-plan
description: Turn one work item's clarified spec into a technical plan for its stack — research grounded in the real code, data model, contracts, a quickstart (with an evidence matrix for high-risk flows) and plan.md with Approval Status Pending (gate 1). User-invoked; run from the hub on the work item's branch, after /speckit-clarify and before /speckit-tasks.
argument-hint: "[optional technical direction or constraints]"
disable-model-invocation: true
---

# speckit-plan

Ported from the `speckit-plan` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). It replaces the hub's former `/speckit.plan` and `/speckit.validation-plan` commands. Every stack-specific value comes from the stack profile. Differences are listed at the end.

`plan.md`'s **Approval Status** is the hub's first formal gate ([constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)). This skill never implements anything and never edits a product repo.

## Step 1 — Locate and load

1. Locate the work item folder, `<stack>`, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills). Read the profile in full.
2. Read `<descriptionDir>/spec.md` (including `## Clarifications`), `<refinementDir>/checklists/requirements.md`, and any plan artifacts already in `<refinementDir>/`. Open `<descriptionDir>/pbi.md` only to look something up (a sourced comment, a field the spec cites): the spec already carries what it says, and its revision history is long.
3. Confirm the stack repo with `ls`. If it isn't on the work item's branch, warn: you'll read code from another branch. Reading stays read-only either way.
4. The optional argument is technical direction from the user. Treat it as input with the source `user, <date>`; it never overrides a quality gate.

## Step 2 — Preconditions

- **Refuse** if `spec.md` still has a `[NEEDS CLARIFICATION]` marker; point to `/speckit-clarify`.
- **Warn** (don't block) about failing items in the requirements checklist.
- **Plan already exists:** update it in place. Revise only the sections the spec change or the user's input affects; keep everything else; update the Phase 0/1 artifacts the same way. Never reset to the template.
  - If its Approval Status is `Approved` and the change is material (scope, approach, contract, sequencing or a new risk), set it back to `Pending`, clear Approved By/At, and add `<date> — reset to Pending: <reason>` to Approval Notes.
- Never write `Approved` yourself, unless the user explicitly approves in chat. Then record their name, the date and their words in Approval Notes.

## Step 3 — Technical context

Fill the template's Technical Context from the profile (`## Identity`, `## Architecture and layer order`, `## Build, lint and test`, `## Test policy`) and its rule sources. Cite where each value came from. Anything unknown is marked `NEEDS CLARIFICATION`, resolved in Phase 0, or carried to Risks. Never guess a version, module or command.

## Step 4 — Rules check (before design)

1. Read the profile's `## Rule sources` that match the areas the spec touches (e.g. only the `.claude/rules` files for the layers involved).
2. Build the Rules Check table:
   - one row per relevant item in the profile's `## Quality gates`;
   - when the stack has a [constitution](../speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills): one row per principle the spec touches, plus one row for its Hard Constraints;
   - plus the hub rules: observability and the never-log list (§7, `docs/engineering/observability.md`), contract compatibility and older app versions (§9), security and privacy (§10, `security-review` skill), the style guide for UI work (`docs/engineering/style-guide.md`), and "product code never references the hub" (§4).
3. Mark each row ✅, ⚠️ justified, or ❌.
   - An unjustified ❌ stops the plan. Report it and ask the user to change the approach or the spec.
   - A justified deviation goes to Complexity Tracking.

## Step 5 — Phase 0: `research.md`

1. Open with `## Current state (verified in code, <date>)`: how the touched area works today.
   - Use graphify first when `<repo>/graphify-out/graph.json` exists, per `CLAUDE.md`.
   - Then use the `current-state-analyzer` agent; for independent questions, read-only `Explore` agents in parallel.
   - Every fact carries `file:line`.
2. **Bug only** (the work item is under `<bugRoot>`): next, `## Root cause (verified in code, <date>)`. Trace the spec's Bug Details repro steps to the defect, with `file:line` for each link in the chain. If reading the code can't confirm it, say so and carry it to Risks; never guess a root cause.
3. Add one section per decision: `## R<n> — <decision> (FR-###, SC-###)`, with **Decision**, **Rationale**, **Alternatives considered** and **Source**.
4. Resolve each Technical Context unknown here, or move it to Risks.
5. Quote short excerpts only, never whole files (§4).

## Step 6 — Phase 1: design artifacts

Write each file **only when it has content** (lean exception in the decisions ledger).

- **`data-model.md`**: entities, fields, relationships, validation rules from the requirements, and state transitions.
- **`contracts/<name>.md`**: every interface the change touches.
  - API request/response before → after: additive or breaking, consumers, behavior for app versions that won't update.
  - Push payloads, deep links, navigation arguments, ViewModel/component interfaces.
- **`quickstart.md`**: how to verify the change.
  - Prerequisites: variant, device, environment and Mockoon setup, from the profile.
  - The profile's build, lint and test commands, saying who runs each.
  - Targeted checks for the risky parts, each mapped to an FR or SC.
  - **Evidence Matrix**, when the work item touches a high-risk flow: login or identity verification (Jumio), the ISN ID wallet, geolocation, certificates, worker forms, or any third-party contract change.

    | # | Acceptance scenario / risk | Evidence type | How to run | Pass signal | Who runs |
    |---|---|---|---|---|---|

    - Every high-risk acceptance scenario gets at least one row.
    - Evidence types are limited to automated test, manual smoke, Mockoon-backed check, or "not automatable" (with the reason). Use only tooling the profile lists.

After the design, re-run the Rules Check and record the post-design result.

## Step 7 — Write `plan.md`

Use [`templates/plan-template.md`](templates/plan-template.md). Keep section order; remove optional sections that don't apply.

- **Summary**: for a bug, the verified root cause (from `research.md`) and the fix in one or two sentences each.
- **Project Structure**: the work item artifacts actually written, then the real source paths to create or modify, grouped by module and marked new or modified.
- **Implementation Sequence**: phases in the profile's layer order, each mapped to the FR/SC it delivers.
- **Third-Party Contract Changes**: say "None" when nothing changes. A breaking change is flagged explicitly and needs the user's confirmation (constitution §7, §9).
- **Cross-Stack Dependencies**: work this change needs in another repo, such as a Mockoon route for a new endpoint or parity in the other app. Each one needs its own work item (`/speckit-specify #<id>`); never plan another repo's code here (constitution §11).
- **Risks**: include every Open Question still in the spec.
- First write: `Approval Status: Pending`.

## Step 8 — Report

- Files written or updated, and the Approval Status.
- Rules Check summary (pre and post design), whether an Evidence Matrix was needed, and the open risks.
- Ask the user to review and approve `plan.md`. They edit the Approval block, or approve explicitly in chat.
- Next step: `/speckit-checklist` (optional) **before** approving, so the plan is approved with the checklist in hand instead of reset to Pending afterwards; then `/speckit-tasks` once the plan is Approved.

## Rules

- Writes only under `<refinementDir>/`. Never edits product code, `spec.md` or `pbi.md`, and never commits or pushes.
- Never invents a command, path, endpoint or version. A gap is an Open Question or a Risk.
- Artifacts in English. One work item, one stack.

## Differences from the iOS skill

| iOS `speckit-plan` | Here | Why |
|---|---|---|
| `setup-plan.sh` + `.specify/feature.json` | Folder contract + `workspace.config.json` | No `.specify/` in the hub |
| Constitution Check against `.specify/memory/constitution.md` | Rules Check against the stack profile's quality gates, the stack constitution when there is one (`constitution/ios/ios-constitution.md`), and hub constitution rules | Works for Android and Mockoon, which have no constitution yet |
| Generic "Options" source tree in the template | Real paths only, grouped by module | Empower repos have fixed layouts |
| Generic research agents | graphify + `current-state-analyzer` + `Explore`, read-only, with `file:line` | Reuse hub agents; ground decisions in code |
| No approval | `Approval Status` block (gate 1), reset to `Pending` on material change | Constitution §6 |
| No validation planning | Evidence Matrix in `quickstart.md` for high-risk flows | Absorbs the former `/speckit.validation-plan` |
| Single repo | Cross-Stack Dependencies section; other repos need their own work item | One work item, one stack |
| `update-agent-context.sh` skipped | Not applicable | The hub never edits a repo's `CLAUDE.md` |
| Extension hooks | Removed | No extension system in the hub |
