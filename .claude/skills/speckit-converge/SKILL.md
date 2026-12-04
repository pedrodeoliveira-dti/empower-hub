---
name: speckit-converge
description: After /speckit-implement, check the stack repo's code against one work item's spec, plan and tasks — grading every gap as missing, partial, contradicts or unrequested — then, after the user confirms, append the remaining work as a Convergence phase at the end of tasks.md for /speckit-implement to finish. Never edits code, the spec or the plan. User-invoked; run on the work item's branch.
argument-hint: "[optional focus, e.g. a user story or FR ids]"
disable-model-invocation: true
---

# speckit-converge

Ported from the upstream Spec Kit 1.4.5 `/speckit.converge` command (`templates/commands/converge.md` in github/spec-kit). The iOS repo never had it. Every stack-specific value comes from the stack profile. Differences are listed at the end.

**The question it answers:** does the code do what the spec, plan and tasks say, no less, no more, and nothing against them? A ticked task is not evidence; the code is.

It sits between `/speckit-implement` and `/speckit-smoke-tests`, and can be run again after `/speckit-addition`. It is not a diff tool: it looks at the code as it is now, not at git history.

## Step 1 — Locate and load

1. Locate the work item, stack, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. **Refuse** if `spec.md`, `plan.md` or `tasks.md` is missing, naming the skill that creates it.
3. **Refuse** if no task in `tasks.md` is `[X]`: nothing has been implemented yet; point to `/speckit-implement`.
4. Check the repo is on the work item's branch (`git -C <repo> branch --show-current`). If it isn't, say so and ask before going on; never switch branches here.
5. Load only what you need:
   - **spec:** FR-###, SC-### that need buildable work (not post-launch KPIs), user stories with their acceptance scenarios, edge cases, Third-Party Contract Impact, Out of Scope.
   - **plan:** technical decisions, Project Structure and Implementation Sequence (the files and components it names), Third-Party Contract Changes, Observability.
   - **tasks:** every task with its ID, phase, file paths and Skills & Gates block, whatever its checkbox says.
   - **`data-model.md`, `contracts/`**, when present.
   - **Rules:** the profile's `## Quality gates` and the `## Rule sources` that match the files in scope; the stack constitution's principles and Hard Constraints, when there is one ([contract](../speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills)); hub constitution §4, §7, §9, §10; for UI, `docs/engineering/style-guide.md`.

## Step 2 — Build the intent inventory

- One stable key per obligation: `FR-003`, `SC-002`, `US1/AC2`, `plan: <decision>`, `T014`, `rule: <profile gate or §>`.
- **Code scope:** the files the plan and tasks name, plus what a search for each requirement's concepts finds in the stack repo. Use the repo's graphify graph first when it has one (`CLAUDE.md` → Code Exploration). Stay inside that scope; don't audit the whole app.
- Apply the focus argument, if any, by narrowing the inventory, and say so in the report.

## Step 3 — Assess the code and grade each gap

Read the code in scope and record a finding only where there is a gap:

| Gap type | Meaning |
|---|---|
| `missing` | The required work isn't in the code at all |
| `partial` | It exists but doesn't fully meet the requirement, scenario or plan decision (e.g. the error state is handled but the empty state isn't) |
| `contradicts` | The code conflicts with the spec, the plan, a profile quality gate or a hub rule |
| `unrequested` | The code does something nobody asked for. Surfaced for awareness only; never deleted here |

- **Check every task,** ticked or not, and for a fix applied over an earlier task, check the resulting behavior.
- **Severity:**
  - **CRITICAL:** breaks a profile quality gate, a stack-constitution Hard Constraint or NON-NEGOTIABLE principle, or a hub constitution rule; or a `missing`/`contradicts` gap that blocks a P1 story.
  - **HIGH:** `missing` or `partial` on a core requirement or acceptance scenario.
  - **MEDIUM:** `partial` on a secondary requirement; `unrequested` work with unclear reason.
  - **LOW:** polish; low-risk `unrequested` work.
- **Evidence:** each finding cites the file (and the area or lines) it is based on. Never report a gap you didn't see in the code, and never report one as fixed without reading it.
- **Out of reach for reading:** behavior only a device can show (animation, layout on a real screen, push delivery) is not a gap here. Note it for `/speckit-smoke-tests`.

## Step 4 — Report the findings (nothing written yet)

```markdown
## Convergence Findings — ADO-<id>

| ID | Gap type | Severity | Source | Evidence | Remaining work |
|---|---|---|---|---|---|
| F1 | partial | HIGH | US2/AC3 | `<file>`: no empty state | Add the empty state |

Checked: <n> requirements and scenarios · <n> plan decisions · <n> tasks · <n> rules
Findings: missing <n> · partial <n> · contradicts <n> · unrequested <n> — CRITICAL <n> · HIGH <n> · MEDIUM <n> · LOW <n>
```

- **No findings:** report **"Converged — the code satisfies the spec, plan and tasks."** with the counts. Append one line to `tasks.md`'s Approval Notes, `<date> — converge: converged at <short sha>` (`git -C <repo> rev-parse --short HEAD`), so `/speckit-finish` can show it; change nothing else. Next step: `/speckit-smoke-tests`.
- **Findings:** ask "Append <n> tasks to tasks.md as Phase <N>: Convergence? (yes/no)". `tasks.md` has passed gate 2, so the user decides. On "no", stop; the findings stay in the chat.

## Step 5 — Append the Convergence phase (after "yes")

The only write besides the "converged" line. Append to the **end** of `tasks.md`:

1. `## Phase <N>: Convergence (<date>)`, where N is the highest phase number + 1. If an earlier Convergence phase exists, add a new one below it and leave the old one as is.
2. One task per finding, CRITICAL and HIGH first, continuing from the highest task ID:

   ```markdown
   - [ ] T043 [US2] Add the empty state to <exact file path> per US2/AC3 (partial)
   ```

   - Same format as `/speckit-tasks`: the exact file path, and the impact snippet (or `Generated by` line) under every code-touching task.
   - A task a repo skill covers names that skill, as in the Skills & Gates block.
   - Follow the profile's test policy: a gap in tests becomes a test task (or a test-gate task where the profile has one).
   - `unrequested` becomes "Review <what> in <file>: justify it in the spec or remove it", never a silent deletion.
3. Append to the Approval Notes: `<date> — converge: Phase <N> added, <n> tasks at <short sha> (approved in chat)`.

Never rewrite, renumber, reorder or delete existing tasks, and never touch the spec, the plan or the code.

## Step 6 — Next step

- Tasks appended: `/speckit-implement` with the phase as argument, to finish them. Then run this skill again; it should find fewer gaps, or none.
- A finding that needs the spec or plan changed (the code is right and the spec is wrong, or new scope): say so instead of adding a task. Spec → `/speckit-clarify`; plan → `/speckit-plan`; new scope → its own work item.
- Converged: `/speckit-smoke-tests`.

## Rules

- Read-only on the stack repo. Writes only to `tasks.md`: one Approval Notes line per run, and the Convergence phase only after the user says yes.
- Never fabricates a gap or a pass; every finding cites the code.
- One work item, one stack, one repo per run. Never commits or pushes.

## Differences from upstream `/speckit.converge`

| Upstream 1.4.5 | Here | Why |
|---|---|---|
| `check-prerequisites` script, `FEATURE_DIR` | Folder contract | No `.specify/` in the hub |
| Constitution = `.specify/memory/constitution.md` | The profile's quality gates and rule sources + the stack constitution when there is one + hub constitution §4, §7, §9, §10 | Hub rules plus each repo's own rules |
| Appends right after the summary | Asks first, then logs the change in Approval Notes | `tasks.md` has passed gate 2; decisions live in artifacts (constitution §6) |
| One-line tasks | `/speckit-tasks` format: file path, impact snippet, repo skill, test policy | One task format in the hub |
| Runs any time after implement | Refuses when nothing is implemented; device-only behavior is left to smoke tests | No device here; avoids a "missing everything" report |
| Extension hooks | Removed | No extension system in the hub |
