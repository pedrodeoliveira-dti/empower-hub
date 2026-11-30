# Spec Kit profile — MyIsn.iOS

Read by every `speckit-*` skill for work items whose stack is `ios`. Format: [`speckit-specify` → Stack profile](../../.claude/skills/speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills).
Facts read from `repos/MyIsn.iOS` at `master` on 2026-11-27; iOS constitution adopted 2026-11-30; moved to `constitution/ios/` on 2026-11-30; precedence updated 2026-11-30 (the iOS constitution wins over the repo's docs, decided by Wagner Duarte in chat); Figma prerequisite and the repo-skill build rule added 2026-11-30. The repo's own documentation wins over this profile on conflict, and the iOS constitution wins over the repo's documentation (hub constitution §4).

## Identity

| Item | Value |
|---|---|
| Repo path | `repos/MyIsn.iOS` (`workspace.config.json`) |
| Default branch | `master`, never `main` (`AGENTS.md`) |
| Branch types | `feature`, `bugfix`, `spike` only (iOS constitution); `/speckit-specify` creates `spike/` for a `Spike` work item, `bugfix/` for a `Bug`, `feature/` otherwise |
| Hosting / PR tool | GitHub `ISN-Software-Corp/MyIsn.iOS` → `gh pr create --draft` |
| PR template | `.github/pull_request_template.md`: Work Item, Description, Root Cause (bugs only), Solution (bugs only), Links, Testing Steps, Screenshots and Recordings, Commit Messages |
| PR title / work-item link | `ADO-<id>: <title>`; body carries `AB#<id>` (required by the repo's "Require Work Item" check; a bare `#<id>` links a GitHub issue) |
| Source roots | `Empower/`, `StyleKit/`, `EmpowerTests/` |

## Rule sources

Read in this order before planning, implementing or reviewing:

1. `CLAUDE.md` — imports `AGENTS.md`; invoke `figma-implement-ios` before writing any view body that has a Figma spec; ask before generating tests after a ViewModel change.
2. `AGENTS.md` — single source of truth: pre-work protocol, MVVM screen layout, navigation registration, Swift Testing rules, SwiftLint, secrets, commit messages.
3. `README.md` — build prerequisites (SwiftLint, Mockoon), simulator setup.
4. [`ios-constitution.md`](ios-constitution.md) (in the hub, next to this profile) — the iOS team's constitution: principles I–X and the Hard Constraints that the `speckit-*` skills check. **It has the higher priority when building iOS code:** where it disagrees with `AGENTS.md`, the constitution wins, except the known exception listed under Open questions (SSL pinning). The repo's own `.specify/memory/constitution.md`, if a machine still has one, is superseded.
5. UI work only: `StyleKit/` and the hub's [`docs/engineering/style-guide.md`](../../docs/engineering/style-guide.md).

## Quality gates

1. SwiftLint: zero violations on new or modified code (`.swiftlint.yml`).
2. Unit tests pass on iPhone 17 / iOS 26, language English (US). **User-run.**
3. Clean build. **User-run.**
4. Screen convention: `{Name}ViewModel.swift` and `Views/{Name}View.swift`; `+Requests.swift` only when the screen calls a service; `+Alerts.swift` only when it shows alerts; no empty files.
5. Push-navigated screens registered in both `Empower/Shared/Environment/Navigation/AppRoute.swift` and `AppRouteViewBuilder.swift`; no ad-hoc navigation.
6. A new feature flag touches all 4 flag files (see Feature flags).
7. Swift Testing only: no new XCTest files, no mixing; no shared test helpers or `verify…` utilities.
8. Work covered by a repo skill goes through that skill (see Repo skills).
9. User-facing text uses localization keys; colors, fonts and components come from StyleKit — nothing hardcoded.
10. No secrets: `secrets.txt` and `Empower/Keys.swift` never staged.
11. No SSL/TLS certificate pinning (`AGENTS.md`, security decision MOB-I-01). Known exception to iOS constitution principle VIII (see Open questions).
12. Fixtures are guarded by `#if !APPSTORE`.
13. Network schemas conform to `DTO` (`SendableCodable & Hashable`), not `SendableCodable` alone (iOS constitution III).
14. Every Hard Constraint in the iOS constitution holds; gates 1–13 summarize most of them.

## Architecture and layer order

- SwiftUI app, iOS 17 minimum, Xcode 26. MVVM; navigation centralized in `NavigationState` + `AppRoute` + `AppRouteViewBuilder`.
- Screens: `Empower/Screens/<Feature>/`. Shared UI: `Empower/Shared/`. Networking: `Empower/Networking/Services/<Feature>/`, endpoints in `Endpoint.swift`. Design system: `StyleKit`, a local Xcode subproject (`StyleKit/StyleKit.xcodeproj`).
- Task order inside a user story: Schemas/models → Service + `Endpoint` cases → ViewModel (`+Requests`, `+Alerts`) → Views → navigation registration → localization keys → tests (after the test gate).

## Build, lint and test

| Item | Value |
|---|---|
| **Who runs builds and tests** | **The user.** The agent never runs `xcodebuild` or a simulator; it names the suites to run and records the results the user reports. Source: the iOS team's Spec Kit skills (`speckit-implement`, `speckit-finish`). |
| Lint (agent may run) | `swiftlint lint <changed files>` |
| Lint fix | `swiftlint lint --fix <file>`. The repo's `PostToolUse` hook does this only in sessions rooted in the iOS repo; a hub session runs it itself. |
| Builds a repo skill asks for | Still the user's. `figma-implement-ios` verifies a new StyleKit component's Xcode target membership with a real `xcodebuild build`: in a hub session the agent doesn't run it — it gives the user the exact build the skill names (run from the repo root) and records the result they report. Decided by Wagner Duarte in chat, 2026-11-30. |
| Unit tests (user) | Xcode, or `xcodebuild test -project Empower.xcodeproj -scheme Empower -destination 'platform=iOS Simulator,name=iPhone 17'` |
| Device / locale | iPhone 17 / iOS 26, English (US) — some tests depend on the locale |
| Generate `Keys.swift` | `python3 build.py ios secrets.txt Empower/Keys.swift` (user, local only) |

## Test policy

- Framework: Swift Testing. Tests in `EmpowerTests/Unit Tests/`, mirroring the source tree.
- Struct suites, `makeSUT`, flat Arrange/Act/Assert, parameterized `@Test(arguments:)`, `+Requests` test-file split.
- **Test gate:** after creating or modifying a ViewModel, ask the user whether to generate or update tests (`AskUserQuestion`); only on "yes" run the `unit-test` skill. Tests come after the implementation they cover, not first.
- Fixtures via the `fixture` skill.

## Repo skills

Invoke the repo skill instead of hand-writing the pattern.

| Task type | Skill | Notes |
|---|---|---|
| `new-screen`, `screen-structure-edit` | `screen` | ViewModel, `+Requests`, `+Alerts`, View, test shell, navigation registration |
| `api-endpoint` | `service` | Generated from an OpenAPI/Swagger YAML; also creates schemas, spy, fixtures, tests |
| `unit-tests` | `unit-test` | ViewModel tests, only after the test gate |
| `test-fixtures` | `fixture` | |
| `feature-flag` | `feature-flag` | 4 files; for both apps use the hub's `add-cross-platform-feature-flag` |
| `figma-ui` | `figma-implement-ios` | Mandatory before writing a view body that has a Figma spec. Needs Figma tools: the repo's own `figma` server (its `.mcp.json`) isn't loaded by a hub session, so authorize the claude.ai Figma connector. Without it, stop and tell the user; never hand-write the view instead |
| `translations` | `add-translation` | `.xcstrings` catalogs, all locales |
| `design-system-migration` | `ds-migration` | Roll a StyleKit component out to legacy call sites |
| `component-audit` | `component-audit` | DS spike reports |
| commit message | hub `commit-message` | The repo's `commit-description` uses a different format than `AGENTS.md` |
| PR description | hub `speckit-finish` | The repo's `pr-summary-creator` fills the same template |

## Localization

- Catalogs: `Empower/Localized/<Module>.xcstrings`; Info.plist strings in `Empower/<locale>.lproj/InfoPlist.strings`.
- Locales: `en`, `es`, `fr`, `nl-NL`, `pt` (content is pt-BR), `de-DE`, `it-IT`, `nb-NO`.
- Use the `add-translation` skill; protected terms (Hazard Assistant, Toolbox Talk, QuickCheck, Empower, ISNetworld, ISN) are never translated.

## Feature flags

Four files change together (`feature-flag` skill):
`Empower/Shared/Environment/FeatureFlags.swift`, `Empower/Firebase/remote_config_defaults_internal.plist`, `Empower/Firebase/remote_config_defaults_prod.plist`, `EmpowerTests/Unit Tests/Shared/Environment/FeatureFlagsTests.swift`.
Out of band: the key must also be created in the Firebase Remote Config console for each environment.

## Commit messages

From `AGENTS.md`: `<type>: <description>`; types `feat`, `fix`, `chore`, `docs`, `style`, `refactor`, `perf`, `test`, `ci`; subject ≤ 50 characters (hard limit 72), imperative, capitalised, no trailing period; body wrapped at 72 explaining why; `feat!:` for breaking changes; `Closes #ADO-<id>` when a work item is known.

## Agent protocol

- `AGENTS.md` pre-work: check `git status --porcelain` before editing; never assume `main`.
- Log non-trivial decisions to `.ai-logs/<task-slug>-YYYY-MM-DD.md` (gitignored; write via shell redirection only; continue an existing log, add a `## Handoff` heading when taking over).
- Append a completion summary: files changed, checks run, follow-ups, stash to reapply.

## Smoke-test recipes

- **No-code levers (Batch A):** Mockoon — shake the simulator → Dev Menu → API Environment → Remote Mock → "Use localhost URL" (Mockoon on `localhost:3000`); levers per the Mockoon profile. Dev Menu feature-flag toggles (`Empower/Dev Sandbox/`). Airplane mode or Network Link Conditioner plus a cold start. Permissions in iOS Settings.
- **Code recipes (Batches B+):** empty list → stub the one `+Requests` method to return `[]`; failure + retry → throw `ServiceError.internalServerError(method:path:info:)` on the first call only; specific data shape → return a hand-built model, reusing an existing fixture; flag override when the Dev Menu is unreachable → `Config.updateFeatureFlags(with:)`; expired session → force a 401 from one request.
- **Marker:** every temporary line ends with `// SMOKE-TEST-SETUP`. Leftover check: `rg -n "SMOKE-TEST-SETUP" Empower StyleKit`.
- **Pitfalls:** cached screens (Home, Training, Documents) need a cold start; arm a stub on the target screen, not at launch.

## Out-of-code checklist

| Changed path | Action outside the code |
|---|---|
| `FeatureFlags.swift`, `remote_config_defaults_*.plist` | Create/align the key in the Firebase Remote Config console per environment |
| `azure-pipelines.yml` | Pipeline run to confirm (the hub never edits CI) |
| `Empower/Empower.entitlements`, `AdHocExport.plist`, `AppStoreExport.plist`, Info.plist capabilities | App Store Connect capability / provisioning profile update |
| Anything needing `secrets.txt`, `Keys.swift`, MSAL app registration | Update secrets out of band (never committed); regenerate `Keys.swift` |
| New or changed endpoints under `Empower/Networking/Services/` | Matching Mockoon route → a Mockoon work item (`/speckit-specify` on it) |

## Open questions

- **Known exception (SSL pinning).** Constitution v2.0.1 principle VIII still requires SSL pinning on isnetworld.com; `AGENTS.md` forbids pinning (security decision MOB-I-01) and the code has none. Although the constitution otherwise wins, this one rule follows `AGENTS.md` (quality gate 11) until the iOS tech lead amends VIII. Decided by Wagner Duarte in chat, 2026-11-30.
- The repo's `commit-description` skill uses `<type>(<scope>): <subject>` without `perf`/`ci`; `AGENTS.md` uses `<type>: <description>`. `AGENTS.md` wins.
- The `xcodebuild test` command above comes from the hub's former review command and has not been confirmed by the iOS team.
