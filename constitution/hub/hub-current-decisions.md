# Current Hub Decisions

At-a-glance ledger of the Empower hub's current governance decisions. It is
an index, not a second narrative: for the *why*, follow each link to the
owning file. Other docs link here instead of restating a rule. Keep it
concise.

## Operating Model

- The hub holds no product source code; code changes happen only in the
  child repos (`MyIsn.Android`, `MyIsn.iOS`, `Mockoon`).
- Repo paths come from `workspace.config.json`; presence is checked live
  with `ls`, never assumed.
- Hub artifacts are written in English.
- Specs, plans, tasks, and PR evidence live once, in this hub
  (`specs/pbis/<sprint>/<stack>/ADO-<id>-<slug>/`; bugs under
  `specs/bugs/<sprint>/<stack>/`), grouped by Azure DevOps sprint (e.g.
  `pi16-s5`, or `_backlog` without one).
  PO drafts made before a work item exists live in `docs/po/<feature-slug>/`.
- Governance lives in `constitution/`: hub-wide in `constitution/hub/`,
  per stack in `constitution/<stack>/`, files named `<scope>-<name>.md`.

See [`constitution/hub/hub-constitution.md`](../../constitution/hub/hub-constitution.md).

## Lean Artifacts

- One primary artifact per workflow step; ask before creating or updating
  more than 2 files; stop and ask above 5.
- Spec Kit exception: under a work item's `refinement/`, `plan.md` may come
  with `research.md`, `data-model.md`, `quickstart.md` and `contracts/`, and
  smoke tests keep `smoke-tests.md` plus a screenshots folder. Each is written
  only when it has content; they meet the policy's "too large" and "reused
  independently" criteria (later skills read them).

See [`constitution/hub/hub-lean-artifact-policy.md`](hub-lean-artifact-policy.md).

## Stack Profiles

- Everything stack-specific in the `speckit-*` skills (rule sources, quality
  gates, commands, repo skills, conventions, smoke-test recipes) comes from
  `constitution/<stack>/<stack>-speckit-profile.md`, registered in
  `workspace.config.json`. The repo's own docs win on conflict (constitution §4).
- Who runs builds and tests follows each repo: the user on iOS, the agent on
  Android and Mockoon. Results are recorded only when they actually ran or the
  user reported them (constitution §5).
- A stack may have a versioned constitution next to its profile
  (`constitution/<stack>/<stack>-constitution.md`: iOS today, Android planned). The
  `speckit-*` skills check its principles and Hard Constraints with the
  profile's quality gates. When building that stack's code, the stack
  constitution has the higher priority: on conflict with the repo's own docs it
  wins, except a known exception the profile lists (iOS: SSL pinning follows
  `AGENTS.md` until the iOS tech lead amends principle VIII) (constitution §4).

See [`.claude/skills/speckit-specify/SKILL.md`](../../.claude/skills/speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills).

## Gates

- Three formal human gates only: `plan.md` approved before
  `/speckit-tasks`, `tasks.md` approved before `/speckit-implement`,
  a `Ready for PR` verdict in `finish.md` before `/speckit-pull-request`.
- Gates apply per repo when a change spans more than one.

See [`constitution/hub/hub-constitution.md#6-formal-human-gates`](../../constitution/hub/hub-constitution.md#6-formal-human-gates).

## Cross-Repo Work

- No multi-repo edits without a plan (`/orchestrate-feature`).
- One session edits only one of `MyIsn.Android` / `MyIsn.iOS`
  (enforced by a `PreToolUse` hook); parallel platforms use parallel
  sessions.
- Branches: `feature/ADO-<task-id>-<slug>`, `bugfix/ADO-<task-id>-<slug>` (Android's convention, accepted by every repo), plus `spike/ADO-<task-id>-<slug>` for a Spike on a stack whose profile allows it (iOS), created with the same name in the hub and the stack repo by `/speckit-specify` (never pushed).

See [`.claude/hooks/enforce-one-repo-per-session.sh`](../../.claude/hooks/enforce-one-repo-per-session.sh)
and [`README.md`](../../README.md#implementing-android-and-ios-in-parallel).

## Compatibility, Security, and Decisions

- A contract or mock change names affected consumers and states additive vs. breaking; it must keep working for older installed app versions.
- Security review is manual; the never-log list applies to hub artifacts too.
- Cross-repo decisions that outlive one PBI are ADRs; ADRs are superseded, never edited.

See [`constitution/hub/hub-constitution.md`](../../constitution/hub/hub-constitution.md) §9–§11 and [`constitution/hub/adr/hub-adr-process.md`](adr/hub-adr-process.md).

## MCP and Tooling

- MCP is opt-in tooling: every use starts from a skill the user invoked; nothing calls it silently.
- `/speckit-specify` (and `/orchestrate-pbi`) fetches the work item through the hub's `azure-devops` MCP server (`.mcp.json`, pinned), read-only.
- `technical-refinement` and `po-*` use it only when invoked, and write to Azure DevOps only after explicit confirmation; `pull-sprint-pbis` uses the `az boards` CLI.
- PRs are created with `gh pr create` (iOS, Android) or `az repos pr create` (Mockoon), after explicit confirmation, never through an MCP server. Otherwise MCP is for ad hoc manual queries.

See [`constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries`](../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries).

## Repo Scope of Skills

- `/speckit-implement`, `/speckit-converge`, `/speckit-smoke-tests`, `/speckit-addition`, `/speckit-finish` and `/speckit-pull-request` work on one stack repo per run (smoke tests may also make temporary Mockoon edits); multi-repo changes run once per repo.
- Inside the Spec Kit flow only `/speckit-implement` and `/speckit-addition` write product code; `/speckit-smoke-tests` edits are temporary, approved per batch, reverted and never committed.
- Outside it, exactly two narrow exceptions write product code, one repo per run, after the user approves the change: `/quick-fix` and `add-cross-platform-feature-flag` (one app per session; the other app goes to a second session). Neither satisfies a gate.

See [`constitution/hub/hub-constitution.md`](../../constitution/hub/hub-constitution.md) §4 and §11.

## Code Exploration

- Check `<repo>/graphify-out/graph.json` and use `graphify query` before
  grepping a product repo.

See [`CLAUDE.md`](../../CLAUDE.md#code-exploration-in-product-repos).

## Release Notes

- New command, agent, skill, workflow, or major capability →
  entry in `CHANGELOG.md` in the same change.

See [`CHANGELOG.md`](../../CHANGELOG.md).

## Deferred Decisions

- None currently.
