# Tasks: ADO-[ID] [TITLE]

**Approval Status**: Pending
**Approved By**: N/A
**Approved At**: N/A
**Approval Notes**:

**Plan**: [plan.md](plan.md) (Approved [DATE]) · **Stack**: [stack] · **Repo**: [repo path] · **Branch**: `[feature|bugfix|spike]/ADO-[ID]-[slug]`

## Skills & Gates

<!-- Generated from the profile's "Repo skills", "Test policy" and "Build, lint and test".
     Omit skills this work item doesn't use. -->

| Repo skill | Use for | Tasks |
|---|---|---|
| `[skill]` | [task type] | T0xx, T0yy |

- **Test policy**: [the profile's test gate, e.g. "ask before generating ViewModel tests" / "tests after the code via add-tests"]
- **Builds and tests are run by**: [agent | user] — [the profile's commands]

## Format

`- [ ] T### [P?] [US#?] Description with the exact file path`

- `[P]`: can run in parallel (different files, no dependency on an open task).
- `[US#]`: user story from the spec; Setup, Foundational and Polish tasks have none.
- Code-touching tasks are followed by a short impact snippet (before → after, real current code).

## Phase 1: Setup

- [ ] T001 [...]

## Phase 2: Foundational (blocks every story)

- [ ] T00x [...]

**Checkpoint**: foundation ready; stories can start.

## Phase 3: User Story 1 — [Title] (P1) 🎯 MVP

**Goal**: [...] · **Independent test**: [...]

- [ ] T0xx [US1] [...]

<!-- Then the test tasks, as the profile's test policy says (a gate task first when it requires one). -->

**Checkpoint**: User Story 1 works and is testable on its own.

## Phase N: Polish & validation

- [ ] T0xx Lint on changed files — [profile command]
- [ ] T0xx Unit tests — [profile command] ([agent runs | user runs and reports])
- [ ] T0xx Evidence Matrix rows from quickstart.md that are automated [...]

## Hub updates

- [ ] T0xx [HUB] Update `misc/api-contracts.md` / `misc/cross-platform-flows.md` (only if the plan changes a contract or flow they document)

## Dependencies & execution order

- [Phase and story dependencies; within a story, the profile's layer order]

## Parallel opportunities

- [...]

## Implementation strategy

- **MVP**: [usually User Story 1]
- **Incremental**: [...]
