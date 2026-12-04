---
name: speckit-addition
description: Apply a small follow-up change (bug fix, UX tweak, smoke-test failure, review finding) to an already-implemented work item — a brief spec-impact check, the exact spec/tasks edits for approval, then a focused implementation in the stack repo. User-invoked; run on the work item's branch after /speckit-implement.
argument-hint: "\"<the change: what and where>\""
disable-model-invocation: true
---

# speckit-addition

Ported from the `speckit-addition` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). It is the light loop after `/speckit-implement`: fix, adjust and polish until the work item behaves as specified, without re-running plan and tasks. Every stack-specific value comes from the stack profile. Differences are listed at the end.

## Step 1 — Locate and check

1. Locate the work item, stack, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. Require `spec.md`, `plan.md` and `tasks.md`. If any is missing, refuse and name the skill that creates it.
3. Do the same repo and branch checks as `/speckit-implement` Step 1: the stack repo only, never a protected branch, and on the work item's branch.
4. The argument is the change request. If it's empty, ask for it.

## Step 2 — Brief spec-impact check

Keep it light: load only the parts of the artifacts the change touches.

- **Impacted requirements:** which FR, SC or acceptance scenarios the change touches.
- **Contradictions:** with the spec, a plan decision, the profile's quality gates, the stack constitution's principles and Hard Constraints (when there is one, per the [contract](../speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills)) or a hub rule. A conflict with a quality gate, the stack constitution or the hub constitution is **CRITICAL**: resolve the design first; never implement around it.
- **Scope:**
  - Is this a minor change to this work item, or new scope?
  - New scope needs its own Azure DevOps work item. Say so and stop; `/speckit-specify` runs only on a real work item.

## Step 3 — Propose, then wait

Show one compact block:
1. **Impacted requirements**, by ID.
2. **Contradictions or rule conflicts**, or "None found".
3. **The exact edits** to `spec.md` and `tasks.md`: amended FR or acceptance scenario; new tasks continuing the `T###` numbering, tagged with their story, with file paths, the repo skill and an impact snippet as `/speckit-tasks` writes them. Or "No spec changes required — pure implementation fix".

Ask exactly: **"Apply these spec/tasks updates and start the change? (yes/no)"**. Edit nothing before a "yes".

## Step 4 — Implement (one focused pass)

1. **Artifacts first:** apply the approved `spec.md` and `tasks.md` edits.
   - If `tasks.md` is `Approved`, append to its Approval Notes: `<date> — addition: <summary> (approved in chat)`.
   - A change big enough to need re-planning isn't an addition: stop and point to `/speckit-plan`.
2. **The code**, following the profile like `/speckit-implement` does:
   - repo skills for covered patterns;
   - the test policy;
   - localization;
   - the agent protocol;
   - no hub references in product code.
3. **Checks:** lint fix and lint on the changed files. Builds and tests as the profile's `## Build, lint and test` says: the agent runs them, or the user runs them and you record what they report.
4. **Bookkeeping:** mark the new tasks `[X]`.
5. **Commit message:** offer `commit-message`. The user commits.

## Step 5 — Report and next step

Summarize what changed (files, behavior now) and suggest the next step:
- **The change fixed a smoke-test failure:** re-run that batch with `/speckit-smoke-tests drive` (name the batch and test IDs).
- **More tweaks:** `/speckit-addition` again.
- **Done:** `/speckit-finish`.

## Rules

- Check before coding; never silently change scope; never fabricate requirements or contradictions.
- Never commits or pushes; never edits another repo.

## Differences from the iOS skill

| iOS `speckit-addition` | Here | Why |
|---|---|---|
| `check-prerequisites.sh` + `.specify/feature.json` | Folder contract | No `.specify/` in the hub |
| Constitution authority = iOS constitution | Profile quality gates + the stack constitution when there is one + hub constitution | Works for every stack |
| New scope → `/speckit-specify <description>` | New scope → a new Azure DevOps work item, then `/speckit-specify #<id>` | `/speckit-specify` runs only on a real work item |
| Swift skills, SwiftLint, "never run tests" hard-coded | From the profile | Same skill works for Android |
| No approval record | Note appended to an approved `tasks.md`'s Approval Notes | Decisions live in artifacts (constitution §6) |
| Refreshes `study-topics` | Not yet (optional later phase) | Deferred by decision |
| `.ai-logs` decision logging | The profile's agent protocol in the repo; decisions that change artifacts recorded in them | Hub rule: chat-only decisions don't count |
