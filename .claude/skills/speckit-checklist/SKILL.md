---
name: speckit-checklist
description: Write a requirement-quality checklist ("unit tests for English") for one work item — checks that the spec and plan are complete, clear, consistent and measurable, not that the code works. Writes refinement/checklists/<domain>.md; /speckit-implement stops on unchecked items. User-invoked; run on the work item's branch after /speckit-plan.
argument-hint: "[focus, e.g. security, offline, accessibility]"
disable-model-invocation: true
---

# speckit-checklist

Ported from the `speckit-checklist` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). Differences are listed at the end.

**A checklist tests the requirements, not the implementation.**
- Wrong: "Verify the retry button works".
- Right: "Is the retry behavior after a failed load specified, including how many attempts? [Completeness, Spec §FR-007]".

If the spec is code written in English, the checklist is its unit-test suite.

**The reviewer owns the boxes.** `[x]` means a reviewer judged that the requirement meets the criterion. It never means the work is done. This skill writes every item unchecked and never ticks one. An agent evaluates items only when the reviewer asks it to. The one exception in `checklists/` is `requirements.md`, the spec-quality checklist that `/speckit-specify` writes and ticks and `/speckit-clarify` re-ticks; this skill never touches it.

**Best run before approving `plan.md`**, so the reviewer approves the plan with the checklist in hand. Run after approval, a gap it surfaces sends the plan back to Pending.

## Step 1 — Locate and load

1. Locate the work item, stack and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. **Refuse** if `<refinementDir>/plan.md` is missing; point to `/speckit-plan`.
3. Load only what you need: `spec.md`, `plan.md`, and `tasks.md`, `quickstart.md` and `contracts/` when present.

## Step 2 — Clarify intent (at most 3 questions, then up to 2 follow-ups)

1. Read the signals in the argument, the spec and the plan, and group them into at most 4 focus areas.
2. Ask only what changes the checklist, with `AskUserQuestion` and a recommended option first. Typical questions:
   - Focus area: security, offline, accessibility, contract, localization, UX states.
   - Depth: lightweight pre-review or formal gate.
   - Audience: author, reviewer or QA.
   - Explicit exclusions.
3. Ask at most 2 follow-ups, only when two or more scenario classes remain unclear. Never more than 5 questions in total.
4. **Defaults** when the user doesn't answer:
   - Depth: Standard.
   - Audience: Reviewer.
   - Focus: the top 2 areas.

## Step 3 — Write `<refinementDir>/checklists/<domain>.md`

Name the file after the focus, e.g. `security.md`, `offline.md`, `accessibility.md`, `api.md`.

- **New file:** IDs start at `CHK001`.
- **Existing file:** append, continuing the numbering. Never delete or rewrite existing items.

```markdown
# <Domain> Checklist: ADO-<id> <title>

**Purpose**: <what this checklist validates> · **Created**: <date> · **Spec**: ../../<descriptionDir>/spec.md
**Depth**: <…> · **Audience**: <…>
**Ownership**: reviewer-owned. `[x]` = the reviewer judged the requirement good enough, not "work done". `/speckit-implement` only reads the boxes.

## <Category>
- [ ] CHK001 <question about the requirement> [<Dimension>, Spec §<FR/SC/section>]
```

**Categories:**
- Requirement Completeness
- Clarity
- Consistency
- Acceptance Criteria Quality
- Scenario Coverage
- Edge Case Coverage
- Non-Functional Requirements
- Dependencies & Assumptions
- Ambiguities & Conflicts

**Item rules:**
- **Shape.** Each item is a question about what is written, missing, ambiguous or conflicting. Tag it with the quality dimension and a reference (`Spec §…`, `Plan §…`), or with `[Gap]`, `[Ambiguity]`, `[Conflict]`, `[Assumption]`.
- **Traceability.** At least 80% of items carry a reference.
- **Size.** Soft cap of 40 items. Merge more than 5 low-impact edge cases into one item.
- **Forbidden.** Items that test behavior: "Verify…", "Test…", "Confirm…", "Check that it renders/loads/clicks", and anything naming frameworks, APIs or classes.

**Mobile-relevant examples:**
- "Are empty, offline, unauthenticated and server-error states specified for every screen in scope? [Coverage]"
- "Is behavior defined for app versions in the field that won't receive this change? [Gap, Plan §Third-Party Contract Changes]"
- "Are screen-reader labels and large-text behavior specified for new controls? [Non-Functional]"
- "Is all new copy listed so it can ship in every app locale? [Completeness]"
- "Is the outcome after a denied permission specified? [Edge Case]"
- "Are 'quickly' and 'prominent' quantified? [Clarity, Spec §SC-002]"

## Step 4 — Report

- The file path, item count, and whether it was created or appended.
- The focus areas, depth and audience.
- Next steps:
  1. Work through the unchecked items by editing the spec or plan; `/speckit-clarify` helps.
  2. Approve `plan.md` (gate 1), if it isn't yet.
  3. `/speckit-tasks`.
- `/speckit-implement` stops while any checklist has unchecked items, unless the user explicitly proceeds.

## Rules

- Writes only under `<refinementDir>/checklists/`. Never edits the spec, plan or code.
- Every generated item is `[ ]`. Never ticks a box, unless the reviewer explicitly asks for help evaluating items.
- Never invents requirements; an item points at what is or isn't written. Artifacts in English.

## Differences from the iOS skill

| iOS `speckit-checklist` | Here | Why |
|---|---|---|
| `check-prerequisites.sh` | Folder contract | No `.specify/` in the hub |
| Questions as markdown tables in chat | `AskUserQuestion`, recommended option first | Hub convention |
| Web examples (hover states, desktop) | Mobile examples (states, older app versions, screen reader, locales, permissions) | Fits the apps |
| `.specify/templates/checklist-template.md` | Inline format | One file fewer |
| Silent on who ticks boxes | Reviewer owns the boxes; items always generated unchecked | Adopted from upstream Spec Kit 1.4.5 |
