<!--
  SYNC IMPACT REPORT
  ==================
  Version: 1.1.1 → 1.1.2 (PATCH — paths only)
  Requested by: Pedro de Oliveira, in chat, 2026-12-10 — hub owner sign-off
    pending (hub constitution §12)
  Modified: work item folders grouped by sprint:
    specs/pbis/<stack>/ → specs/pbis/<sprint>/<stack>/
-->
<!--
  SYNC IMPACT REPORT (1.1.1)
  ==================
  Version: 1.1.0 → 1.1.1 (PATCH — paths only)
  Approved by: Wagner Duarte, in chat, 2026-12-03
  Modified: work item folders moved from docs/pbis/ to specs/pbis/
-->
<!--
  SYNC IMPACT REPORT (1.1.0)
  ==================
  Version: 1.0.1 → 1.1.0 (MINOR — guidance expanded; no principle added,
    removed or redefined)
  Approved by: Wagner Duarte, in chat, 2026-11-30
  Modified: Principle 2 names the two narrow exceptions that write product
    code without a spec (/quick-fix, add-cross-platform-feature-flag),
    matching constitution 1.1.0 §4. Principle 6 says a stack constitution
    is the stack team's own rules, not a hub snapshot, so it wins over the
    repository's other docs (constitution §4); the principle itself
    (repository conventions over hub assumptions) is unchanged.
  Deferred TODOs: RATIFICATION_DATE
-->
<!--
  SYNC IMPACT REPORT (1.0.1)
  ==================
  Version: 1.0.0 → 1.0.1 (PATCH — paths only)
  Approved by: Wagner Duarte, in chat, 2026-11-30
  Modified: Principles 1 and 6 name docs/product/ and docs/engineering/
    instead of misc/.
-->
<!--
  SYNC IMPACT REPORT (1.0.0)
  ==================
  Version: unversioned → 1.0.0 (first version line)
  Approved by: Wagner Duarte, in chat, 2026-11-30
  Modified: skill names (speckit.* commands → speckit-* skills,
    /speckit.review → /speckit-finish), pr-evidence.md → finish.md, work
    item and misc/ paths; Principle 2 names /speckit-addition beside
    /speckit-implement, matching the constitution's §4. No principle added,
    removed or redefined.
  Deferred TODOs: RATIFICATION_DATE
-->

# Engineering Principles

## Purpose

These principles translate
[`hub-constitution.md`](hub-constitution.md) into what a
`speckit-*` skill actually does at each stage — not general engineering
advice. Each principle names the commands that enforce it and the
artifacts it produces or checks. Repository-specific engineering
conventions (naming, architecture, testing patterns) are **not** repeated
here — each repo's own `CLAUDE.md` owns that content; this file only
covers hub-level workflow behavior.

## Principle 1: Unknowns are recorded, not guessed

A gap in what's known is not the AI's problem to solve by inference. Every
artifact this hub produces has an Open Questions section (or, for a bug,
an equivalent note) specifically so the gap stays visible instead of being
silently papered over.

**Command application:** every `speckit-*` skill.

**Artifact application:** `spec.md`'s Open Questions, `plan.md`'s Risks.

**How to apply:** when a command needs a fact it cannot confirm from the
user, the target repo's own docs, or `docs/product/` and `docs/engineering/` in this hub, it records
that gap rather than inventing a plausible-sounding default.

## Principle 2: Specification before implementation

No implementation work starts in a product repository until `spec.md`
exists with acceptance criteria and explicit non-goals.

**Command application:** `/speckit-specify` (produces the spec);
`/speckit-implement` and `/speckit-addition` (the only skills that write
product code; `/speckit-smoke-tests` edits are temporary and reverted).

**Artifact application:** `spec.md`, `plan.md`, `tasks.md`.

**How to apply:** `/speckit-implement` requires `tasks.md` to exist with
`Approval Status: Approved` (Principle 4), which requires `plan.md`
`Approved` (Principle 3), which requires `spec.md` to exist. There is no
path from an idea to product code that skips `spec.md`, except the two
narrow exceptions in [constitution §4](hub-constitution.md#4-repository-boundary):
`/quick-fix` (a fix small enough to need no acceptance criteria, refused
otherwise) and `add-cross-platform-feature-flag` (a flag wired by each
app's own skill). Both need the user's approval of the change, and
neither satisfies a gate.

## Principle 3: Plans must be approved before tasks

A plan is a proposal until a human confirms it — `/speckit-tasks` turns it
directly into a checklist `/speckit-implement` will execute against a real
repository.

**Command application:** `/speckit-plan` (writes `plan.md` as `Approval
Status: Pending`); `/speckit-tasks` (checks the gate).

**Artifact application:** `plan.md`.

**How to apply:** `/speckit-plan` always writes `Approval Status: Pending`
on first creation, never `Approved`. `/speckit-tasks` reads that field
first; if still `Pending`, it stops and asks the user to approve `plan.md`,
or records an explicit override in `tasks.md`'s Approval Notes. A material
change to an already-approved `plan.md` resets its status back to
`Pending`.

## Principle 4: Tasks must be approved before implementation

The same reasoning one stage later: `tasks.md` is what `/speckit-implement`
actually executes, one checkbox at a time, inside a real repository.

**Command application:** `/speckit-tasks` (writes `tasks.md` as `Approval
Status: Pending`); `/speckit-implement` (checks the gate).

**Artifact application:** `tasks.md`.

**How to apply:** `/speckit-implement` reads `Approval Status` for the
named repo's task section before touching anything; if `Pending`, it stops
and asks for approval or a recorded override. Approving `plan.md` does not
implicitly approve `tasks.md` — they're independent gates.

## Principle 5: Review is against artifacts, not preference

`/speckit-finish` checks an implementation against the spec, plan, and
tasks it was supposed to satisfy — not against a reviewer's (or the AI's)
personal preference for how the problem could have been solved.

**Command application:** `/speckit-finish`.

**Artifact application:** `spec.md`, `plan.md`, `tasks.md`,
`finish.md`.

**How to apply:** every acceptance criterion in `spec.md` traces to
evidence in `finish.md`; every task in `tasks.md` is marked done; any
🔴 Must Fix finding blocks the `Ready for PR` verdict (Gate 3) — see
[`hub-constitution.md` Section 6](hub-constitution.md#6-formal-human-gates).

## Principle 6: Repository conventions override hub assumptions

Anything this hub says about a repository (its `CLAUDE.md`, `docs/engineering/`,
the stack profiles in `constitution/<stack>/`, `.claude/agents/product-orchestrator.agent.md`) is a snapshot — useful as a
starting point, dangerous as a substitute for reading the real thing.
A stack constitution (`constitution/<stack>/<stack>-constitution.md`) is
different: it is the stack team's own rule set, approved by its tech lead,
kept in the hub. For code in that stack it wins over the repository's other
docs, except a known exception its profile lists
([constitution §4](hub-constitution.md#4-repository-boundary)).

**Command application:** `/speckit-plan`, `/speckit-tasks`,
`/speckit-implement`, `/speckit-finish`, `/orchestrate-feature`,
`/orchestrate-pbi`.

**How to apply:** before a repository-specific recommendation or code
change, read that repository's own `CLAUDE.md` this session — don't rely
on what a hub doc said about it last time. When the two disagree, the
repository's own documentation wins — or the stack constitution, where the
stack has one.

## Principle 7: Decisions and context must be persisted

A decision that only exists in a chat transcript is a decision that will
be lost.

**Command application:** every `speckit-*` skill; `/orchestrate-feature`;
`/orchestrate-pbi`.

**Artifact application:** `spec.md`, `plan.md`'s Approval Notes,
`finish.md`, `specs/pbis/<sprint>/<stack>/ADO-<id>-<slug>/description/pbi.md` archives.

**How to apply:** a scope cut or ambiguity resolution goes in `spec.md`'s
Open Questions or the spec itself; a plan- or task-level decision goes in
that artifact's Approval Notes; a review finding or risk acceptance goes in
`finish.md`. Chat-only decisions don't count as far as the next stage
is concerned.

## Principle 8: Prefer reviewable artifacts over exhaustive artifacts

A smaller, accurate document is better than a large, duplicated one. This
hub is lean by default.

**Command application:** every `speckit-*` skill.

**Artifact application:** every hub artifact; see
[`constitution/hub/hub-lean-artifact-policy.md`](hub-lean-artifact-policy.md) for
file-count limits and duplication rules.

**How to apply:** one primary artifact per workflow step by default; ask
before creating or updating more than 2 files; stop and propose phases
before touching more than 5.

## Command Enforcement References

| Principle | Enforced By | Main Artifacts |
|---|---|---|
| 1. Unknowns are recorded, not guessed | every `speckit-*` skill | Open Questions / Risks sections |
| 2. Specification before implementation | `/speckit-specify`, `/speckit-implement` (exceptions: `/quick-fix`, `add-cross-platform-feature-flag`) | `spec.md`, `tasks.md` |
| 3. Plans must be approved before tasks | `/speckit-plan`, `/speckit-tasks` | `plan.md` |
| 4. Tasks must be approved before implementation | `/speckit-tasks`, `/speckit-implement` | `tasks.md` |
| 5. Review is against artifacts, not preference | `/speckit-finish` | `finish.md` |
| 6. Repository conventions override hub assumptions | `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, `/speckit-finish` | repo `CLAUDE.md` |
| 7. Decisions and context must be persisted | every `speckit-*` skill | `spec.md`, `plan.md`, `finish.md` |
| 8. Prefer reviewable artifacts over exhaustive artifacts | every `speckit-*` skill | `constitution/hub/hub-lean-artifact-policy.md` |

**Version**: 1.1.2 | **Ratified**: TODO(RATIFICATION_DATE) | **Last amended**: 2026-12-10
