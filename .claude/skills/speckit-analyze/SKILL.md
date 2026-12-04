---
name: speckit-analyze
description: Read-only consistency check across one work item's spec.md, plan.md and tasks.md before implementation — duplication, ambiguity, underspecification, rule violations, coverage gaps, inconsistencies and Evidence Matrix coverage, with severities. Writes no file. User-invoked; run on the work item's branch after /speckit-tasks.
argument-hint: "[optional focus]"
disable-model-invocation: true
---

# speckit-analyze

Ported from the `speckit-analyze` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). Differences are listed at the end.

**Strictly read-only:** it writes no file. It may offer remediation edits, but applies none without the user's explicit approval. Changing a rule is never done here: use `/speckit-constitution` (hub rules and profiles) or the repo's own process.

## Step 1 — Locate and load

1. Locate the work item, stack and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. **Abort** if `spec.md`, `plan.md` or `tasks.md` is missing, naming the skill that creates it.
3. Load only what you need:
   - **spec:** user stories, FR/SC, edge cases, Clarifications, Open Questions.
   - **plan:** Technical Context, Rules Check, Implementation Sequence, contract changes, Cross-Stack Dependencies, Risks.
   - **tasks:** IDs, phases, `[P]`, file paths, the Skills & Gates block.
   - **quickstart.md:** its Evidence Matrix, when present.
   - **data-model.md:** entities and constrained fields, when present.
   - **profile:** `## Quality gates`, `## Repo skills`, `## Test policy`.
   - **stack constitution**, when there is one ([contract](../speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills)): principles and Hard Constraints.
   - **hub rules:** constitution §4, §7, §9, §10.

## Step 2 — Build internal models

1. **Requirements inventory**, keyed by FR/SC. Include only SCs that need buildable work, not post-launch KPIs.
2. **Story inventory.**
3. **Task → requirement map**, by explicit reference or by keyword.
4. **Rule set:** the profile's quality gates, the stack constitution's principles and Hard Constraints, and the hub rules above.

## Step 3 — Detection passes (at most 50 findings; summarize the overflow)

| Pass | Looks for |
|---|---|
| A. Duplication | Near-duplicate requirements or tasks |
| B. Ambiguity | Vague adjectives without a measure (fast, robust, intuitive), leftover placeholders (TODO, ???, `<…>`) |
| C. Underspecification | Requirements without a measurable outcome, stories without acceptance scenarios, tasks naming files or components the plan never mentions |
| D. Rule alignment | Plan or tasks that break a profile quality gate or a hub rule; a task that hand-writes something a repo skill covers; a test policy not applied |
| E. Coverage gaps | Requirements with no task, tasks with no requirement, buildable SCs not reflected in tasks |
| F. Inconsistency | Terminology drift, entities in the plan but not the spec, ordering contradictions (e.g. a UI task before the endpoint it needs), a contract change with no Mockoon dependency listed |
| G. Evidence coverage | High-risk acceptance scenarios with no Evidence Matrix row, automated rows with no validation task, manual rows not left for smoke tests |
| H. Field constraints | Only when `data-model.md` exists. Constrained fields (length, required, allowed values, validation, type-carried) with no task citing `data-model.md` `Entity.field`; citations to a field that doesn't exist; task text that contradicts the field's definition |

## Step 4 — Severity

| Severity | When |
|---|---|
| **CRITICAL** | Breaks a profile quality gate, a stack-constitution Hard Constraint or NON-NEGOTIABLE principle, or a hub constitution rule; a core artifact is missing; a requirement with zero coverage blocks baseline functionality |
| **HIGH** | Duplicate or conflicting requirement; ambiguous security or performance attribute; untestable acceptance criterion; high-risk scenario with no evidence; a constrained field with no citation, an unresolved citation, or task text that contradicts `data-model.md` |
| **MEDIUM** | Terminology drift; missing non-functional task coverage; underspecified edge case |
| **LOW** | Wording or style; minor redundancy |

## Step 5 — Report (chat only)

```markdown
## Specification Analysis Report — ADO-<id>

| ID | Category | Severity | Location(s) | Summary | Recommendation |
|---|---|---|---|---|---|

**Coverage**: | Requirement | Has task? | Task IDs | Notes |
**Rule alignment issues**: …
**Unmapped tasks**: …
**Field coverage** (only with `data-model.md`): | Entity.field | Constraint | Citing tasks |
**Metrics**: requirements, tasks, coverage %, ambiguities, duplications, critical issues
```

- Finding IDs are stable and start with the category letter (`A1`, `D3`…).
- A clean run still reports the coverage numbers.

## Step 6 — Next actions

- **CRITICAL findings:** resolve them before `/speckit-implement`.
  - The spec → `/speckit-clarify` or a direct edit.
  - The plan → `/speckit-plan`, which updates it in place.
  - The tasks → `/speckit-tasks` (update in place) or a direct edit.
  - An approved artifact that changes materially goes back to `Pending`.
- **Lower severities only:** the user may proceed. Suggest the improvements.
- **Last:** ask "Suggest concrete remediation edits for the top N issues?" Never apply them automatically.

## Rules

- Never fabricates a finding; every finding cites the exact location. Deterministic: rerunning on the same files gives the same IDs and counts.

## Differences from the iOS skill

| iOS `speckit-analyze` | Here | Why |
|---|---|---|
| `check-prerequisites.sh` | Folder contract | No `.specify/` in the hub |
| Constitution alignment against the iOS constitution | Rule alignment against the profile's quality gates + the stack constitution when there is one + hub rules, including repo-skill use and test policy | Works for every stack |
| Six passes | Plus G. Evidence coverage (Evidence Matrix ↔ tasks) | Absorbs the hub's validation planning |
| — | Plus H. Field constraints (`data-model.md` ↔ task citations) | Adopted from upstream Spec Kit 1.4.5 |
| Generic inconsistency examples | Also contract changes without a Mockoon dependency | Constitution §9 |
