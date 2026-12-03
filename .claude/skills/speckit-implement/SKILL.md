---
name: speckit-implement
description: Execute one work item's approved tasks.md in its stack repo, phase by phase — delegating to the repo's own skills, applying the stack's test policy, stopping at the end of every phase for review and a ready-to-paste commit message (the user commits). User-invoked; run from the hub on the work item's branch after tasks.md is Approved.
argument-hint: "[optional: phase or task IDs to start from]"
disable-model-invocation: true
---

# speckit-implement

Ported from the `speckit-implement` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). It replaces the hub's former `/speckit.implement` command. Every stack-specific value comes from the stack profile. Differences are listed at the end.

This is the step that writes product code, only in the work item's stack repo, and only against an approved `tasks.md` (constitution §4).

## Step 0 — Check gate 2

1. Locate the work item, stack, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. Read `<refinementDir>/tasks.md`. If it's missing, refuse and point to `/speckit-tasks`.
3. If its Approval Status isn't `Approved`, stop and say gate 2 is pending.
   - Only an explicit, in-the-moment override from the user lets you continue.
   - Record the override in `tasks.md`'s Approval Notes (constitution §5).

## Step 1 — Repo and branch

- The repo is the work item's stack repo. Never write to any other product repo in this run; one product repo per session (constitution §11, enforced by the hub's hook for the two apps). In the hub, write only `tasks.md` and the files that `[HUB]` tasks name.
- Run `git -C <repo> branch --show-current` and `git -C <repo> status --porcelain`.
  - **Protected branch** (`main`, `master`, `develop`, `dev`): refuse (constitution §4).
  - **Expected branch:** the same name as the hub branch, created by `/speckit-specify`.
    - It exists but isn't checked out: ask before switching (`git -C <repo> switch <branch>`).
    - It doesn't exist: refuse and point to `/speckit-specify`.
  - **Changes that the tasks don't explain:** ask how to proceed. Never stash, reset or discard on the user's behalf.

## Step 2 — Checklist gate

If `<refinementDir>/checklists/` exists:
1. Count the items in every file (`- [ ]`, `- [x]`, `- [X]`) and show a table: `| Checklist | Owner | Total | Checked | Unchecked | Status |`. `requirements.md` is the spec-quality checklist that `/speckit-specify` and `/speckit-clarify` maintain (owner: agent); every other file belongs to the reviewer (see `speckit-checklist`). This gate only reads the boxes and never changes a marker.
2. If any item is unchecked, stop and ask: "Some checklists have unchecked items. Proceed with implementation anyway?"
   - "No" halts.
   - "Yes" is recorded in `tasks.md`'s Approval Notes.

## Step 3 — Load the context

- **Required:** `tasks.md` and `plan.md`.
- **Per phase, not up front:** the parts of `research.md`, `data-model.md`, `contracts/` and `quickstart.md` that the current phase's tasks cite or whose files they touch. Loading them all for the whole run fills the context in the longest session of the flow.
- **The whole profile.** Also read its `## Rule sources` that match the files the tasks touch; for UI work that includes the hub's `docs/engineering/style-guide.md`.
- **The stack constitution**, when there is one ([contract](../speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills)): code written here never breaks a principle or Hard Constraint. A task that would is reported, not implemented around.
- **The profile's `## Agent protocol`:** follow it in the repo, e.g. continue or create its `.ai-logs/` entry through shell redirection.

## Step 4 — Execute, phase by phase

Work in the order of `tasks.md`: Setup, Foundational, each story, Polish.

- **Order:** respect dependencies. Tasks marked `[P]` may run together; tasks on the same file run one after another.
- **Repo skills:** every task listed in the Skills & Gates block goes through that repo skill. A hub session doesn't register a product repo's skills, so read `<repo>/.claude/skills/<skill>/SKILL.md` (iOS: a link to `.github/skills/`) and follow it; use the Skill tool only if that skill is listed as available. Never hand-write a pattern a repo skill covers.
  - **Hub rules still apply inside a repo skill.** Skip any step that commits, pushes or stages. When a repo skill asks to run a build or test that the profile says the user runs (e.g. `figma-implement-ios`'s StyleKit `xcodebuild build` on iOS), give the user the exact command and record the result they report.
- **Test policy:** follow the profile's `## Test policy`.
  - Gate task: ask with `AskUserQuestion`, then write the answer under the task (`→ <yes|no>, <date>`) and run the test tasks only on "yes".
  - No gate: write the tests where the tasks put them, with the profile's test skill.
- **Figma:** when the profile's `figma-ui` skill is mandatory for a view with a Figma spec, run it before writing that view; ask for the URL if it isn't in the artifacts. It needs Figma tools (the claude.ai Figma connector, per the profile's `figma-ui` row); if none are available, stop and tell the user instead of hand-writing the layout.
- **Strings:** user-facing text follows the profile's `## Localization`; never hardcode it.
- **No hub references:** product code never references the hub — no comment, string, test name or doc pointing at `.claude`, `specs/pbis`, specs or tasks (constitution §4).
- **`[HUB]` tasks** (the `## Hub updates` section) run with the Polish phase: edit only the hub doc the task names (`docs/engineering/api-contracts.md`, or the parity table in `docs/product/README.md`), from the plan's contract or flow change. They are not part of the product repo's commit message; they're committed with the hub's work item files (`/speckit-pull-request` hand-off).
- **Progress:** mark each finished task `[X]` in the hub's `tasks.md`.
- **Failures:** if a non-parallel task fails, stop and report. If a `[P]` task fails, continue with the others and report it.
- **Plan turns out wrong:** stop and report. Don't improvise a different approach; the fix is `/speckit-plan` (and `/speckit-tasks`) or `/speckit-addition`.

## Step 5 — Phase-end checkpoint (hard stop after every phase)

1. **Self-review** the phase's diff: naming, duplication, missed edge cases, drift from the profile's quality gates and the stack constitution's Hard Constraints.
2. **Lint** the changed files with the profile's command.
3. **Builds and tests**, as the profile's `## Build, lint and test` says:
   - **The agent runs them:** run the profile's command (narrowed to the affected modules when it allows) and quote the real result.
   - **The user runs them:** list the suites or targets to run and ask for the results. Record them as the user reports them.

   A test task is marked `[X]` only once its result is real.
4. Print `### Phase: <name>`: tasks done, files touched, lint and test results, and review notes. Offer improvements; never apply them automatically.
5. Ask exactly: **"Ready to proceed to the next phase? (yes/no)"**
   - **No:** halt and let the user direct the changes. Don't produce a commit message yet.
   - **Yes:** invoke the `commit-message` skill for this repo and show the title and body as a copy-paste block, with the files it covers. Then **stop**.
6. **Commit hand-off.** Never `git add`, `commit` or `push` (the hub's settings also deny commit and push). Touch nothing for the next phase until the user says they committed. Then ask: "Start the next phase (<name>)? (yes/no)".

## Step 6 — Completion

- Verify every task is `[X]` or explicitly deferred with a reason.
- Check the implementation against the spec's acceptance scenarios and the plan.
- Report: what was done, the test results as they actually ran or were reported, and anything deferred.
- Next step: `/speckit-converge` to check the code against the spec, plan and tasks and turn any gap into new tasks; then `/speckit-smoke-tests` for the manual checks. Recommend them; don't invoke them.

## Rules

- One product repo, the stack's (plus `tasks.md` and `[HUB]` files in the hub). Never on a protected branch. Never commit, push or deploy.
- Never reports a check as passed unless it ran, or the user reported it (constitution §5).
- Never edits CI/CD, signing, secrets or release configuration (constitution §5).

## Differences from the iOS skill

| iOS `speckit-implement` | Here | Why |
|---|---|---|
| `check-prerequisites.sh` | Folder contract | No `.specify/` in the hub |
| Repo rules hard-coded (Swift skills, StyleKit, SwiftLint, `.ai-logs`) | Read from the profile (`Repo skills`, `Test policy`, `Localization`, `Agent protocol`) | Same skill works for Android |
| Never builds or runs tests | Who runs them comes from the profile: user on iOS, agent on Android and Mockoon | Each repo's own rule |
| `.gitignore` verification for Swift patterns | Removed | Not the hub's concern |
| No approval or branch checks | Gate 2, protected-branch refusal, branch must match the hub's | Constitution §4–§6 |
| `commit-description` (repo skill) | Hub `commit-message`, convention from the profile | One skill for every stack |
| Extension hooks | Removed | No extension system in the hub |
| Checklist gate table says Completed/Incomplete | Checked/Unchecked; the gate never changes a box | Adopted from upstream Spec Kit 1.4.5 |
