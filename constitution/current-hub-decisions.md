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
  (`specs/<type>/<task-id>-<slug>/`).

See [`constitution/EMPOWER-HUB-CONSTITUTION.md`](../../constitution/EMPOWER-HUB-CONSTITUTION.md).

## Lean Artifacts

- One primary artifact per workflow step; ask before creating or updating
  more than 2 files; stop and ask above 5.
- Spec Kit exception: under a work item's `refinement/`, `plan.md` may come
  with `research.md`, `data-model.md`, `quickstart.md` and `contracts/`, and
  smoke tests keep `smoke-tests.md` plus a screenshots folder. Each is written
  only when it has content; they meet the policy's "too large" and "reused
  independently" criteria (later skills read them).

See [`misc/lean-artifact-policy.md`](../misc/lean-artifact-policy.md).

## Stack Profiles

- Everything stack-specific in the `speckit-*` skills (rule sources, quality
  gates, commands, repo skills, conventions, smoke-test recipes) comes from
  `docs/governance/<stack>/speckit-profile.md`, registered in
  `workspace.config.json`. The repo's own docs win on conflict (constitution §4).
- Who runs builds and tests follows each repo: the user on iOS, the agent on
  Android and Mockoon. Results are recorded only when they actually ran or the
  user reported them (constitution §5).
- A stack may have a versioned constitution next to its profile
  (`docs/governance/<stack>/constitution.md`: iOS today, Android planned). The
  `speckit-*` skills check its principles and Hard Constraints with the
  profile's quality gates. On conflict with the repo's own docs, the repo wins
  until the stack's tech lead amends it through `/speckit-constitution`.

See [`.claude/skills/speckit-specify/SKILL.md`](../.claude/skills/speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills).

## Gates

- Three formal human gates only: `plan.md` approved before
  `/speckit.tasks`, `tasks.md` approved before `/speckit.implement`,
  `Ready for PR` verdict before `/speckit.pull-request`.
- Gates apply per repo when a change spans more than one.

See [`constitution/EMPOWER-HUB-CONSTITUTION.md#6-formal-human-gates`](../../constitution/EMPOWER-HUB-CONSTITUTION.md#6-formal-human-gates).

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

See [`constitution/EMPOWER-HUB-CONSTITUTION.md`](../../constitution/EMPOWER-HUB-CONSTITUTION.md) §9–§11 and [`decisions/adr/README.md`](../../decisions/adr/README.md).

## MCP and Tooling

- MCP is optional, opt-in tooling; no `speckit.*` command silently depends on it.
- Work items are fetched with the `az boards` CLI and PRs created with `az repos pr create` (after explicit confirmation), not through an MCP server.
- Azure DevOps MCP, where a product repo registers one, is for ad hoc manual queries unless the user asks for a specific run. Skills that already use it (`technical-refinement`, `po-*`, `pull-sprint-pbis`) do so only when the user invokes them. `/speckit-specify` requires it explicitly (hub `.mcp.json`, server `azure-devops`) and is user-invoked only.

See [`constitution/EMPOWER-HUB-CONSTITUTION.md#8-mcp-and-external-tooling-boundaries`](../../constitution/EMPOWER-HUB-CONSTITUTION.md#8-mcp-and-external-tooling-boundaries).

## Repo Scope of Commands

- `/speckit.implement`, `/speckit.validate`, and `/speckit.review` run on exactly one repo per invocation; multi-repo changes run once per repo.

See [`constitution/EMPOWER-HUB-CONSTITUTION.md`](../../constitution/EMPOWER-HUB-CONSTITUTION.md) §11.

## Code Exploration

- Check `<repo>/graphify-out/graph.json` and use `graphify query` before
  grepping a product repo.

See [`CLAUDE.md`](../../CLAUDE.md#code-exploration-in-product-repos).

## Release Notes

- New command, agent, skill, workflow, or major capability →
  entry in `docs/release-notes.md` in the same change.

See [`docs/release-notes.md`](../release-notes.md).

## Deferred Decisions

- None currently.
