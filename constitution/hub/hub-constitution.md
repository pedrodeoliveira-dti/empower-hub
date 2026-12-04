<!--
  SYNC IMPACT REPORT
  ==================
  Version: 1.1.0 → 1.1.1 (PATCH — paths only)
  Approved by: Wagner Duarte, in chat, 2026-12-03
  Modified: §3 work item folders moved from docs/pbis|bugs/ to
    specs/pbis|bugs/; §4 hub boundary also names specs/
  Dependent files:
    ✅ constitution/hub/hub-engineering-principles.md — 1.1.1
    ✅ constitution/hub/hub-current-decisions.md, adr/hub-adr-template.md
    ✅ workspace.config.json (artifacts.pbiRoot / bugRoot), skills, agents,
       CLAUDE.md, README.md, .ai/symbols.yaml
-->
<!--
  SYNC IMPACT REPORT (1.1.0)
  ==================
  Version: 1.0.2 → 1.1.0 (MINOR — rules added; none removed)
  Approved by: Wagner Duarte, in chat, 2026-11-30
  Modified:
    - §4: + /quick-fix and add-cross-platform-feature-flag as the only
      two exceptions that write product code outside the Spec Kit flow
      (one repo per run, change approved by the user, no gate
      satisfied); + a stack constitution wins over the repository's
      other documentation for code in that stack, except a known
      exception its profile lists (iOS: SSL pinning, principle VIII)
    - §3: + docs/po/ (PO drafts before a work item exists)
    - §7: third-party SDKs are documented in api-contracts.md and the
      docs/engineering/<stack>-current-state.md baselines
    - §11: the two exceptions are one repo per run / one app per session
    - §12: precedence names the stack constitution
    - Title typo; §1 "sibling" → child repositories under repos/
  Bump rationale: stack-constitution precedence was never stated in this
    document (only in the ledger and speckit-specify), so it is an added
    rule here, not a redefinition.
  Dependent files:
    ✅ constitution/hub/hub-engineering-principles.md — 1.1.0
    ✅ constitution/hub/hub-current-decisions.md — repo scope, stack profiles
    ✅ constitution/ios/ios-speckit-profile.md, ios-expert, speckit-specify
    ✅ .claude/skills/quick-fix, add-cross-platform-feature-flag
  Deferred TODOs: RATIFICATION_DATE
-->
<!--
  SYNC IMPACT REPORT (1.0.2)
  ==================
  Version: 1.0.1 → 1.0.2 (PATCH — paths only, no rule change)
  Approved by: Wagner Duarte, in chat, 2026-11-30
  Modified: §3 and §4 name docs/product/ and docs/engineering/ (misc/ is
    gone); §7 points to docs/engineering/api-contracts.md and the parity
    table in docs/product/README.md (cross-platform-flows.md was merged
    into it); §7 observability link follows the move.
-->
<!--
  SYNC IMPACT REPORT (1.0.1)
  ==================
  Version: 1.0.0 → 1.0.1 (PATCH — paths only, no rule change)
  Approved by: Wagner Duarte, in chat, 2026-11-30
  Modified: §3 lists the lean artifact policy and ADRs under
    constitution/hub/; §5 and §12 links follow them there
    (hub-lean-artifact-policy.md, adr/hub-adr-process.md).
-->
<!--
  SYNC IMPACT REPORT (1.0.0)
  ==================
  Version: unversioned → 1.0.0 (first version line; aligns the text with
    the speckit-* skills, the constitution/ layout and the misc/ paths)
  Approved by: Wagner Duarte, in chat, 2026-11-30
  Modified sections:
    - §1, §3: speckit.* commands and specs/ paths → speckit-* skills,
      docs/pbis|bugs/, misc/, constitution/hub/ and constitution/<stack>/
    - §4: + /speckit-addition may edit the stack repo against an approved
      tasks.md; + /speckit-smoke-tests may make temporary edits that are
      approved per batch, marked, reverted and never committed
    - §5, §6: new skill names; gate 3 = Ready for PR in finish.md; risk
      acceptances in finish.md; PRs via gh (GitHub) or az (Mockoon)
    - §7, §12: links to misc/, the ledger and misc/adr/
    - §8: the hub's azure-devops MCP server; /speckit-specify requires it;
      other Azure DevOps skills use it only when invoked; never silently
    - §11: repo-scoped skills renamed; consistency checked by /speckit-finish
  Added: version line · Removed: none
  Dependent files:
    ✅ constitution/hub/hub-engineering-principles.md — 1.0.0, same renames
    ✅ constitution/hub/hub-current-decisions.md — gates, MCP, repo scope, links
    ✅ .claude/skills/speckit-smoke-tests/SKILL.md — exception no longer pending
  Deferred TODOs: RATIFICATION_DATE
-->

# Empower Hub Constitution

## 1. Purpose

**empower-hub** orchestrates AI-assisted engineering work across the
Empower product surface (ISN).
It holds **no product source code**. It turns an Azure DevOps work item
into a spec, a cross-platform plan, tasks, an implementation, a reviewed
result, and a draft PR — coordinating three child repositories (cloned
under `repos/`) rather than replacing any of them.

Nothing here is generic engineering advice — every rule exists to make a
specific `speckit-*` skill, agent, or artifact enforceable, not just
aspirational.

## 2. Repository Scope

| Repository | Platform |
|---|---|
| `MyIsn.Android` | Android |
| `MyIsn.iOS` | iOS |
| `Mockoon` | Mock backend |

Real paths come from `workspace.config.json` — never hardcode a path.
Whether a repo is actually cloned is checked live with `ls <path>`, and
never write speculative analysis about a repo that isn't present.

## 3. What the Hub Owns

- workflow orchestration (`.claude/skills/`, which holds every slash command)
- durable artifacts (`specs/pbis/`, `specs/bugs/`: one folder per work item;
  `docs/po/`: PO drafts before a work item exists)
- product and engineering documentation (`docs/product/`, `docs/engineering/`)
- governance: this constitution, `hub-engineering-principles.md`, the
  decisions ledger, the lean artifact policy and the ADRs (`adr/`) in
  `constitution/hub/`, and each stack's profile and constitution in
  `constitution/<stack>/`

The Hub does **not** own: product source code, deployment, CI/CD, secrets,
infrastructure, release approval, or a repository's own code-review
process — `/speckit-finish` checks an implementation against the spec/plan/
tasks; it does not replace a repository's own review conventions.

## 4. Repository Boundary

- `/speckit-implement` may modify a product repository only when explicitly
  invoked, in exactly one repo (the work item's stack), and only against an
  approved `tasks.md` (see [Section 6](#6-formal-human-gates)).
  `/speckit-addition` may do the same for a small follow-up change, after
  the user approves its `spec.md` and `tasks.md` edits.
- Exactly two skills may write product code outside the Spec Kit flow,
  each in one product repo per run and only after the user approves the
  change: `/quick-fix` (a broken test, build error or narrow bug within
  its eligibility limits — no contract, auth, UI-style, CI or PII-logging
  change) and `add-cross-platform-feature-flag` (delegates to each app's
  own `feature-flag` skill, one app per session). Neither satisfies or
  replaces a formal gate.
- `/speckit-smoke-tests` may make **temporary** edits in the work item's
  stack repo (and Mockoon environment files) to reach a test state: each
  batch approved by the user first, every app-code line marked with the
  stack profile's marker, reverted before the next batch, never committed.
- No skill modifies a product repository on a protected branch. Protected
  branches: `main`, `master`, `develop`, `dev`.
- A repository's own `CLAUDE.md` and documentation **override hub-level
  assumptions** — read it before a repository-specific recommendation or
  change; when the two disagree, follow the repository.
- A **stack constitution** (`constitution/<stack>/<stack>-constitution.md`,
  approved by that stack's tech lead) is the stack team's own rule set,
  not a hub assumption: for code in that stack it wins over the
  repository's other documentation. A known exception is listed in the
  stack's profile (`## Open questions`) and follows the repository until
  the stack constitution is amended.
- The Hub must not copy product source code into hub artifacts beyond a
  short contextual excerpt needed to explain a finding — never whole files.
- **Product code never references the hub.** No comment, string, test name,
  or doc file in `MyIsn.Android`, `MyIsn.iOS`, or `Mockoon` may cite the hub,
  `.claude`, `docs/`, `specs/` or `constitution/` of this hub, or a hub
  plan/spec/task/review artifact. Product code must stand on its own; hub
  artifacts may reference product repositories, never the reverse.
  `/speckit-implement` and `/speckit-finish` check this.

## 5. Operational Invariants

Any command or skill **must refuse to proceed** when:

- a required artifact is missing (e.g. `/speckit-tasks` asked to run
  without `plan.md`)
- a required approval is missing (e.g. `/speckit-implement` asked to run
  while `tasks.md`'s Approval Status is `Pending`) — unless the user gives
  an explicit, in-the-moment override, which gets recorded in the
  artifact's Approval Notes, never silently applied
- it would invent missing architecture, endpoints, copy, or business rules
  — the gap becomes an Open Question instead
- a skill would modify a protected branch
- `/speckit-pull-request` is requested without a `Ready for PR` verdict in
  that work item's `finish.md` (`/speckit-finish`) — the user may still
  choose to proceed, but only after being warned explicitly (see
  [Section 6](#6-formal-human-gates))
- a validation result would be reported as passed without it actually
  having run (or been reported by the user) — a manual step that couldn't
  run is recorded as a manual follow-up, never faked
- product code would be written into the hub
- a command would modify CI/CD, signing, infrastructure, secrets, or
  release configuration
- a command would commit, push, deploy, or create a PR as a side effect of
  the workflow — those stay separate, explicit user actions
  (`/speckit-pull-request` shows the draft and asks before it runs
  `gh pr create` or `az repos pr create`)
- a command would run, invoke, or simulate an automated security scanner —
  security review here is manual, in the spec's considerations and in
  `/speckit-finish`
- content would be generated in a language other than English

When a command refuses, it says so explicitly and names what's missing —
it does not fail silently or produce a degraded artifact instead.

**The Hub must not create excessive artifacts by default.** See
[`constitution/hub/hub-lean-artifact-policy.md`](hub-lean-artifact-policy.md).

## 6. Formal Human Gates

| Gate | Required Before | Artifact | Required Status |
|---|---|---|---|
| Plan approval | `/speckit-tasks` | `plan.md` | `Approval Status: Approved` |
| Tasks approval | `/speckit-implement` | `tasks.md` | `Approval Status: Approved` |
| Review verdict | `/speckit-pull-request` | `finish.md` (`/speckit-finish`) | `Ready for PR` |

**No other formal gates are introduced.** These three apply per repo when
a change spans more than one — approving one repo's gate never approves
another's.

A decision made outside these three gates is still recorded, inline, in
whichever artifact it actually belongs to: a scope or approach decision in
`plan.md`'s Approval Notes, a task-level decision in `tasks.md`'s Approval
Notes, a review finding or risk acceptance in `finish.md`, a spec
ambiguity resolution in the spec's Open Questions.

## 7. Third-Party Contracts, Observability, and Security

Third-party contract shape and cross-platform consistency rules live in
[`docs/engineering/api-contracts.md`](../../docs/engineering/api-contracts.md) and
the parity table in
[`docs/product/README.md`](../../docs/product/README.md#features-and-platform-parity) — not
restated here, and never fabricated here either: the concrete APIs and
providers this product integrates with are whatever
`docs/engineering/api-contracts.md` (routes) and the
`docs/engineering/<stack>-current-state.md` baselines (third-party SDKs)
actually document (see the `/document-projects` skill, which derives them
from the real code and from Mockoon's mocked routes). `/speckit-plan` and
`/speckit-finish` must treat a breaking third-party contract change as
materially different from an additive one, and must flag it explicitly
rather than leaving it implied.

Observability conventions (logging, analytics events, PII masking) live in
[`docs/engineering/observability.md`](../../docs/engineering/observability.md). Never log passwords,
OTP codes, tokens, Authorization headers, payment data, secrets, or
sensitive PII — in product code or in a hub artifact's own examples.

## 8. MCP and External Tooling Boundaries

`MyIsn.Android` and `MyIsn.iOS` each register their own Azure DevOps MCP
server in their own `.mcp.json` (org `isnsoftware`), and the hub registers
its own `azure-devops` server in its `.mcp.json`, pinned to a package
version. It is **opt-in tooling**: every use starts from a skill the user
invoked, and nothing calls it silently.

- `/speckit-specify` (and `/orchestrate-pbi`, which runs it) requires it to
  fetch the work item, read-only.
- `technical-refinement` and the `po-*` skills use it only when the user
  invokes them, and write to Azure DevOps only after explicit confirmation.
- `pull-sprint-pbis` queries Azure DevOps with the `az boards` CLI.
- `/speckit-pull-request` creates PRs with `gh pr create` (GitHub repos) or
  `az repos pr create` (Mockoon), after explicit confirmation — never
  through an MCP server.

Beyond these, an Azure DevOps MCP server may be used for ad hoc, manual
chat queries.

## 9. API Compatibility and Client Impact

A change to a third-party contract, a Mockoon route, or any behavior a
mobile client depends on must name the consumers it affects: `MyIsn.Android`,
`MyIsn.iOS`, `Mockoon`, and any other consumer.

Do not assume clients can tolerate a changed response shape, status code,
error message, header, or timing. An additive change (a new optional field)
carries materially different risk from a breaking one (a removed field, a
changed status code) — `plan.md` states which it is, per
[Section 7](#7-third-party-contracts-observability-and-security).

Mobile apps have install bases on older versions that cannot be updated
instantly. A contract change must keep working for an app version that has
not updated yet, or `plan.md` must state the versioning, feature-flag, or
rollout strategy that covers it. `Mockoon` must mirror the contract the apps
will actually receive — a mock that drifts from the real contract is a
defect in the hub's own validation story.

## 10. Security and Privacy Rules

Security and privacy are considered for every change, with extra care for
authentication and session handling, tokens, identity verification and
biometrics, the ISN ID wallet, geolocation, documents and certificates,
worker forms, analytics, and any third-party integration.

The never-log list lives in [Section 7](#7-third-party-contracts-observability-and-security)
and applies identically to what a hub command writes into an artifact and to
what product code logs at runtime. Security review is manual and spec-driven
(Section 5): record verified / not verified / unable to verify, never a
guess.

## 11. Platform Autonomy

Every implementation belongs to a repo: `MyIsn.Android`, `MyIsn.iOS`, or
`Mockoon`. A change that touches more than one is planned once in the hub
(`/orchestrate-feature`) and then executed per repo.

- **Plans and specs are shared; execution is per repo.** Each repo gets its
  own tasks, implementation, review, and PR, on its own branch and schedule.
- **No fourth formal human gate.** The three gates in
  [Section 6](#6-formal-human-gates) apply per repo; approving one repo's
  gate never approves another's.
- **One session, one app repo.** A session never edits both
  `MyIsn.Android` and `MyIsn.iOS`; parallel work uses parallel sessions
  (enforced by `.claude/hooks/enforce-one-repo-per-session.sh`).
- **Repo-scoped skills take exactly one stack repo per run.**
  `/speckit-implement`, `/speckit-converge`, `/speckit-smoke-tests`,
  `/speckit-addition`, `/speckit-finish` and `/speckit-pull-request` work on
  the work item's stack repo only (smoke tests may also make temporary
  Mockoon environment edits, per [Section 4](#4-repository-boundary)); a
  multi-repo change runs them once per repo, one work item per stack.
  `/quick-fix` is one repo per run; `add-cross-platform-feature-flag` does
  one app per session and hands the other app to a second session.
- **Cross-platform consistency is checked, not assumed** — by
  `/speckit-finish` with the `cross-platform-reviewer` agent.
- **A repo ships ahead of another only when compatibility is addressed**,
  per [Section 9](#9-api-compatibility-and-client-impact).

## 12. Amendment and Precedence

This constitution and
[`hub-engineering-principles.md`](hub-engineering-principles.md) govern how work is
done in this hub. Changes to either should be deliberate and visible, not
silent edits made in passing during unrelated work.

- **Constitution wins over engineering principles.** If the two disagree,
  this document is authoritative.
- **Product repository documentation wins for implementation details
  inside that repository.** This constitution governs the hub's process;
  it does not override a product repository's own engineering standards or
  review requirements. Where a stack has a constitution, it wins over that
  repository's other documentation ([Section 4](#4-repository-boundary)).
- **Hard rules are not waivable by convenience.** A command does not bypass
  a refusal condition in [Section 5](#5-operational-invariants) because
  the user is in a hurry. An explicit override of a human gate
  ([Section 6](#6-formal-human-gates)) is the one exception already built
  into the workflow, and even that gets recorded, never silently applied.

[`constitution/hub/hub-current-decisions.md`](hub-current-decisions.md)
is the day-to-day ledger this constitution is checked against by
`/sync-context`; a change here keeps the ledger consistent in the same pass.
Cross-repo architectural decisions that outlive one PBI are recorded as ADRs
in [`constitution/hub/adr/`](adr/hub-adr-process.md) — never edited after the
fact, only superseded.

> **Open Question:** No owner or approval authority is defined yet for
> amending this constitution or accepting ADRs. Until it is, treat any
> change to governing documents as requiring explicit sign-off from whoever
> owns the Empower hub initiative.

**Version**: 1.1.1 | **Ratified**: TODO(RATIFICATION_DATE) | **Last amended**: 2026-12-03
