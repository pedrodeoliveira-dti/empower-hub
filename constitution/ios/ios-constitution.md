<!--
  SYNC IMPACT REPORT
  ==================
  Version change: 2.0.0 → 2.0.1 (PATCH — factual correction, no rule
    change)
  Amended: 2026-11-30, requested by Wagner Duarte in chat; iOS tech
    lead to confirm. StyleKit is a local Xcode subproject
    (StyleKit/StyleKit.xcodeproj, built as StyleKit.framework), not an
    SPM package; the app uses SPM only for third-party dependencies.
  Modified: VII. Design System First; Technology Stack & Constraints
    (Design System, Package Manager).
  Dependent files (Empower hub):
    ✅ constitution/ios/ios-speckit-profile.md — architecture line
  Follow-up TODOs (carried from 2.0.0):
    - Principle VIII still requires SSL pinning, which AGENTS.md
      forbids (security decision MOB-I-01). AGENTS.md wins until the
      iOS lead amends VIII.
-->
<!--
  SYNC IMPACT REPORT (2.0.0)
  ==================
  Version change: 1.0.0 → 2.0.0 (MAJOR — rules in principles II and
    III and in Branching & Commits redefined incompatibly)
  Amended: 2026-11-30, from the iOS tech lead's review. Adopted into
    the Empower hub as docs/governance/ios/constitution.md (it was a
    local, untracked .specify/memory/constitution.md before).
  Modified principles:
    - II. Screen File Convention: `+Requests` only when the screen
      calls a service, `+Alerts` only when it displays an alert;
      neither is created empty (matches AGENTS.md). Quality gate 4
      and Hard Constraint 9 follow.
    - III. Networking Layer Discipline: schemas conform to `DTO`
      (`SendableCodable & Hashable`), not `SendableCodable` alone.
    - VII. Design System First: supported languages updated to the
      eight locales the app ships.
  Modified sections:
    - Branching & Commits: branch types are `feature`, `bugfix`,
      `spike` only; commit types (from AGENTS.md) listed separately.
  Added / removed principles: none
  Dependent files (Empower hub):
    ✅ docs/governance/ios/speckit-profile.md — rule source, gates,
       open questions
    ✅ .claude/skills/speckit-* and ios-expert — check principles and
       Hard Constraints through the stack-profile contract
  Follow-up TODOs:
    - Principle VIII still requires SSL pinning, which AGENTS.md
      forbids (security decision MOB-I-01). AGENTS.md wins until the
      iOS lead amends VIII.
-->

# MyIsn iOS Constitution

## Core Principles

### I. MVVM with Centralized Navigation

All features MUST follow Model-View-ViewModel architecture with
centralized route-based navigation.

- ViewModels are `@MainActor class: ObservableObject` with
  `@Published` state properties.
- Views observe ViewModels via `@StateObject` or `@ObservedObject`.
- Push-navigated screens MUST be registered in both `AppRoute.swift`
  (enum case) and `AppRouteViewBuilder.swift` (view builder case).
- Sheet-presented screens do NOT require route registration.
- Navigation operations MUST go through `NavigationState` methods:
  `push()`, `pop()`, `popToRoot()`, `contains()`.
- Ad-hoc navigation patterns (inline NavigationLink destinations,
  manual path manipulation) are FORBIDDEN.
- App-level state transitions use `AppState.rootFlow`
  (`.launch` / `.tabBar`).

**Rationale**: Centralizing navigation prevents orphaned routes,
enables deep-link resolution from a single source of truth, and
keeps Views stateless regarding navigation logic.

### II. Screen File Convention (NON-NEGOTIABLE)

Every screen lives in `Empower/Screens/<Feature>/` as this set of
files:

1. `{Name}ViewModel.swift` — main ViewModel with DI via AppSession.
2. `{Name}ViewModel+Requests.swift` — async networking methods.
   MUST exist when the screen calls a service; never created empty.
3. `{Name}ViewModel+Alerts.swift` — alert-producing methods mapping
   errors to `AlertType` cases. MUST exist only when the screen
   actually displays an alert; never created empty.
4. `Views/{Name}View.swift` — SwiftUI view.
5. Optional extensions: `+Navigations.swift`, `+Connections.swift`.

- Dependency injection MUST use constructor injection via
  `AppSession` (the @MainActor service container).
- Alert methods MUST map `ServiceError` cases to `AlertType` enum
  values with retry closures where applicable.
- Connectivity observation via `ReachabilityMonitor` MUST expose
  `@Published var isOffline: Bool` for conditional UI.

**Rationale**: Consistent file structure enables skill-based code
generation, simplifies onboarding, and ensures separation of
concerns at the file level.

### III. Networking Layer Discipline

All network communication MUST flow through the established
service architecture.

- Services live under `Empower/Networking/Services/<Feature>/`.
- Services receive `apiClient: ApiClient` + `appStorage:
  ApplicationStorage` via constructor injection.
- `ApiClient` protocol: single method
  `func call<R>(_ request: ApiRequest<R>) async throws`.
- Endpoints MUST be defined as enum cases in `Endpoint.swift`.
- Schemas (response and request models) MUST conform to `DTO`
  (`SendableCodable & Hashable`, declared in
  `Networking/Core/MessageResponse.swift`), not `SendableCodable`
  alone.
- Responses are wrapped in `MessageResponse<T>`.
- Errors MUST use `ServiceError` enum (80+ domain-specific cases).
- Paginated endpoints MUST extend `PaginatedAPIBackendService<T>`.
- Token management via `RequestTokenProvider` (MSAL/Azure AD);
  401 responses trigger automatic logout.
- Caching uses dual-layer `CacheManager<T>` (memory + encrypted
  disk), cleared on logout.
- New services MUST be generated from OpenAPI/Swagger YAML via the
  `service` skill — hand-writing networking boilerplate is FORBIDDEN.

**Rationale**: The layered networking stack provides automatic
token refresh, caching, error normalization, and crash reporting.
Bypassing it creates inconsistent error handling and security gaps.

### IV. Swift Testing Only (NON-NEGOTIABLE)

All new tests MUST use the Swift Testing framework with
struct-based `@Suite`.

- Test location: `EmpowerTests/Unit Tests/` mirroring source
  structure.
- Pattern: `makeSUT()` factory returning configured ViewModel with
  injected spies.
- Style: Flat Arrange/Act/Assert. NO shared helper functions.
  NO `verify…()` abstractions. Each test spells out setup inline.
- Parameterized tests via `@Test(arguments: [...])` for grouped
  behaviors.
- Tags: Feature tags (`.connections`, `.training`) + Layer tags
  (`.viewModel`, `.service`) + Behavior tags (`.requests`,
  `.cache`, `.connectivity`).
- Service spies: subclass real service, override methods, check
  `forcedError` property, return stubbed data.
- Test file split: main file (state, lifecycle) + `+Requests.swift`
  (async networking methods).
- All test suites MUST run `@MainActor`.
- Adding XCTest files or mixing XCTest with Swift Testing in one
  file is FORBIDDEN.

**Rationale**: Swift Testing's struct-based suites with
parameterization provide clearer test output, better parallelism,
and eliminates the overhead of class-based lifecycle. Flat AAA
ensures each test is self-documenting without indirection.

### V. Fixture-Driven Test Data

Test data MUST use the fixture extension pattern — never inline
arbitrary literals in tests.

- Extensions on model types: `static func fixture(...)` with
  parameterized factory + `static var fixture` array shorthand.
- Default values MUST be realistic (company names, UUIDs, ISO
  8601 dates).
- Nested types MUST provide their own `.fixture` / `.fixture()`.
- All fixture code MUST be guarded by `#if !APPSTORE`.
- Shared fixtures: `Empower/Networking/Doubles/Fixtures/`.
- Test-only fixtures: `EmpowerTests/Doubles/Fixtures/`.

**Rationale**: Parameterized fixtures ensure tests only specify
the properties relevant to their assertion, reducing noise and
making test intent obvious.

### VI. Feature Flag Protocol

New feature flags MUST be registered across all required files
in a single atomic operation.

- `FeatureFlags.swift` — add `Feature` enum case (camelCase)
  with snake_case rawValue + computed `name` property.
- `remote_config_defaults_internal.plist` — insert at correct
  alphabetical position.
- `remote_config_defaults_prod.plist` — same position.
- `FeatureFlagsTests` — add test case.
- Use the `feature-flag` skill for this workflow.

**Rationale**: Partial registration causes runtime crashes or
flags that silently default to wrong values. The 4-file protocol
ensures consistency across environments.

### VII. Design System First

All UI MUST use StyleKit tokens — hardcoded colors, fonts, or
spacing values are FORBIDDEN.

- `StyleKit` is a local Xcode subproject
  (`StyleKit/StyleKit.xcodeproj`, built as `StyleKit.framework`):
  colors in xcassets, custom fonts, button styles, shadow styles,
  utilities.
- Registered in `AppDelegate` on launch via
  `StyleKit.initialize()`.
- Localized strings referenced as `Text(.General.someKey)` or
  `String(localized: .Training.otherKey)`.
- Supported languages: English (source), Spanish, French,
  Portuguese (pt-BR content), Dutch, German, Italian, Norwegian
  Bokmål (`en`, `es`, `fr`, `pt`, `nl-NL`, `de-DE`, `it-IT`,
  `nb-NO`).
- English (US) locale MUST be used for unit test execution.

**Rationale**: A single design token source ensures visual
consistency, enables theme changes without code-level edits,
and prevents palette drift across features.

### VIII. Security & Secrets Hygiene

Secrets and authentication MUST follow the established security
protocol without exception.

- `secrets.txt` → `Keys.swift` generated via
  `python3 build.py ios secrets.txt Empower/Keys.swift`.
- Neither `secrets.txt` nor `Keys.swift` may EVER be committed.
- SSL pinning on isnetworld.com (SHA-256 public key digest of
  intermediate certificate).
- Authentication via MSAL (Azure AD); tokens refreshed
  automatically by `RequestTokenProvider`.
- Sensitive data stored in Keychain only.
- Cached data uses file protection level `.complete`.
- No hardcoded API keys, tokens, or credentials in source code.

**Rationale**: ISNetworld handles workforce safety compliance
data. A single leaked credential could expose thousands of
worker records across contractor companies.

### IX. Skill-Driven Automation (NON-NEGOTIABLE)

For tasks covered by project skills, the skill MUST be used —
manual implementation of patterns the skill encodes is FORBIDDEN.

| Skill | Scope |
|---|---|
| `screen` | Scaffold or structurally edit screens |
| `service` | Generate/update networking services from YAML |
| `fixture` | Create or update test fixtures |
| `feature-flag` | Register flags across all 4 files |
| `unit-test` | Generate ViewModel unit tests |

- Skills encode verified conventions that are error-prone to
  replicate manually.
- When a skill's output needs modification, modify the output —
  do not rewrite from scratch without the skill.

**Rationale**: Skills are the encoded institutional knowledge of
the project. Bypassing them introduces subtle convention drift
that compounds over time.

### X. Simplicity & No Over-Engineering

Code MUST be the simplest possible solution that satisfies the
requirement.

- No features, refactors, or "improvements" beyond what is
  directly requested.
- No unnecessary abstractions for one-time operations.
- No shared test helpers or utility extractors.
- No error handling for scenarios that cannot happen.
- Validate only at system boundaries (API inputs, user input).
- YAGNI: if it is not needed today, it MUST NOT be built today.

**Rationale**: Every abstraction layer is a maintenance cost.
The app has 150+ screens — unnecessary complexity at this scale
compounds into unmanageable cognitive load.

## Technology Stack & Constraints

- **Platform**: iOS 17+ (Xcode 26)
- **Language**: Swift (latest stable)
- **UI Framework**: SwiftUI (UIKit only via UIViewRepresentable)
- **Concurrency**: Swift structured concurrency (async/await,
  TaskGroup, actors)
- **Architecture**: MVVM + centralized NavigationState
- **Auth**: MSAL (Azure AD) via RequestTokenProvider
- **Analytics**: Firebase (static `Analytics` methods, properties
  via `AnalyticsProperties`)
- **Feature Flags**: Firebase Remote Config
- **Networking**: Custom `ApiClient` protocol → `APIBackendService`
- **Caching**: `CacheManager<T>` (MemoryStorage + DiskStorage)
- **Design System**: StyleKit (local Xcode subproject,
  `StyleKit.framework`)
- **Linting**: SwiftLint (line length 240, force_unwrapping
  enabled, file_name enforced, modifier_order enforced)
- **Testing**: Swift Testing (struct @Suite, parameterized,
  @MainActor)
- **CI**: Azure Pipelines (`azure-pipelines.yml`)
- **Package Manager**: Xcode project (xcodeproj) with SPM for
  third-party dependencies; StyleKit is a local subproject
- **Simulator**: iPhone 17 / iOS 26, English (US)

## Development Workflow & Quality Gates

### Branching & Commits

- Default branch: `master` (NOT `main`).
- Branch naming: `<type>/ADO-<task-number>-<short-title>` or
  `<type>/<short-title>` when no work item exists.
- Branch types: `feature`, `bugfix`, `spike` — no others.
- Commit format: `<type>: <description>` — imperative mood,
  subject ≤ 50 chars.
- Commit types (from `AGENTS.md`): `feat`, `fix`, `chore`, `docs`,
  `style`, `refactor`, `perf`, `test`, `ci`.
- Breaking changes: `feat!:` prefix.

### Quality Gates (MUST pass before merge)

1. **SwiftLint**: Zero violations on new/modified code.
2. **Unit Tests**: All existing + new tests pass under English
   (US) locale on iPhone 17 simulator.
3. **Build**: Clean build with no warnings treated as errors.
4. **Screen Convention**: ViewModel and View files present for any
   new screen; +Requests when it calls a service, +Alerts when it
   displays an alert; no empty files.
5. **Navigation Registration**: Push-navigated screens appear in
   both `AppRoute.swift` and `AppRouteViewBuilder.swift`.
6. **Feature Flag Completeness**: If a flag was added, all 4
   files updated.
7. **No Secrets**: `secrets.txt` and `Keys.swift` absent from
   staged changes.

### Agent Pre-Work Protocol

- Check `git status --porcelain` before branching.
- Stash dirty worktree with descriptive message if needed.
- Create/append to `.ai-logs/<task-slug>-YYYY-MM-DD.md` for
  non-trivial decisions.
- `.ai-logs/` is gitignored — write via shell redirection only.

## Hard Constraints

These are absolute prohibitions. Violating any of these MUST
block a merge:

1. NEVER add XCTest files or mix XCTest with Swift Testing.
2. NEVER create shared test helpers or `verify` utility functions.
3. NEVER hand-roll navigation — route through
   NavigationState/AppRoute.
4. NEVER commit `secrets.txt` or `Keys.swift`.
5. NEVER bypass skills for tasks they cover.
6. NEVER add UIKit views directly — use UIViewRepresentable.
7. NEVER use `main` as branch name — the default is `master`.
8. NEVER merge code that fails SwiftLint.
9. NEVER omit `+Requests.swift` from a ViewModel that calls a
   service, or `+Alerts.swift` from one whose screen displays an
   alert — and never create either file empty.
10. NEVER ship fixture code without `#if !APPSTORE` guard.

## Governance

This constitution is the supreme authority for architectural
and process decisions in the MyIsn iOS codebase.

- **Supremacy**: When in conflict with ad-hoc practices,
  documentation, or verbal agreements, this constitution
  prevails.
- **Amendments**: Any change to this document MUST include a
  version bump, updated `Last Amended` date, and a Sync Impact
  Report prepended as an HTML comment.
- **Versioning**: Semantic versioning — MAJOR for
  principle removals/redefinitions, MINOR for additions/
  expansions, PATCH for clarifications.
- **Compliance Review**: All PRs and agent-generated code MUST
  be verified against Hard Constraints before approval.
- **Runtime Guidance**: Use `AGENTS.md` for agent-specific
  runtime instructions. Use `.github/skills/` for automated
  workflows.
- **Dispute Resolution**: If a principle creates genuine
  friction for a specific case, document the exception in the
  PR description with explicit justification. The exception
  does NOT modify the constitution.

**Version**: 2.0.1 | **Ratified**: 2026-05-27 | **Last Amended**: 2026-11-30
