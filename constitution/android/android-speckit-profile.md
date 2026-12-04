# Spec Kit profile — MyIsn.Android

Read by every `speckit-*` skill for work items whose stack is `android`. Format: [`speckit-specify` → Stack profile](../../.claude/skills/speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills).
Facts read from `repos/MyIsn.Android` at `origin/master` (543c9dae0, 2026-11-24) on 2026-11-27; environment prerequisites (Java runtime, Figma connector) added 2026-11-30. The repo's own documentation wins on conflict (hub constitution §4).

## Identity

| Item | Value |
|---|---|
| Repo path | `repos/MyIsn.Android` (`workspace.config.json`) |
| Default branch | `master` |
| Hosting / PR tool | GitHub `ISN-Software-Corp/MyIsn.Android` → `gh pr create --draft` |
| PR template | `.github/pull_request_template.md`: Work Item, Description, Root Cause (bugs only), Solution (bugs only), Links, Testing Steps (optional), Screenshots and Recordings, Checklist (work item linked, unit tests, coverage above 85%, NowSecure sandbox scan) |
| PR title / work-item link | `ADO-<id>: <title>`; body carries `AB#<id>` (required by the "Require Work Item" check) |
| Branch rule | Pre-commit hook accepts only `^(feature|bugfix|release|hotfix|chore)/[a-zA-Z0-9._-]+$` |
| Source roots | `app/`, `data/`, `compose/` (plus `build-logic/`) |

## Rule sources

Read in this order before planning, implementing or reviewing (paths relative to the repo):

1. `CLAUDE.md` — imports `.github/copilot-instructions.md` and `.github/instructions/git-commit-instructions.md`; lists the docs.
2. `.github/copilot-instructions.md` — Project Shape, Architecture Rules, Conventions, Testing, **Review Checklist**.
3. `.claude/rules/*.md` — path-specific rules (mirrored in `.github/instructions/`). Read the ones that match the files a task touches: `accessibility`, `bottom-sheet`, `composable`, `compose-screen`, `compose-state`, `data-persistence`, `di`, `dialog-type`, `feature-flags`, `fragment`, `lazy-lists`, `navigation-screen`, `navigation`, `networking`, `paging`, `screen-event`, `screen-wrapper`, `state-converter`, `state-management`, `testing`, `testing-mapper`, `testing-repository`, `testing-usecase`, `testing-viewmodel`, `viewmodel`.
4. `docs/BEST_PRACTICES.md` (required reading), plus `docs/KOIN_GUIDE.md`, `docs/R8_KEEP_RULES.md`, `docs/DEPENDENCY_LOCKING.md`, `docs/LOCAL_ENVIRONMENT.md`, `docs/MSAL_AUTHENTICATION_GUIDE.md` when the task touches their area.
5. UI work only: the hub's [`docs/engineering/style-guide.md`](../../docs/engineering/style-guide.md) and the design-system components in `compose/src/main/java/com/isn/empower/compose/designsystem/components/`.

There is no constitution; the Review Checklist plays that role.

## Quality gates

1. `./gradlew ktlintCheck detekt` pass.
2. Kover: `koverVerifyMain` passes (85% line, 75% branch); every new branch in `:data` and `:app` has a unit test.
3. Unit tests pass (`:app:testInternalDebugUnitTest :data:testInternalDebugUnitTest`).
4. Repository reads/mutations follow the rule: cached read → `Flow<ApiResult<T>>` via `getApiCall()`; uncached read or mutation → `suspend … : ApiResult<T>`.
5. A UseCase performs no writes, unless it combines several repositories into one `suspend` one-shot write returning `ApiResult<T>`.
6. No DTO reaches a ViewModel, StateConverter or composable; mapping happens inside `IsnApi` via `data/.../mapper/`.
7. Moshi only through `IsnMoshi`; every new `Dto`, `DomainModel` or navigation-argument class has `@JsonClass(generateAdapter = true)`; new enums use `generateAdapter = false` plus `@Json(name = ...)`.
8. No import between `:data` and `:compose`; neither depends on `:app`.
9. No new screen extends `BaseFragment`; new screens use `BaseFragmentCompose`; navigation registered in both the XML graph and Compose navigation.
10. API/user-driven lists are lazy, with a stable `key` per `items` call and `contentType` for mixed rows.
11. New user-facing text ships in the same PR in all 8 `strings.xml` locales, with escaped straight quotes.
12. No hardcoded secrets, tokens or environment URLs; sensitive data only through `data/securestore`.
13. Design-system components unchanged unless the PR is about the design system.
14. New injectable classes registered in the matching Koin module.
15. After a dependency change, Gradle lockfiles regenerated and committed (`docs/DEPENDENCY_LOCKING.md`).

## Architecture and layer order

- Modules: `:app` (Activities, Fragments, ViewModels, navigation, app DI) depends on `:data` (Repositories, UseCases, network, models) and `:compose` (composables, screens, theme). DI with Koin.
- Task order inside a user story: DTO/DomainModel (+ annotations) → mapper → `IsnService` (Retrofit) → `IsnApi` → Repository interface + `internal …Impl` (`DataModules`) → UseCase (`UseCasesModules`) → ViewModel (`AppModule`) → ScreenEvent / State / DialogType → StateConverter → Screen (`:compose`) → Fragment + ScreenWrapper → navigation (`main_nav_graph.xml` + Compose NavGraph/ScreenRoute) → analytics tag (`FirebaseHelper.kt`) → strings → tests.

## Build, lint and test

| Item | Value |
|---|---|
| **Who runs builds and tests** | **The agent.** The repo's agents and hooks run Gradle themselves; report real output only. |
| **Prerequisite** | A Java runtime for Gradle: `JAVA_HOME` set in the shell the agent uses, e.g. Android Studio's bundled JDK (`/Applications/Android Studio.app/Contents/jbr/Contents/Home`) via `~/.zshrc` or `env` in `.claude/settings.local.json`. Without it every Gradle command fails with "Unable to locate a Java Runtime": report the check as `Not run` with that reason and tell the user, never as a pass. `/validate-workspace` checks it. |
| Where | Run every command from the repo root (`cd repos/MyIsn.Android && ./gradlew …`). The commands come from `docs/BEST_PRACTICES.md`, the repo's agents and the build files; the repo's `CLAUDE.md` lists none. |
| Lint | `./gradlew ktlintCheck detekt` |
| Lint fix | `./gradlew ktlintFormat` (no post-edit hook exists; run it after edits) |
| Unit tests | `./gradlew :app:testInternalDebugUnitTest :data:testInternalDebugUnitTest` |
| Coverage gate | `./gradlew koverVerifyMain` (report: `koverHtmlReportMain`) |
| Pre-PR gate | `./gradlew ktlintCheck detekt koverVerifyMain` |
| Build | `./gradlew assembleInternalDebug` |
| Lockfiles (after a dependency change) | `./gradlew :app:dependencies :data:dependencies :compose:dependencies :dependencies --write-locks` then `./gradlew -p build-logic dependencies --write-locks` |
| One-time setup | `./scripts/git-hooks/install.sh` |
| Variants | `internalDebug` (daily), `internalRelease` (QA), `productionRelease` |

## Test policy

- JUnit 4, Mockito-Kotlin, Truth, Turbine, Robolectric, kotlinx-coroutines-test. Tests in `app/src/test` and `data/src/test`, mirroring `src/main` with a `Test` suffix.
- Names in backticks, never underscores: `` `when <condition>, [given <precondition>,] assert <expected>` ``; Arrange/Act/Assert without section comments; SUT named `sut`; mocks suffixed `Mocked`.
- **Test gate:** none. Tests are written after the code they cover, with the `add-tests` skill (diff against `master`). Not tested: Compose files, Fragments, Screens, State, DI modules, models.

## Repo skills

Invoke the repo skill instead of hand-writing the pattern.

| Task type | Skill | Notes |
|---|---|---|
| `new-screen` | `create-feature-screen` | All screen files plus DI, navigation and analytics |
| `screen-structure-edit` | — | Hand-written; follow `android-feature-patterns` and the matching `.claude/rules` |
| `api-endpoint` | `add-api-call` | `IsnService` → `IsnApi` → Repository, YAML-driven; creates tests and `{F}Mocks.kt` |
| `unit-tests` | `add-tests` | Changed testable files vs `master` |
| `test-fixtures` | — | Test mocks come from `add-api-call` |
| `feature-flag` | `feature-flag` | 9 files; for both apps use the hub's `add-cross-platform-feature-flag` |
| `figma-ui` | `figma-to-compose` | Needs the claude.ai Figma connector authorized (claude.ai → connector settings). Without it, stop and tell the user; never hand-write the layout instead |
| `translations` | — | Rule only: all 8 locales in the same PR; use Figma translations, otherwise ask; never empty entries |
| `design-system-migration` | `figma-to-compose` | "Migrating a legacy component" section |
| `component-audit` | — | |
| patterns reference | `android-feature-patterns` | Code templates per layer |
| commit message | hub `commit-message` | Rules in `.github/instructions/git-commit-instructions.md` |
| PR description | hub `speckit-finish` | The repo's `pr-summary` fills the same template |

## Localization

`values{,-de,-es,-fr,-it,-nb,-nl,-pt}/strings.xml` in both `app/src/main/res/` and `compose/src/main/res/`. Escaped straight quotes (`\"`); guillemets allowed.

## Feature flags

The `feature-flag` skill touches 9 files: `FeatureFlag.kt`, `IsnRemoteConfigFeatureFlags.kt`, `IsnRemoteConfigRepository.kt`, `FeatureFlagRepository.kt`, `app/src/main/res/xml/remote_config_defaults.xml`, `IsnRemoteConfigRepositoryImplTest.kt`, `FeatureFlagRepositoryImplTest.kt`, `app/.../ui/devoptions/FlagCategory.kt`, and a `devoptions_*` string (`translatable="false"`). Resolution: user override → local default (if local-only) → remote config; overrides only on debug/internal builds.

## Commit messages

From `.github/instructions/git-commit-instructions.md`: `<type>: <description>`, all lowercase, imperative, no trailing period; types `feat`, `fix`, `chore`, `docs`, `style`, `refactor`, `perf`, `test`, `ci`; subject ≤ 50 characters (hard limit 72); body wrapped at 72 explaining what and why.

## Agent protocol

- The repo's agents start with a pre-work protocol: confirm the branch, then continue or create `.ai-logs/<task-slug>-YYYY-MM-DD.md` (gitignored), logging decisions with timestamps; `## Handoff: <Prev> → <This> — <HH:MM>` when taking over.
- Hooks: a `SessionStart` reminder (repo-rooted sessions only); a pre-PR check on `pr-summary`; git pre-push runs the lockfile drift check and `ktlintCheck detekt`.

## Smoke-test recipes

- **No-code levers (Batch A):** Dev Options (shake the device on debug/internal builds) → Environment **MOCKING**, restart the app (skips the B2C login) with Mockoon on port 3000 (`adbReverseMockoon` runs on `assembleInternalDebug`/`installInternalDebug`, or `./gradlew adbReverseMockoon`); levers per the Mockoon profile. Flag toggles in Dev Options (Remote, ComposeNavigation, Development). Clear cache/preferences in Dev Options. Airplane mode; permissions in Android Settings.
- **Code recipes (Batches B+):** not documented by the repo; hub convention. Empty list or failure → return a fixed `ApiResult` (success with empty data, or an error) from the one `IsnApi`/`RepositoryImpl` method involved; specific data shape → build the DomainModel, reusing an existing `{F}Mocks.kt`; never touch DI or navigation for a smoke setup.
- **Marker:** every temporary line ends with `// SMOKE-TEST-SETUP`. Leftover check: `rg -n "SMOKE-TEST-SETUP" app data compose`.
- **Variant:** `internalDebug`.

## Out-of-code checklist

| Changed path | Action outside the code |
|---|---|
| `remote_config_defaults.xml`, `FeatureFlag.kt` | Create/align the key in Firebase Remote Config (see Open questions) |
| `app/src/*/google-services.json` | Firebase project change |
| `AndroidManifest.xml` permissions | Flag for release review (see Open questions) |
| `auth_config_b2c_*.json` | Azure AD B2C app registration (`docs/MSAL_AUTHENTICATION_GUIDE.md`) |
| `local.properties` keys (Radar) | Pipeline variables on CI; never committed |
| `keystore/*` | Shared out of band; never committed |
| `azure-pipelines*.yml` | Pipeline run to confirm (the hub never edits CI) |
| Dependencies (`*.gradle.kts`, version catalog) | Lockfiles regenerated and committed in the same PR |
| New or changed endpoints | Matching Mockoon route → a Mockoon work item (`/speckit-specify` on it) |

## Open questions

- `copilot-instructions.md` says "100% line and branch coverage is enforced"; the real Kover gate is 85% line / 75% branch.
- Some repo agents call `detektCheck`, which doesn't exist; the task is `detekt`.
- The repo has its own `Android-Spec-Driven-Development` agent writing to `docs/specs/` (gitignored); it overlaps with this hub's flow. Coordinate with the Android team.
- The Firebase console step for new flags and the review path for new Manifest permissions aren't documented in the repo.
- The agents' "Agent Pre-Work Protocol" reference points to a section that no longer exists in `copilot-instructions.md`.
