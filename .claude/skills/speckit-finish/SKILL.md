---
name: speckit-finish
description: Close one work item and set the hub's third gate — work item alignment (the live Azure DevOps work item vs pbi.md and spec.md), mechanical checks from the stack profile, code review, QA traceability against the spec and smoke tests, then write refinement/finish.md with the Ready for PR / Not Ready verdict, an out-of-code changes checklist and the PR description. Fixes are recommended as /speckit-addition prompts, never applied here. User-invoked; run on the work item's branch after /speckit-smoke-tests.
argument-hint: "[optional: narrow the scope, e.g. 'skip code review']"
disable-model-invocation: true
---

# speckit-finish

Ported from the `speckit-finish` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). It replaces the hub's former `/speckit.review` command. Its verdict is the hub's third formal gate ([constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)), now recorded in `finish.md` instead of living only in chat. Every stack-specific value comes from the stack profile. Differences are listed at the end.

**This skill never edits product code.** Fixes go through `/speckit-addition`.

## Step 1 — Context

1. Locate the work item, stack, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. Require `spec.md`, `plan.md` and `tasks.md`. Note any open tasks (not `[X]` and not explicitly deferred): each one is a blocking finding.
3. Read the rest:
   - `quickstart.md` (Evidence Matrix);
   - `checklists/` (open items are findings);
   - `smoke-tests.md`:
     - open failures are blocking;
     - if the file is missing, that's a blocking finding unless the user explicitly accepts the risk, and you recommend `/speckit-smoke-tests`.
4. **The real changes:**
   - `git -C <repo> fetch origin <default>` (read-only; say so if offline);
   - `git -C <repo> diff origin/<default>...HEAD --stat`, `git -C <repo> log origin/<default>..HEAD --oneline`, and `git -C <repo> rev-parse HEAD`.

   Everything below is grounded in this diff. Never report a change that isn't there.
5. **Hub boundary:** any comment, string, test name or doc in the diff that cites the hub (`.claude`, `specs/pbis`, `specs/bugs`, specs, tasks) is a 🔴 Must Fix (constitution §4).
6. **Convergence:** find the last `converge:` line in `tasks.md`'s Approval Notes. Record it in the header. If there is none, or code was committed after the sha it names, recommend `/speckit-converge`. This is a 🟡 Should Fix, not a blocker.

The user's argument may narrow the scope, e.g. "skip the code review". Honor it, and record the reduced scope in the verdict.

## Step 2 — Stage 0: work item alignment (Azure DevOps MCP, read-only)

Checks that nothing in the work item was left behind between Azure DevOps, `pbi.md` and `spec.md`. It runs first because a gap found here changes what the later stages review.

1. **Fetch the live work item** with the `wit_work_item` tool of the hub's `azure-devops` MCP server, using the same calls as [`/speckit-specify` Step 2](../speckit-specify/SKILL.md#step-2--fetch-the-work-item-azure-devops-mcp-read-only): `get` (`expand: "All"`), `list_comments`, and `list_revisions`. Only revisions after the `fetched <ISO timestamp>` line in `pbi.md` matter.
   - If the server isn't connected, ask the user to enable it with `/mcp` and wait. If they decline, record Stage 0 as `Not run` and treat it as a blocking finding unless the user explicitly accepts the risk. Never fall back to `pbi.md` alone and call it a pass.
   - Never write to Azure DevOps or edit `pbi.md`.
2. **Snapshot drift:** compare the live Title, Description, Acceptance Criteria, Repro Steps / System Info (bugs) and comments with `pbi.md`. Any requirement-bearing change after the snapshot, such as a new or reworded acceptance criterion or a comment that settles behavior, is a finding. Name the revision or comment, with its date.
3. **Coverage:** split the live Description, Acceptance Criteria, Repro Steps and requirement-bearing comments into individual requirements, keeping the source wording. Map each one to `spec.md`:
   - `covered`: an FR, SC or acceptance scenario says it. Cite the ID.
   - `excluded`: Out of Scope, Assumptions or the Clarifications log records it on purpose. Cite the line.
   - `missing`: nothing in `spec.md` covers it, or the spec says something different.

   Match on meaning, not wording: `pbi.md` keeps the source language and `spec.md` is in English.
4. **Grading:** a `missing` requirement or a requirement-bearing drift is a 🔴 Must Fix. A drift that changes no requirement (e.g. a typo fix or a state change) is 🟢.
5. **If there is any 🔴:** list the gaps, each with a ready-to-paste `/speckit-addition "<add or amend FR/scenario X in spec.md from ADO <source>, then implement it in <area>>"` prompt. Say plainly when a gap looks like new scope: `/speckit-addition` will stop and ask for its own work item. When the drift came from Azure DevOps, suggest refreshing `pbi.md` with `po-pbi-sync` too. Then ask with `AskUserQuestion`: **Stop here and fix (Recommended)** or **Continue the remaining stages**. If the user stops, write `finish.md` with Stage 0 filled in, the later stages marked `Not run`, and the verdict **Not Ready for PR**.

## Step 3 — Stage 1: mechanical checks

Use the profile's `## Build, lint and test`:

- **The agent runs them:** run the profile's pre-PR gate and unit tests. For Mockoon, the JSON, merge and CLI checks plus the route `curl`s. Quote the trimmed real output with the command that produced it.
- **The user runs them:** run the lint you're allowed to run, then ask with `AskUserQuestion` whether a clean build and the full unit-test run passed, on the profile's device and locale. Record the answer as given. "No" or "not yet" is a blocking finding, never a pass.

Results are `Passed`, `Failed` or `Not run`; never claim one that didn't happen (constitution §5). A Stage 1 failure makes the verdict **Not Ready for PR**. Still finish the file so the findings are recorded.

## Step 4 — Stage 2: code review

- **Code review**, two passes on the same diff range (`origin/<default>...HEAD` from Step 1.4), findings merged and deduplicated:
  - **`code-reviewer` agent** (the hub's lens: artifacts, repo standards, style guide, observability, contracts, hub boundary). Give it the work item folder, the repo path, the diff range, the profile and the stack constitution when there is one.
  - **The built-in `code-review` skill** on the stack repo for correctness bugs. Effort: `medium` by default; `high` when the plan has a third-party contract change or a Cross-Stack Dependency.
- **Quality gates:** check every item of the profile's `## Quality gates`, as PASS or FAIL with `file:line` evidence.
- **Stack constitution**, when there is one ([contract](../speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills)): check every Hard Constraint the same way. A broken Hard Constraint or NON-NEGOTIABLE principle is a 🔴 Must Fix.
- **Repo skills:** check that tasks listed in the Skills & Gates block went through their repo skill.
- **UI changes:** check them against the hub's `docs/engineering/style-guide.md`. A value the guide doesn't document is an open question, not a failure.
- **Sort the findings:** 🔴 Must Fix · 🟡 Should Fix · 🟢 Looks Good.

## Step 5 — Stage 3: QA and spec

- **`qa-reviewer` agent:** give it the work item folder, the repo path and the diff range.
  - Trace every acceptance scenario and buildable SC to real evidence: automated tests (Stage 1) or smoke results (`smoke-tests.md`).
  - Check every Evidence Matrix row.
  - Verify the security considerations, and flag undocumented drift from the spec.
- **`cross-platform-reviewer` agent:** only when the plan's Cross-Stack Dependencies name a sibling work item whose folder exists. Pass both folders, and each repo's path and diff range (`origin/<default>...<work item branch>`).
- **Security & Privacy Considerations** in the spec: each item verified with the `security-review` lens, as part of the `qa-reviewer` output.
- **Coverage gaps:** a scenario with no evidence is a gap. It blocks unless the user explicitly accepts the risk; record the acceptance.

## Step 6 — Verdict

**Ready for PR** only when all of these hold:
- Stage 0 ran against the live work item and every requirement is `covered` or `excluded`, or the user accepted each gap on record;
- Stage 1 passed, with real results;
- no 🔴 Must Fix;
- every acceptance scenario has evidence or a recorded risk acceptance;
- no open smoke-test failure;
- every task is done or explicitly deferred;
- checklists are complete, or the user proceeded past them on record.

Otherwise the verdict is **Not Ready for PR — <reasons>**.

## Step 7 — Write `<refinementDir>/finish.md`

Rewrite the file on every run, keeping a one-line history of earlier verdicts.

```markdown
# Finish: ADO-<id> <title>

**Verdict**: Ready for PR | Not Ready for PR — <reasons>
**Date**: <date> · **Repo**: <repo> · **Branch**: <branch> · **Head**: <short sha>
**Scope**: full | <what the user narrowed>
**Converge**: <date — converged | Phase N added> at <sha> | not run
**Previous verdicts**: <date — verdict>, …

## Stage 0 — Work item alignment
**ADO Rev**: <live rev> · **pbi.md snapshot**: <fetched timestamp> · **Drift**: none | <revs/comments>
| Work item requirement (source wording) | Source | spec.md | Status |
## Stage 1 — Mechanical
| Check | Command | Run by | Result |
### Key output
## Stage 2 — Code review
🔴 Must Fix · 🟡 Should Fix · 🟢 Looks Good
| Quality gate | Status | Evidence |
## Stage 3 — QA traceability
| Scenario / SC / Evidence row | Evidence | Status |
## Risk acceptances and overrides
## A. Out-of-code changes
## B. Pull request description
```

**A. Out-of-code changes.**
- Match the diff against the profile's `## Out-of-code checklist`.
- List only the categories the diff actually touches, as `- [ ]` items naming the specific flag, file or endpoint.
- Add the plan's Cross-Stack Dependencies (e.g. the Mockoon work item a new endpoint needs).
- If nothing applies, write "No out-of-code changes detected". Note that this list is pasted into the PR or work item by hand.

**B. Pull request description.**
- Fill the PR template named in the profile's `## Identity`. Keep it brief, a few sentences per section.
- **Title:** `ADO-<id>: <title>`. Take the ID from the branch, never guessed; the title comes from the spec.
- **Work item:** `AB#<id>` (a bare `#<id>` links a GitHub issue).
- **Description:** 2–4 sentences from the spec's summary and the actual diff.
- **Root Cause / Solution:** only for bugs: the root cause from `research.md`'s "Root cause (verified in code)" section, the solution from the plan's Summary and the actual diff.
- **Links:** the work-item URL. A Figma URL only if one appears in the artifacts.
- **Testing Steps:** from the acceptance scenarios, grouped by story.
- **Screenshots:** `- [ ]` items from `smoke-tests-screenshots/`.
- **Commit messages:** from `git log`.
- **Repo checklist items** (e.g. coverage, scans): tick them only when the evidence above shows they're done.
- **No template** (Mockoon): Description, Testing Steps and Work Item only.

## Step 8 — Fixes and wrap-up

- For each 🔴 and 🟡 finding (Stage 0 gaps first), give a ready-to-paste `/speckit-addition "<what to change and where>"` prompt. Recommend only; don't invoke it.
- **Ready for PR:** say exactly "All stages passed. You can now run `/speckit-pull-request`."
- **Not Ready:** list the blockers and stop. Re-run `/speckit-finish` after the fixes.
- Remind the user to work through section A.

## Rules

- Writes only `<refinementDir>/finish.md`. Never edits code, `pbi.md` or `spec.md`, never writes to Azure DevOps, never commits or pushes, never opens the PR.
- Never fabricates a result, an ID, a link or a commit. One repo per run.

## Differences from the iOS skill

| iOS `speckit-finish` | Here | Why |
|---|---|---|
| Constitution + quality gates of the iOS repo, hard-coded | The profile's quality gates + the stack constitution's Hard Constraints when there is one + hub rules | Works for every stack |
| Asks the user for build/test results | Who runs them comes from the profile: user on iOS, agent on Android and Mockoon | Each repo's own rule |
| No formal verdict | Verdict = gate 3, written in `finish.md` | Absorbs the former `/speckit.review`; the verdict no longer lives only in chat |
| Optional `/code-review` | Three stages with the hub's `code-reviewer`, `qa-reviewer` (and `cross-platform-reviewer` for sibling work items) | Reuses the hub's review lenses |
| Out-of-code categories for iOS only | The profile's `## Out-of-code checklist` + Cross-Stack Dependencies | Android and Mockoon have their own |
| No check against the source work item | Stage 0 re-reads the live Azure DevOps work item and checks that `pbi.md` and `spec.md` cover all of it | Catches requirements dropped by the spec or added in Azure DevOps after `/speckit-specify` |
| Writes the study guide | Not yet (optional later phase) | Deferred by decision |
