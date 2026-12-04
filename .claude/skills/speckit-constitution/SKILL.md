---
name: speckit-constitution
description: Propose, and only after explicit sign-off apply, an amendment to the hub's governance — the constitution, the engineering principles, the decisions ledger or a stack's Spec Kit profile — with a semver bump, a Sync Impact Report and the dependent skills and docs kept in sync. Never edits a product repo. User-invoked.
argument-hint: "\"<the change and why>\""
disable-model-invocation: true
---

# speckit-constitution

Ported from the `speckit-constitution` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). There it amends the iOS repo's own constitution. Here it amends the **hub's** governance, the stack profiles and the stack constitutions that every `speckit-*` skill reads. Product repos own their in-repo rules (`AGENTS.md`, Android's `.claude/rules`…); this skill never edits them. A stack constitution kept in the hub (`constitution/<stack>/<stack>-constitution.md`, iOS today) belongs to that stack's team: its tech lead is the approver.

Changes to governing documents are deliberate and visible, never silent edits in passing (constitution §12). Until an owner is defined, an amendment needs explicit sign-off from whoever owns the hub initiative (§12 Open Question).

## Step 1 — Classify the change

| Target | File | Versioned? |
|---|---|---|
| Hub constitution | `constitution/hub/hub-constitution.md` | Yes (semver) |
| Engineering principles | `constitution/hub/hub-engineering-principles.md` | Yes (semver) |
| Decisions ledger | `constitution/hub/hub-current-decisions.md` | No; it's an index and must match the documents above |
| Lean artifact policy, ADR process | `constitution/hub/hub-lean-artifact-policy.md`, `constitution/hub/adr/hub-adr-process.md` | No; keep the ledger consistent (ADRs themselves are superseded, never amended) |
| Stack profile | `constitution/<stack>/<stack>-speckit-profile.md` | No; update its "Facts read … on <date>" line |
| Stack constitution | `constitution/<stack>/<stack>-constitution.md` | Yes (semver per its own Governance section) |

- **Profile change driven by a repo change:** cite the repo file and commit it came from (`git -C <repo> show origin/<default>:<path>`).
- **Repo rule wrong at the source:** say so and stop. The fix belongs to that repo's team.

## Step 2 — Draft

1. Read the current text of every target. If a versioned document has no version line yet, propose adding one:
   - `**Version**: 1.0.0`;
   - `**Ratified**: TODO(RATIFICATION_DATE)`, unless the user knows the date;
   - `**Last amended**: <today>`.
2. Draft the exact edits.
   - Each rule is declarative and testable, with its rationale.
   - Never weaken a hard rule for convenience (§12). A missing fact is `TODO(<FIELD>)` plus an entry in the report.
3. **Version bump:**
   - **MAJOR:** a rule is removed or redefined incompatibly.
   - **MINOR:** a rule or section is added, or guidance is materially expanded.
   - **PATCH:** wording, clarification, links.
   - If the bump is ambiguous, explain your reasoning before choosing.

## Step 3 — Dependent files

Search the hub (excluding `repos/`) for every file that restates or relies on the changed rule:

| Changed area | Usually affects |
|---|---|
| Product-repo edits (§4, §5) | `speckit-implement`, `speckit-smoke-tests`, `speckit-addition`, `quick-fix`, `add-cross-platform-feature-flag`, the one-repo hook |
| Gates (§6) | `speckit-plan`, `speckit-tasks`, `speckit-implement`, `speckit-finish`, `speckit-pull-request`, the ledger's Gates section, `README.md` |
| MCP and tooling (§8) | `speckit-specify`, `technical-refinement`, `orchestrate-pbi`, `pull-sprint-pbis`, the ledger |
| Platform autonomy (§11) | the one-repo hook, `speckit-implement`, `README.md` (parallel work) |
| Lean policy | `constitution/hub/hub-lean-artifact-policy.md`, the ledger, skills that write extra artifacts |
| A profile section's name or meaning | the profile format in `speckit-specify` (Folder contract → Stack profile) and every `speckit-*` skill citing that section |
| A stack constitution's principle or Hard Constraint | that stack's profile (`## Rule sources`, `## Quality gates`, `## Open questions`) and its `<stack>-expert` skill |

Also check `CLAUDE.md`, `README.md`, `.claude/agents/*`, `.ai/symbols.yaml` and the ledger. Mark each file **update** or **unaffected**.

## Step 4 — Sync Impact Report and sign-off

Show the whole proposal:

```
Sync Impact Report
Version: <old> → <new> (<bump> — <why>)
Modified rules: <§ / old title → new title>
Added: … · Removed: …
Dependent files: <path — update | unaffected>
Deferred TODOs: …
```

Then ask for explicit sign-off: who approves, and "Apply this amendment? (yes/no)". Edit nothing before a "yes" naming the approver.

## Step 5 — Apply the approved amendment

1. Edit the targets.
   - For a versioned document, update the version and dates and prepend the Sync Impact Report as an HTML comment, including the approver and date.
   - Keep the ledger consistent in the same pass (§12).
2. Update the dependent files marked **update**. Follow the lean policy: above 5 files, ask whether to continue or split into phases.
3. Report what changed and print a commit message with the `commit-message` skill for the hub, e.g. `docs: Amend hub constitution to v1.1.0 (temporary smoke-test edits)`. The user commits.

## Rules

- Never edits product repos, CI/CD, secrets or release configuration.
- Never applies without the explicit sign-off of a named approver.
- Never leaves dependent files silently out of date: each one is updated or listed as pending.
- **Scope guard.** Does only governance work. Any other request in the input (a feature, code, a refactor, a build) is left undone and listed under **Next Actions** in the report, with the skill that handles it (e.g. `/speckit-specify`). Ask when it's unclear whether something is governance.

## Differences from the iOS skill

| iOS `speckit-constitution` | Here | Why |
|---|---|---|
| Amends the iOS repo's `.specify/memory/constitution.md` | Amends the hub constitution, principles, ledger, stack profiles and stack constitutions (the iOS one now lives at `constitution/ios/ios-constitution.md`) | The hub's flow is governed by these; repos own their in-repo rules |
| Fills an unratified template | Amendments only; adds a version line on first use | The hub constitution already exists |
| Dependent list = iOS speckit skills, `AGENTS.md`, `README.md` | Hub skills, agents, hook, ledger, README, `CLAUDE.md`, the profile format | Hub-wide consistency |
| Applies directly | Explicit sign-off with a named approver | Constitution §12 |
| No scope guard | Non-governance requests go to Next Actions | Adopted from upstream Spec Kit 1.4.5 |
