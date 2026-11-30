---
name: speckit-smoke-tests
description: Plan and drive the manual smoke tests for one work item — derive them from the spec and quickstart, group them into batches from least to most invasive (Mockoon levers and dev menus first, then temporary code marked SMOKE-TEST-SETUP and reverted), drive one batch at a time while the user runs the app, and record results and snapshots in refinement/smoke-tests.md. User-invoked; run on the work item's branch after /speckit-implement.
argument-hint: "[plan-only | drive]"
disable-model-invocation: true
---

# speckit-smoke-tests

Ported from the `speckit-smoke-tests` skill in `MyIsn.iOS` (manual mode; a local, untracked copy there that no longer exists). It replaces the hub's former `/speckit.validate` command: real evidence now lives in `smoke-tests.md`, which `/speckit-finish` consumes. Every stack-specific value comes from the stack profile's `## Smoke-test recipes`. Differences are listed at the end.

## Arguments

| Argument | Runs |
|---|---|
| `plan-only` | Phases 1–3 (including the snapshot question); writes the file and stops |
| `drive` | Phase 4 on an existing `smoke-tests.md` (Phase 1 only to locate it) |
| none | Phases 1–3, then offers Phase 4 |

## Rules for every phase

- **Who runs what:**
  - **App stacks:** the user builds, runs and taps through the app; the agent never does. The agent may lint a temporary edit with the profile's lint command.
  - **Mockoon work item:** the agent runs the CLI and `curl` checks itself, per its profile.
- **Explain before editing source.** Describe each batch's change (file, function, what it forces) and wait for explicit approval. Writing `smoke-tests.md` and renaming screenshots need no approval.
- **Temporary edits only:**
  - **App code:** every simulation line ends with the profile's marker (`// SMOKE-TEST-SETUP`).
  - **Mockoon JSON**, which can't hold the marker: record each edit in `smoke-tests.md` and keep a copy of the original in the scratchpad.
  - **Reverting:** revert before the next batch, and never commit.
  - **Why approval is required:** this is an exception to "only `/speckit-implement` writes product code". The constitution amendment is still pending, so each batch's approval is recorded in `smoke-tests.md`.
- **Where edits may go:** only in the work item's stack repo, plus temporary Mockoon environment edits when a state has no lever. Never in the other app (constitution §11).
- **Never fabricate.** Every test traces to the spec, the quickstart or the diff. Every simulation point is a real file and function read at that range.
- **Failures are findings, not fixes.** Record them; the fix is `/speckit-addition`.
- **Resume safety.** On every start, before anything else:
  1. In the stack repo, run `git -C <repo> status --porcelain` and the profile's marker check (e.g. `rg -n "SMOKE-TEST-SETUP" <source roots>`).
  2. In Mockoon, run `git -C <mockoon> status --porcelain`.
  3. Tell the user about any leftover and revert it with approval. An uncommitted change that predates this session (the Mockoon profile lists one) is not yours: ask before touching it.
- **Log** per the profile's `## Agent protocol`.

## Phase 1 — Source and output

1. Locate the work item, stack, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills). The output is `<refinementDir>/smoke-tests.md`, plus `<refinementDir>/smoke-tests-screenshots/` when snapshots are requested.
2. Read the spec (acceptance scenarios, SC, FR, edge cases, non-functional notes) and `quickstart.md` (targeted checks, manual Evidence Matrix rows); `plan.md` and `tasks.md` as needed.
3. Read the real changes:
   - `git -C <repo> diff origin/<default>...HEAD --stat` and `git -C <repo> log origin/<default>..HEAD --oneline`, with the default branch from the profile;
   - the changed files where states are decided (request methods, repositories, state types), so simulations point at real code.
4. If `smoke-tests.md` already exists, ask whether to update it (keeping recorded results) or regenerate it.

## Phase 2 — Derive the tests

- **One test** per acceptance scenario, per buildable SC, and per manual Evidence Matrix row. Keep the spec's IDs (`US1-AS2`, `SC-003`, `EM-4`).
- **Each test** is a concrete step with its expected result, e.g. "Submit the form with a required field blank → inline error, nothing submitted".
- **Prerequisites** per test: data state, network, feature flag, permission, account, fresh install or cold start.
- **Non-functional checks** the spec calls out: screen reader, large text, offline, locales. Known gaps already recorded in the spec are notes, not tests.

## Phase 3 — Batches

A batch is one reversible setup that makes several tests reachable in a single run. Order the batches from least to most invasive:

1. **Batch A, no code.**
   - Mockoon levers from the Mockoon profile (header suffix `+mock-<scenario>`, query, path, body).
   - The app's dev menu: iOS Dev Menu, Android Dev Options.
   - Flag toggles, OS settings, airplane mode.
2. **Batches B, C1, C2…, one code change each,** from the profile's code recipes. Split a batch when two tests need contradictory states (e.g. "list empty" vs "list fails").
3. **Mockoon state without a lever:** a temporary edit of the response's `default` or body, recorded and restored with `git -C <mockoon> restore <file>`.

Each batch in the file has:
- **Forces:** one line.
- **Change:** each file and function, with a before/after snippet carrying the marker.
- **Manual steps:** install or cold start, Mockoon environment, dev-menu setting, flag, account.
- **Tests:** `- [ ] <ID> · <steps> → <expected>`, plus 📸 checkpoints.
- **Revert:** restore the files, then a clean `git status` and an empty marker check.
- **Approval:** recorded when given.
- **Result:** filled in during Phase 4.

**Not covered:** tests no reasonable setup can reach (real backend data, a second device, a server push) go in a Not covered table with the reason. They also appear in the summary, so they aren't dropped.

**Troubleshooting** (include in the file):

| Symptom | Cause | Fix |
|---|---|---|
| The target screen is unreachable | The forced state also blocks the screen that leads there | Arm the stub on the target screen, not at launch |
| The empty/offline state never shows | A cache answers first | Skip the cache apply for the batch; cold start |
| A row that should open empty isn't listed | The parent list filters out empty children | Return a child that exists but whose content is empty |
| The wrong state shows | Another branch of the view's state logic wins | Re-read the state switch; force the exact case |
| Retry never succeeds | The stub always fails | Fail only on the first call |
| Another batch's state shows | Batches overlapped | Revert everything; re-apply only the current batch |

### Phase 3b — Snapshots (always asked, also in `plan-only`)

Ask with `AskUserQuestion`: snapshots for the **PR description**, an **audit/design review**, **both**, or **none**.

Unless none:
1. Give the screenshots folder. The user may save anywhere, under any name.
2. **Capture standard:** the profile's device and locale, one state per image, nothing cropped.
3. Propose a `SNAP-nn` list (ID · batch/test · screen and state · why · target):
   - **PR target:** new or changed UI states, and before/after pairs where useful. The "before" image is captured on the default branch, as a manual step.
   - **Audit target:** error, empty, offline and edge states.
4. Let the user trim the list.
5. Place each checkpoint in the batch that produces its state.

**Gate:** summarize the path, test count, batch count (how many need no code), not-covered count and snapshot count. With `plan-only`, stop. Otherwise ask whether to start driving.

## Phase 4 — Drive the batches (one at a time, in file order)

1. **Explain** the batch's change and wait for approval. Batch A has no change; go to step 3.
2. **Apply** exactly the planned change, with the marker; run the profile's lint fix on the touched files.
3. **Hand over** the batch's tests, steps and 📸 checkpoints. For a Mockoon work item, run the `curl` checks yourself and quote the real responses.
4. **Wait** while the user runs the app. Collect pass/fail per test ID and any dropped images.
5. **Take in the snapshots before reverting,** so a bad capture can be retaken:
   - read each image and identify the state from what it shows, never from the filename;
   - copy it as `snapNN-<screen>-<state>.png` (lowercase, hyphens) into the screenshots folder;
   - tick the checkpoint and flag duplicates or gaps.

   Leave the user's originals in place.
6. **Record the results.** Tick passes; write failures inline as `❌ <what happened>`, keeping the expected result for comparison.
7. **Revert.** Restore the batch's files (`git -C <repo> restore <files>`, and Mockoon the same way). Confirm a clean `git status` and an empty marker check.
8. **Log** the batch, then move to the next one.

If a batch doesn't produce its state, use the troubleshooting table. Explain the adjusted change and get approval again before applying it.

## Phase 5 — Summary

```
Smoke tests: <path> — <n> tests in <n> batches (<n> need no code)
Passed: <n> · Failed: <n> (<IDs>) · Not covered: <n> (<reasons>)
Snapshots: <n>/<n> in <folder> — missing <IDs and why>
Tree: clean in <repo> (and Mockoon); no SMOKE-TEST-SETUP markers remain
```

Next step:
- **Failures:** `/speckit-addition`, then re-run the failed batch with `drive`.
- **All passed:** `/speckit-finish`.

## Differences from the iOS skill

| iOS `speckit-smoke-tests` | Here | Why |
|---|---|---|
| Speckit or standalone mode; standalone files at the repo root | Always the work item's `refinement/smoke-tests.md` | Results feed `/speckit-finish`; nothing left in the product repo |
| iOS recipes (`+Requests` stubs, Dev Menu, `ServiceError`), `rg … Empower StyleKit` | The profile's recipes, marker and source roots | Same skill works for Android (Dev Options, MOCKING, repository stubs) |
| Agent mode: AXe/simctl driver, Mockoon controller, temporary permission rules in `.claude/settings.local.json` | Not ported (manual mode only) | Decision: agent mode deferred; no self-granted permissions |
| Mockoon as an optional manual step | Mockoon levers first (Batch A); lever-less states via recorded, restored JSON edits | Fewer code edits; works for both apps |
| No evidence hand-off | Results and approvals recorded for `/speckit-finish` | Absorbs the former `/speckit.validate` |
