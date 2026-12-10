# empower

Cross-platform orchestration hub for the Empower product (ISN). It holds **no application code** — it gives Claude (and whoever reads it) a single view of the whole product, and turns a work item (PBI, Feature, or Bug) into a spec, a per-repo plan, tasks, an implementation, evidence, a review, and a pull request.

The real code lives in three independent repositories, cloned as **children inside** this folder's `repos/` directory (each has its own git remote on Azure DevOps; `repos/` is `.gitignore`d here):

```
empower/                    # you are here (the hub)
└── repos/
    ├── Mockoon/            # mock backend (environments, routes)
    ├── MyIsn.Android/      # Android app (Kotlin / Jetpack Compose)
    └── MyIsn.iOS/          # iOS app (Swift / SwiftUI)
```

This README is the practical guide: what exists, when to use it, and how. The rules live in [`CLAUDE.md`](CLAUDE.md) and [`constitution/`](constitution/).

**Contents**
[Quick start](#quick-start) · [Workflow at a glance](#workflow-at-a-glance) · [Which command do I use?](#which-command-do-i-use) · [Commands](#commands) · [Skills](#skills) · [Agents](#agents) · [Hooks](#hooks) · [Governance](#governance) · [Repository layout](#repository-layout) · [docs/](#docsproduct-and-docsengineering--when-to-read-each-one) · [Work items](#docspbis-and-docsbugs--where-work-lives) · [Maintenance](#maintenance) · [FAQ](#frequently-asked-questions)

---

## Quick start

1. **Open this folder (`empower`) in Claude Code.** Commands, agents, skills, and hooks below are only available from here.
2. **Check [`workspace.config.json`](workspace.config.json).** It says where each repo lives on disk (paths relative to this hub). Every command reads paths from it and never hardcodes `../<repo>`. If you move a repo, edit its `path`. Whether a repo is actually cloned is checked live with `ls <path>`, never stored.
3. **Run `/validate-workspace`.** Confirms the three repos are present, on a sane branch, clean, and not behind upstream.
4. **Connect Azure DevOps.** Work items are fetched and written through the hub's `azure-devops` MCP server (`.mcp.json`; used by `/speckit-specify`, `/orchestrate-pbi`, `technical-refinement`, `po-*`): enable it with `/mcp`. `az login` (org `isnsoftware`, project `ISN`) is needed only for `/pull-sprint-pbis` and for Mockoon PRs (`az repos pr create`).
5. **Start work** with `/orchestrate-pbi` (you have a work item ID) or `/orchestrate-feature` (you have a free-text idea).

First time with empty `docs/` or after cloning a repo? Run `/document-projects` (see [Maintenance](#maintenance)).

---

## Workflow at a glance

```
/validate-workspace                  (optional, any time — read-only health check)
        ↓
/orchestrate-feature                 impact analysis, read-only   ─┐ or the fast path:
        ↓                                                           │ /orchestrate-pbi <id>
/speckit-specify #<id>               branches + pbi.md + spec.md    │ runs specify → clarify → plan → tasks,
        ↓                                                           │ pausing at the gates, stopping
/speckit-clarify                     risk scan; asks what matters  ─┘ before implementation
        ↓
/speckit-plan                        plan.md (+ research, data model, contracts, quickstart)
        ↓
/speckit-checklist                   optional — requirement-quality checklists, before approving
        ⏸ GATE 1 — human approves plan.md
        ↓
/speckit-tasks                       tasks.md for the stack repo
        ↓
/speckit-analyze                     recommended — read-only consistency check
        ⏸ GATE 2 — human approves tasks.md
        ↓
/speckit-implement                   in the stack repo, phase by phase; the user commits
        ↓
/speckit-converge ⇄ /speckit-implement   recommended — code vs. spec/plan/tasks; gaps become tasks
        ↓
/speckit-smoke-tests ⇄ /speckit-addition   manual smoke batches; small fixes
        ↓
/speckit-finish                      ADO alignment → mechanical → code review → QA → finish.md
        ⏸ GATE 3 — "Ready for PR" verdict recorded in finish.md
        ↓
/speckit-pull-request                shows the draft, asks before creating it; hub-files commit hand-off
```

- The three gates are the hub's **only** formal human gates ([constitution §6](constitution/hub/hub-constitution.md#6-formal-human-gates)). Chaining commands never skips them.
- Checklist, analyze, converge, smoke tests and addition are *stages*, not gates.
- Each work item has one stack; everything stack-specific comes from `constitution/<stack>/<stack>-speckit-profile.md`.
- Specs, plans, tasks, and PR evidence live **once, here in the hub** (`specs/pbis/<sprint>/<stack>/` and, for bugs, `specs/bugs/<sprint>/<stack>/`, grouped by Azure DevOps sprint); code lives in the child repo on a `feature/ADO-<task-id>-<slug>` or `bugfix/ADO-<task-id>-<slug>` branch (`spike/ADO-<task-id>-<slug>` for an iOS Spike).
- Multi-repo change? One work item per stack, each through its own flow; a plan lists what it needs from other repos under Cross-Stack Dependencies ([constitution §11](constitution/hub/hub-constitution.md#11-platform-autonomy)).

---

## Which command do I use?

| I want to… | Use |
|---|---|
| Check that my three repos are ready | `/validate-workspace` |
| Take a work item from ID to a reviewed PR | `/orchestrate-pbi` → then the Spec Kit flow |
| Find PBIs in a sprint by keyword/tag | `/pull-sprint-pbis` |
| Know what a change touches before editing anything | `/orchestrate-feature` |
| Start a spec from one work item | `/speckit-specify #<id>` |
| Remove ambiguity from a spec | `/speckit-clarify` (then `/grill-me` for depth) |
| Plan the technical work (incl. evidence for risky flows) | `/speckit-plan` |
| Check that the requirements are well written | `/speckit-checklist` |
| Break the plan into tasks | `/speckit-tasks` |
| Check spec, plan and tasks agree before coding | `/speckit-analyze` |
| Write the code in the stack repo | `/speckit-implement` |
| Find what the code still misses (or does against the spec) | `/speckit-converge` |
| Plan and run manual smoke tests | `/speckit-smoke-tests` |
| Apply a small follow-up fix | `/speckit-addition "<change>"` |
| Gate a change before PR | `/speckit-finish` |
| Open the PR | `/speckit-pull-request` |
| Get a commit message for my changes | `/commit-message` (a product repo, or `hub` for the hub itself) |
| Fix a broken test / tiny bug without the whole flow | `/quick-fix <repo> "<problem>"` |
| Draft a Bug for Azure DevOps from pasted context | `/bug-report` |
| Check logging, analytics, and PII masking | `/observability-review` |
| Add the same feature flag to Android *and* iOS | `/add-cross-platform-feature-flag` (one app per session) |
| Translate, add or audit user-facing strings on both apps | `/cross-platform-translation` (writes one app per session) |
| Amend the hub constitution, principles, ledger, a stack profile or stack constitution | `/speckit-constitution "<the change and why>"` |
| Seed a starting direction on a PBI's platform tasks | `/technical-refinement` |
| Turn a PO brief into functional docs + work-item drafts | `/po-functional-documentation` |
| Create approved drafts in Azure DevOps | `/po-work-item-publish` |
| Sync a local PO artifact with an existing work item | `/po-pbi-sync` |
| Refresh `docs/` and baseline specs from the code | `/document-projects` |
| Detect drift in hub docs/commands | `/sync-context` |

---

## Commands

Every slash command is a skill in `.claude/skills/<name>/SKILL.md` (the former `.claude/commands/` folder was merged into skills, as Claude Code now recommends). This section covers the ones you type; skills that load automatically when relevant are under [Skills](#skills). Everything produced is English.

### Fast path and discovery

#### `/orchestrate-pbi` — work item in, plan out

The fast path for one work item of one stack.

```
/orchestrate-pbi #<id>
```

1. Runs `/speckit-specify #<id>`: fetches the work item through the Azure DevOps MCP, classifies type and stack (asks if ambiguous), pauses for your confirmation, creates the branch in the hub and the stack repo, writes `pbi.md` + `spec.md`.
2. Runs `/speckit-clarify` (always; it ends in a few lines when nothing is worth asking), then `/speckit-plan` and offers `/speckit-checklist` (optional) — **stops at gate 1**.
3. After approval: `/speckit-tasks`, `/speckit-analyze` — **stops at gate 2**.
4. **Stops and asks before implementing.** Only after you confirm does it run `/speckit-implement`; smoke tests, finish and the PR stay your call.

#### `/pull-sprint-pbis` — find PBIs in a sprint

```
/pull-sprint-pbis

Sprint: <sprint name or "current sprint">
Filter: <keyword or tag>
```

Resolves the exact iteration path, queries by iteration + keyword/tag, shows a table (ID, title, type, state, tags, detected stack), and archives the pull as one file under `specs/pbis/_sprint-pulls/`. For the items you pick, it points you to `/speckit-specify #<id>`. Read-only against Azure DevOps. If nothing matches, it loosens the filter and tells you.

#### `/orchestrate-feature` — before touching more than one repo

Read-only cross-platform impact analysis (backed by the `product-orchestrator` agent and the `cross-platform-impact` method).

```
/orchestrate-feature

Feature: <description>
```

Returns: affected repos and why, third-party contract impact, state/observability impact, test strategy, recommended order, risks.

### The Spec Kit flow

| Command | Does | Writes |
|---|---|---|
| `/speckit-specify #<id>` *(skill)* | One work item, one stack. Fetches it via the Azure DevOps MCP, classifies `feature`/`bugfix`/`spike` and the stack, creates `<type>/ADO-<id>-<slug>` in the hub **and** the stack repo, archives a verbatim copy, writes the spec (prioritized user stories, `FR-`/`SC-`, Bug Details for bugs, sourced assumptions, Open Questions) and a quality checklist. Refuses while another work item's folder is uncommitted | `specs/pbis/<sprint>/<stack>/ADO-<id>-<slug>/` (bugs: `specs/bugs/<sprint>/<stack>/…`; `<sprint>` from the item's Iteration Path, shown at the pause): `description/{pbi,spec}.md`, `refinement/checklists/requirements.md` |
| `/speckit-clarify` *(skill)* | Works on the current branch's work item. Scans coverage, looks in `pbi.md` / hub docs / the stack code before asking, asks up to 5 questions one at a time, folds each answer into the spec, reports drift against Azure DevOps, and offers a `/grill-me` session when something high-impact is left | `description/spec.md` (Clarifications + affected sections), the quality checklist |
| `/speckit-plan` *(skill)* | Refuses while the spec has `[NEEDS CLARIFICATION]`. Rules Check against the stack profile's quality gates + hub rules; research grounded in the real code (for a bug, the root cause first); data model, contracts and quickstart only when they have content; an **Evidence Matrix** for high-risk flows (login/Jumio, ISN ID wallet, geolocation, certificates, worker forms, contract changes); Cross-Stack Dependencies. Starts `Approval Status: Pending` | `refinement/plan.md` (+ `research.md`, `data-model.md`, `contracts/`, `quickstart.md`) |
| `/speckit-checklist` *(skill)* | *Optional.* "Unit tests for English": checks the requirements are complete, clear and measurable — not that code works | `refinement/checklists/<domain>.md` |
| `/speckit-tasks` *(skill)* | Refuses unless `plan.md` is `Approved`. Tasks by user story, in the profile's layer order, each code task with its file path, repo skill and a short before/after snippet (one `Generated by` line when a repo skill generates the code); test policy and validation commands from the profile. Starts `Approval Status: Pending` | `refinement/tasks.md` |
| `/speckit-analyze` *(skill)* | Read-only consistency check across spec, plan and tasks (coverage, ambiguity, rule violations, Evidence Matrix coverage) | nothing — chat report |
| `/speckit-implement` *(skill)* | Refuses unless `tasks.md` is `Approved`; only the stack repo, never on a protected branch; delegates to the repo's own skills; does `[HUB]` doc tasks with the Polish phase; stops after every phase for review and a commit message from `/commit-message` — **the user commits**. Builds/tests run by the agent (Android, Mockoon) or reported by the user (iOS) | code in the stack repo; `[X]` in `tasks.md` |
| `/speckit-converge` *(skill)* | *Recommended* after implement. Reads the stack repo's code against the spec, plan, tasks and rules (a ticked task is not evidence); grades gaps as missing / partial / contradicts / unrequested; after you confirm, appends them as a `Phase N: Convergence` for `/speckit-implement`. Never edits code | a Convergence phase in `tasks.md` (+ Approval Notes line) |
| `/speckit-smoke-tests` *(skill)* | Derives manual tests from the spec and quickstart; batches from least to most invasive (Mockoon levers and dev menus first, then temporary code marked `SMOKE-TEST-SETUP`, always reverted); you run the app, it records results and snapshots | `refinement/smoke-tests.md`, `smoke-tests-screenshots/` |
| `/speckit-addition` *(skill)* | Small follow-up change: brief spec-impact check, exact spec/tasks edits for approval, focused implementation | `spec.md`, `tasks.md`, code |
| `/speckit-finish` *(skill)* | Gate 3. Stage 0 work item alignment (live Azure DevOps work item vs `pbi.md` and `spec.md`; gaps become `/speckit-addition` prompts), Stage 1 mechanical (profile commands; real results only), Stage 2 code review (`code-reviewer`, profile quality gates), Stage 3 QA (`qa-reviewer`, smoke results, Evidence Matrix). Writes the verdict, an out-of-code checklist and the PR description; fixes become `/speckit-addition` prompts | `refinement/finish.md` |
| `/speckit-pull-request` *(skill)* | Requires the `Ready for PR` verdict in `finish.md` (warns and records an override otherwise); **shows the draft and asks before** creating it with `gh` (iOS, Android) or `az` (Mockoon). Never pushes or marks it ready. Ends with a ready-to-paste commit for the hub's work item files | the draft PR |
| `/speckit-constitution` *(skill)* | Not a flow stage: proposes an amendment to the hub's governance (constitution, principles, ledger, a stack profile or stack constitution) with a semver bump and a Sync Impact Report, and applies it only after sign-off from a named approver | the governance file(s) and their dependents |

To proceed past a gate without approval, say so explicitly; the override is recorded in the artifact's Approval Notes, never applied silently.

### Everyday shortcuts

| Command | Use |
|---|---|
| `/validate-workspace` | Read-only: each repo present? branch (flags protected)? clean/dirty? behind upstream? graphify graph present? Verdict READY / WITH WARNINGS / NOT READY. Never fetches, pulls, or checks out |
| `/quick-fix <repo> "<problem>"` | Fast lane for a broken test, simple build error, or narrow bug in **one** repo. Refuses (and redirects to `/orchestrate-pbi` or `/speckit-specify #<id>`) when it needs acceptance criteria, touches a contract/auth/CI/UI style, or the diff is large. Skips no gate because it uses none; writes no hub files |
| `/bug-report` | Turns pasted bug context (description, repro, logs, screenshots) into ONE Azure DevOps-ready Bug draft at `specs/bugs/_drafts/<stack>/<slug>.md`, status Draft, no invented ID. Does not touch Azure DevOps — publish with `po-work-item-publish` |
| `/observability-review <repo\|both> [scope]` | Read-only findings on logging/analytics in a diff or area: secrets/tokens in logs, PII masking, payload logging, build-variant exposure, analytics parity, crash reporting. Baseline is `docs/engineering/observability.md` |
| `/sync-context [focus]` | Drift audit. Compares hub files with each other, the decisions ledger, and `docs/` with the real code. Produces a report and **stops**; applies only findings you approve. Never rewrites the constitution or past release notes |

---

## Skills

Skills are either invoked as `/<name>` or loaded automatically when relevant. The repo-local skills of `MyIsn.Android` / `MyIsn.iOS` are separate and only appear while working under those paths.

### Orchestration and Azure DevOps

| Skill | Invoke | Use |
|---|---|---|
| `orchestrate-pbi`, `pull-sprint-pbis`, `orchestrate-feature` | `/…` | Documented under [Commands](#commands) |
| `technical-refinement` | `/technical-refinement` (give a PBI id) | Validates the PBI, finds its platform child tasks (`Mobile Task` iOS/Android, `[Mockoon]` Task), grounds each in the real code, and writes a light starting-direction template onto **each** child task. Each platform filled independently from its own code. Uses the Azure DevOps MCP |
| `document-projects` | `/document-projects` | See [Maintenance](#maintenance) |
| `add-cross-platform-feature-flag` | `/add-cross-platform-feature-flag` | Adds one feature flag to both apps by delegating to each repo's own `feature-flag` skill, keeping the Remote Config key **identical**. One app per session: it agrees the key, does the first app, and prints the command for a second session. Single-platform flag? Use that repo's skill directly |

### Product Owner flow (before a work item exists)

| Skill | Use |
|---|---|
| `po-functional-documentation` | Interactive, approval-driven: turns a feature brief, PO notes, Figma context, or existing docs into functional documentation and Azure DevOps-ready work-item drafts under `docs/po/<feature-slug>/`. Never implements, never touches Azure DevOps |
| `po-work-item-publish` | **Create-only** publish of approved drafts from `docs/po/<feature-slug>/work-items/`, or a `/bug-report` draft from `specs/bugs/_drafts/<stack>/`, into Azure DevOps (org `isnsoftware`, project `ISN`). Per-item approval; never updates, deletes, or links |
| `po-pbi-sync` | For work items that **already exist**: reads their real history, reconciles `docs/po/<feature-slug>/`, and writes back only if you explicitly ask |

PO path: `po-functional-documentation` → review → `po-work-item-publish` → (later changes) `po-pbi-sync`. Bugs found along the way: `/bug-report` → `po-work-item-publish`.

### Methodology (loaded by commands and agents; also usable directly)

| Skill | Purpose |
|---|---|
| `product-context` | Cross-platform checklist (repos, ISN API and Mockoon contract, third-party SDKs, sensitive flows, observability, user types and locales, flag parity) |
| `cross-platform-impact` | Classify impact per repo, additive vs. breaking contract, older-installed-version risk, Mockoon mirroring, sequencing |
| `bdd-specification` | Write observable Given/When/Then acceptance criteria |
| `grill-me` | Relentless interview in rounds (numbered questions + recommended answers) until shared understanding; on a work item branch it writes settled decisions back to the spec. From mattpocock/skills (MIT) |
| `quality-gates` | What evidence each stage needs; which flows are high-risk. Adds **no** gate |
| `qa-review` | Trace each acceptance criterion to real evidence; a passing test isn't a correct test |
| `security-review` | Manual mobile security lens (tokens/session, biometrics, Jumio/KYC, ISN ID wallet, geolocation, deep links, PII, SDKs). Never runs a scanner |
| `safe-refactoring` | Behavior-preserving refactors: tests first, small steps, no contract/UI change |
| `cross-platform-translation` | One meaning, one translation on both apps in all 8 languages: reuses existing strings across platforms, applies shared language rules (pt-BR, protected terms, placeholders, plurals), delegates iOS writes to the repo's `add-translation`, and regenerates the Android-vs-iOS matrix in `docs/translations/`. Audit mode is read-only |
| `android-expert` / `ios-expert` | Routing layer: what to read in the repo first (its `CLAUDE.md`/`AGENTS.md`, design tokens / StyleKit, graphify graph, own skill catalog) and which repo skill to hand work to |
| `architecture-diagrams` | Mermaid flow/impact diagrams for specs, plans, and PR evidence |
| `drawio-diagram-generation` | draw.io (`mxGraphModel`) XML — only when a draw.io file is asked for |

---

## Agents

Catalog: [`.claude/agents/agents.md`](.claude/agents/agents.md). You rarely call these directly; commands delegate to them. **All are read-only** (they report or propose, never edit).

| Agent | Backs | Role |
|---|---|---|
| `product-orchestrator` | `/orchestrate-feature` | Cross-platform impact analysis |
| `code-reviewer` | `/speckit-finish` stage 2 | Diff review against artifacts, repo standards, style guide, observability, contracts |
| `qa-reviewer` | `/speckit-finish` stage 3 | Criteria → evidence; security considerations verified / not verified; spec drift |
| `cross-platform-reviewer` | `/speckit-finish` (sibling work item on another stack) | Android vs. iOS vs. Mockoon drift: behavior, flags, contract, analytics |
| `current-state-analyzer` | `/speckit-plan` research; `docs/engineering/<stack>-current-state.md` | How a feature is implemented today |
| `documentation-maintainer` | `/sync-context` | Deeper doc drift; proposes minimal fixes |
| `code-refactor-planner` | `safe-refactoring` | Plans a behavior-preserving refactor |

The review agents report findings only — **only `/speckit-finish` sets the verdict.**

---

## Hooks

Configured in `.claude/settings.json`; scripts in `.claude/hooks/`.

| Hook | Event | What it does |
|---|---|---|
| `enforce-one-repo-per-session.sh` | `PreToolUse` (Edit/Write/MultiEdit) | Blocks a session that has started editing `MyIsn.Android` from also editing `MyIsn.iOS` (and vice-versa). Hub files are never gated. The block message names the one-time override if a task truly must switch |
| `check-upstream-updates.sh` | `SessionStart` | `git fetch origin master` in each present child repo; reports how many commits each is behind and asks whether to pull. Never pulls. Checks only `master`, not your current branch |
| `token-log-start.sh` / `token-log-stop.sh` | `UserPromptSubmit` / `Stop` | Logs per-turn token usage and a local daily budget to `.claude/token-usage/<user>.csv` (gitignored — it holds prompt snippets). Budget: `CLAUDE_TOKEN_DAILY_LIMIT` in `settings.json` (default 1,000,000). Local tracking, not Anthropic's real rate limit |

**Permissions:** `settings.json` allows read-only `ls`/`find`/`grep`/`rg` and **denies** `git -C … push|commit|reset --hard|clean`, `rm -rf`, `fastlane`, and `xcrun altool|notarytool`. Hook commands are resolved from `$CLAUDE_PROJECT_DIR`, so they keep working when a session's working directory moves into a child repo. `settings.local.json` is your personal override and is never committed.

### Implementing Android and iOS in parallel

Each work item has one stack, so a change that needs both apps is two work items (usually the Android and iOS children of the same PBI), each through its own flow. The Spec Kit skills find their work item from the **hub's current branch**, so one hub clone advances one work item at a time:

- **Sequential (default):** finish or pause one work item, then switch the hub (and that stack repo) to the other work item's branch.
- **Truly parallel:** use a second hub clone with its own `repos/` checkouts, one Claude Code session per clone. Two sessions in the same hub clone would switch each other's branch.

The one-repo hook still keeps any single session out of the other app's repo.

---

## Governance

Each rule has **one owning file**; everything else links to it (see [`constitution/hub/hub-lean-artifact-policy.md`](constitution/hub/hub-lean-artifact-policy.md)).

| Topic | Owner |
|---|---|
| Hard rules, boundaries, the 3 gates, contract/security/platform rules, amendment | [`constitution/hub/hub-constitution.md`](constitution/hub/hub-constitution.md) (§1–§12) |
| The *why*: 8 engineering principles | [`constitution/hub/hub-engineering-principles.md`](constitution/hub/hub-engineering-principles.md) |
| Current decisions at a glance (index only) | [`constitution/hub/hub-current-decisions.md`](constitution/hub/hub-current-decisions.md) |
| File-count limits, artifact minimalism, Lean Mode | [`constitution/hub/hub-lean-artifact-policy.md`](constitution/hub/hub-lean-artifact-policy.md) |
| Cross-repo architecture decisions | [`constitution/hub/adr/`](constitution/hub/adr/hub-adr-process.md) (use `hub-adr-template.md`; never edit history — supersede) |
| New capability log | [`CHANGELOG.md`](CHANGELOG.md) |

**Hard rules in short** (full text in the constitution): no product code in the hub; no deploy; no commit/push/PR as a workflow side effect; no CI/CD, signing, infra, or secrets changes; artifacts in English; unknowns go to Open Questions, never guessed; product code never references the hub; never log passwords, OTPs, tokens, auth headers, payment data, secrets, or sensitive PII.

**Lean by default:** up to 2 files without asking, 2–5 with a short plan, more than 5 stop and phase it. Lean Mode phrases you can use on any command: *"Run this in lean mode…"*, *"Proposal only. Do not edit files yet."*, *"Apply only the approved minimal changes."*

**Release notes:** adding a command, agent, skill, workflow, or major capability? Add a row to `CHANGELOG.md` (Date, Functionality, Created By, Documentation link) in the same change. Skip typo/wording edits.

---

## Repository layout

```
empower/
├── CLAUDE.md                     entry point for Claude (pointers, not restatements)
├── README.md                     this guide
├── workspace.config.json         repo paths (single source of truth)
├── constitution/                 one folder per scope
│   ├── hub/                      hub-constitution.md, hub-engineering-principles.md, hub-current-decisions.md,
│   │                             hub-lean-artifact-policy.md
│   │   └── adr/                  hub-adr-process.md, hub-adr-template.md, hub-adr-<NNNN>-<slug>.md
│   ├── ios/                      ios-constitution.md, ios-speckit-profile.md
│   ├── android/                  android-speckit-profile.md
│   └── mockoon/                  mockoon-speckit-profile.md
├── docs/
│   ├── product/                  README.md (product, features, parity) + features/<feature>.md
│   ├── engineering/              architecture, api-contracts, observability, style-guide, <stack>-current-state.md, design-system/
│   ├── translations/             Android-vs-iOS string matrix, one .xlsx per feature (/cross-platform-translation)
│   └── po/                       PO drafts (<feature-slug>/), created on first use of /po-functional-documentation
├── specs/
│   └── pbis/, bugs/              one folder per work item (see below)
├── CHANGELOG.md                  hub release notes
├── .claude/
│   ├── agents/                   *.agent.md + agents.md catalog
│   ├── skills/                   <name>/SKILL.md — every slash command and method skill
│   ├── hooks/                    enforce-one-repo, check-upstream, token-log-*
│   └── settings.json             permissions + hooks (settings.local.json is yours, uncommitted)
├── .ai/                          LLM navigation index (repo.yaml, symbols.yaml)
└── repos/                        Mockoon/, MyIsn.Android/, MyIsn.iOS/ — child repos (not tracked here)
```

## docs/product and docs/engineering — when to read each one

| File | Read it when… |
|---|---|
| `docs/product/README.md` | You need business context (users, platforms) or want a feature's Android vs iOS parity at a glance |
| `docs/product/features/*.md` | You need a feature's behavior (login/onboarding, visits, courses/LMS, ISN ID wallet, hazard assistant, quick check, toolbox talks, and more) |
| `docs/engineering/architecture.md` | You need how the repos fit together, or how to run an app against Mockoon |
| `docs/engineering/<stack>-current-state.md` | You need one app's architecture, SDKs, testing and known gaps |
| `docs/engineering/api-contracts.md` | The change touches a third-party or mock-backend contract |
| `docs/engineering/observability.md` | The change adds/alters logs, analytics events, or any PII field |
| `docs/engineering/style-guide.md` | **Any** UI-visible change in Android or iOS — colors, typography, spacing, components, icons, logos |
| `docs/engineering/design-system/` | You touch a shared design-system component (accordion, bottom sheet): cross-platform parameter mapping and proposed API |
| `docs/translations/` | The change adds or alters user-facing strings — what each platform says today, in every language |
| `constitution/hub/hub-lean-artifact-policy.md` | Before creating or updating more than 2 files here |
| `constitution/hub/hub-current-decisions.md` | You want the current rules at a glance |
| `CHANGELOG.md` | You add a new command/agent/skill/capability |

## specs/pbis and specs/bugs — where work lives

```
specs/pbis/<sprint>/<android|ios|mockoon>/ADO-<id>-<slug>/   every work item except bugs
specs/bugs/<sprint>/<android|ios|mockoon>/ADO-<id>-<slug>/   Bug work items
├── description/   pbi.md (verbatim copy of the work item), spec.md
└── refinement/    plan.md, research.md*, data-model.md*, contracts/*, quickstart.md*,
                   checklists/, tasks.md, smoke-tests.md*, smoke-tests-screenshots/*, finish.md
                   (* only when they have content)
specs/pbis/<sprint>/<stack>/technical-refinement/           /technical-refinement archives
specs/pbis/_sprint-pulls/                                   /pull-sprint-pbis history
specs/bugs/_drafts/<stack>/                                 /bug-report drafts (no ADO id or sprint yet)
docs/po/<feature-slug>/                                     PO flow drafts (before a work item exists)
```

`<sprint>` is the work item's Azure DevOps sprint (`System.IterationPath`) as a folder name — `ISN\Ninja Storm\PI16 S5 (Nov 17 - Dec 2)` → `pi16-s5` — or `_backlog` when it has no sprint. `/speckit-specify` reads it once, when it creates the folder; every skill finds a work item by its ID across all sprints, so a folder can be moved to another sprint with `git mv` without breaking anything ([folder contract](.claude/skills/speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills)). `<id>` is the real Azure DevOps number — never invented. `<slug>` is a short kebab-case description of the title. Paths come from `workspace.config.json` (`artifacts`).

---

## Maintenance

| Task | How |
|---|---|
| Docs feel stale, or a repo was just cloned or changed a lot | `/document-projects` — read-only over the child repos; **regenerates** `docs/product/README.md`, the `docs/engineering/` reference docs and the `<stack>-current-state.md` baselines from the real code (not append-only; this hub's docs have no undo beyond git), so review the diff |
| Check hub files and docs for drift | `/sync-context` (audit first, then approve fixes) |
| Added a command, agent, skill, or ADR | Add the `CHANGELOG.md` row; add it to `.claude/agents/agents.md` if an agent; extend `.ai/symbols.yaml` |
| Changed a governance rule | Edit the **owning** file only, then keep `hub-current-decisions.md` consistent |
| Code exploration in a child repo | If `<repo>/graphify-out/graph.json` exists, run `graphify query "<question>"` (or `path` / `explain`) from inside that repo before grepping. A hub session doesn't inherit a child repo's own hooks, so the hub `CLAUDE.md` asks for this explicitly |
| Mock backend | `repos/Mockoon/` has its own README; environments are merged from `mockoon-configs/` (`scripts/merge-configs.js`) |

---

## Frequently asked questions

**Which repos are cloned here?**
`Mockoon`, `MyIsn.Android`, `MyIsn.iOS`, as folders under this hub's `repos/` directory. Every command confirms a repo is present with `ls <path>` (resolved from `workspace.config.json`) before touching it.

**Why do specs, plans, and tasks live here instead of in the app repos?**
A cross-platform PBI has one view even when the implementation happens in two repos.

**Can `/speckit-pull-request` create the PR right away?**
No. It shows the generated title, body and exact command, and asks for explicit approval before calling `gh pr create --draft` (iOS, Android) or `az repos pr create` (Mockoon).

**A command refused to run. Why?**
Refusals are intentional and name what's missing: a required artifact (e.g. no `plan.md`), a missing approval (`Approval Status` not `Approved`), a protected branch, or an attempt to implement two repos in one run. Fix the cause or give an explicit override, which gets recorded.

**When do I skip the full flow?**
For a tiny, well-understood fix in one repo use `/quick-fix`. Anything needing acceptance criteria, a contract change, or UI-style change goes through the flow.

**Does the hub write product code?**
Never. Code is written only in the child repo: inside the Spec Kit flow via `/speckit-implement` or `/speckit-addition` (plus temporary, always-reverted setups during `/speckit-smoke-tests`); outside it only via the two narrow exceptions, `/quick-fix` and `/add-cross-platform-feature-flag` ([constitution §4](constitution/hub/hub-constitution.md#4-repository-boundary)). Always on a `feature/`, `bugfix/` or (iOS) `spike/` branch, never a protected one. Product code must also never reference the hub.

**What if `/pull-sprint-pbis` finds nothing?**
It loosens the filter (e.g. drops a keyword) before reporting zero results, and says it did.
