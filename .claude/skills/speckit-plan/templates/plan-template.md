# Plan: ADO-[ID] [TITLE]

**Approval Status**: Pending
**Approved By**: N/A
**Approved At**: N/A
**Approval Notes**:

**Work Item**: [ADO-[ID]](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/[ID]) · **Stack**: [ios | android | mockoon] · **Branch**: `[feature|bugfix|spike]/ADO-[ID]-[slug]`
**Spec**: [../description/spec.md](../description/spec.md) · **Profile**: [`constitution/[stack]/[stack]-speckit-profile.md`] · **Date**: [DATE]

## Summary

[Primary requirement from the spec + the technical approach chosen in research.md, in a few sentences. Bug: the verified root cause (research.md) and the fix.]

## Technical Context

<!-- Every value comes from the stack profile or the repo's rule sources. Unknowns are marked
     NEEDS CLARIFICATION and resolved in research.md, or carried to Risks. -->

**Platform / minimum version**: [e.g. iOS 17 / Android minSdk … / Mockoon CLI]
**Languages and frameworks**: [from the profile]
**Modules / areas touched**: [real paths]
**Dependencies touched**: [libraries, services, SDKs — or none]
**Testing**: [framework, test gate, who runs tests — from the profile]
**Constraints**: [offline, performance, accessibility, localization, older app versions in the field]

## Rules Check

*Before design, and again after the Phase 1 design.*

| Rule | Source | Status | How this plan complies |
|---|---|---|---|
| [Profile quality gate N] | [profile / repo file] | ✅ / ⚠️ justified / ❌ | [...] |
| [Stack constitution principle touched / Hard Constraints — only when the stack has one] | `constitution/[stack]/[stack]-constitution.md` | | |
| Observability and never-log list | constitution §7, `docs/engineering/observability.md` | | |
| Contract compatibility and older app versions | constitution §9 | | |
| Security and privacy | constitution §10 | | |
| Style guide (UI work only) | `docs/engineering/style-guide.md` | | |
| Product code never references the hub | constitution §4 | | |

**Post-design re-check**: [✅ still passes / what changed]

## Project Structure

### Work item artifacts

```text
[root]/[stack]/ADO-[ID]-[slug]/refinement/
├── plan.md           # this file
├── research.md       # Phase 0
├── data-model.md     # Phase 1 (only when there are entities or states)
├── contracts/        # Phase 1 (only when an interface changes)
└── quickstart.md     # Phase 1 (verification; Evidence Matrix for high-risk flows)
```

### Source files (stack repo)

<!-- Real paths only, grouped by module/area, each marked new or modified. -->

```text
[path/to/file]   # new | modified — why
```

## Implementation Sequence

<!-- Phases in the profile's layer order, each mapped to the requirements it delivers. -->

| Phase | What | Requirements |
|---|---|---|
| 1 | [...] | FR-001, SC-001 |

## Third-Party Contract Changes

[Before → after for every API, payload or Mockoon route touched; additive or breaking; consumers; behavior for app versions that won't update (constitution §9). "None" if nothing changes.]

## Cross-Stack Dependencies

<!-- Work this change needs in another repo. Never planned here: each one needs its own work item. -->

| Repo | What it needs | Why | Work item |
|---|---|---|---|
| [Mockoon / other app] | [...] | [...] | [ADO-… or "to create"; run `/speckit-specify #<id>` on it] |

## Observability Plan

[New logs and analytics events, parity with the other platform's events, PII that needs masking. "None" if nothing changes.]

## Risks

<!-- Include every Open Question still in the spec. -->

| Risk / open question | Impact | Mitigation or owner |
|---|---|---|

## Complexity Tracking

> Fill ONLY when the Rules Check has a justified deviation.

| Deviation | Why needed | Simpler alternative rejected because |
|---|---|---|
