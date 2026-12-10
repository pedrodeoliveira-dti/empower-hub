# Tasks: 406949 Android: Empower edge-to-edge actions - Google Play vitals

**Approval Status**: Pending
**Approved By**: N/A
**Approved At**: N/A
**Approval Notes**: 

Source: `plan.md` (Approved 2026-11-16, Option A). Android only; iOS and Mockoon have no tasks.
Paths are relative to `MyIsn.Android/`. 🔒 = ask the user before running (Gradle build, lint, tests or lockfile regeneration).

## MyIsn.Android

### Setup and baseline (evidence before change)

- [ ] **T1** Create branch `feature/406949-edge-to-edge-play-vitals` from an up-to-date `master`.
- [ ] **T2** **Baseline proof (the test-first step for criterion 1).**
  - On `master`, debug build, API 35 and API 36 emulators: set method breakpoints on `android.view.Window#setStatusBarColor`, `#setNavigationBarColor` and `#getNavigationBarColor`.
  - Open the TakePhoto, SelectFolder and TrainingConsent bottom sheets.
  - Record the hits and the Material caller in `specs/pbis/pi16-s5/android/ADO-406949-edge-to-edge-play-vitals/pr-evidence.md` (hub).
- [ ] **T3** **Baseline screenshots** (same devices, plus API 30 and 34; 3-button and gesture navigation):
  - each bottom sheet in the smoke list
  - the main shell in both `HazardAssistantFlag` variants
  - snackbar, date picker and `SimpleDialogFragment`
  - the Support screen with the keyboard open
  - the splash screen on API 30 and 34

### Dependencies

- [ ] **T4** Remove Accompanist system UI controller in `gradle/libs.versions.toml`:
  - delete line 144 (`google-accompanist-systemuicontroller`) and its `compose` bundle entry (line 262)
  - delete the `accompanist` version key (line 17) if nothing else references it
  - grep the whole repo for `accompanist` first to confirm there are no source or build-script users
- [ ] **T5** Upgrade Material Components in `gradle/libs.versions.toml:48`: `material = "1.12.0"` → `"1.14.0"`. Before editing:
  - read the 1.13.0 and 1.14.0 release notes for minimum compileSdk/AGP requirements and View-widget visual changes
  - note anything relevant in `pr-evidence.md`
- [ ] **T6** 🔒 Regenerate lockfiles per `docs/DEPENDENCY_LOCKING.md`, on top of the committed files:
  ```
  ./gradlew :app:dependencies :data:dependencies :compose:dependencies :dependencies --write-locks
  ```
  Then review the diff:
  - Accompanist is gone
  - Material is at 1.14.0
  - no unexpected androidx bumps; flag any in the PR

### Theme / resources

- [ ] **T7** In `app/src/main/res/values/styles.xml`, remove the `colorPrimaryDark` item from `AppTheme` (:7) and from `MaterialCalendarTheme` (:633). Repeat in `app/src/main/res/values-v31/styles.xml` (:6). Keep `@color/colorPrimaryDark` in `values/colors.xml`, because `res/color/all_cards_checkable_background.xml` uses it.
- [ ] **T8** Delete the unused `BottomSheetDialogInputDocumentFloating` style (`values/styles.xml:639-642`). Re-grep `app/`, `compose/` and `data/` (Kotlin and XML, including layouts) first.
- [ ] **T9** Splash attribute: remove `android:windowLightNavigationBar` from `Theme.App.Starting` (`values/styles.xml:15`). Compare the splash on API 30 and 34 against the T3 baseline. **If the nav-bar icons change, restore the attribute** and add a one-line reason to the PR.

### Presentation (Support screen)

- [ ] **T10** Determine whether the bottom navigation is visible on the Support destination. Check the ScreenWrapper effects or the `ShowBottomNav` argument in `main_nav_graph.xml`. This decides the inset setup in T11, per `.claude/rules/compose-screen.md` "Scaffold insets".
- [ ] **T11** Change `app/src/main/java/com/isn/empower/ui/settings/support/SupportScreen.kt`:
  - Remove the `DisposableEffect` that toggles `SOFT_INPUT_ADJUST_RESIZE` (:75-83) and any imports it leaves unused (`WindowManager`, `LocalActivity`).
  - Content `Column` (:128-133): add `.imePadding()` after `.consumeWindowInsets(paddingValues)`, and add `clearFocusAndHideKeyboardOnTap()`.
  - Wrap the `FooterWithPrimaryButton` `bottomBar` in `AnimatedVisibility(visible = !rememberIsKeyboardVisible())`.
  - Make the footer/`contentWindowInsets` setup match the T10 result: add `navigationBarsPadding()` on the footer if the bottom nav is hidden.
  - Check that the last text field uses `ImeAction.Done`.

### Validation

- [ ] **T12** 🔒 `./gradlew ktlintCheck detekt`
- [ ] **T13** 🔒 `./gradlew test`, including `SupportViewModelTest`. Kover coverage must not drop. No new `:app`/`:data` branches are expected, so no new unit tests.
- [ ] **T14** 🔒 Build verification: `./gradlew assembleInternalDebug`, plus one release-type variant, so R8 runs with Material 1.14.0. Confirm the exact variant names in the repo first.
- [ ] **T15** **After proof (criterion 1):** repeat the T2 breakpoint run on the branch build, API 35 and 36. The Material bottom-sheet caller must not hit. Record the result next to the T2 baseline in `pr-evidence.md`. Also attach the bytecode comparison table from `plan.md`.
- [ ] **T16** **Manual smoke matrix (criteria 2–6 and 8–10):**
  - API 30, 34, 35 and 36; 3-button and gesture navigation; system dark mode ON on at least API 36
  - all bottom sheets, at least the 6 named in the plan
  - main tabs in both `HazardAssistantFlag` variants
  - snackbar, date picker and dialogs
  - Support screen with the keyboard open, then one other form screen to confirm unchanged keyboard behavior
  - Compose sample: Home, Settings, Onboarding, QR scanner, Document viewer
  - Qualtrics survey still opens

  Capture after-screenshots matching T3 and fix any visible difference with a targeted style override only.
- [ ] **T17** Work item note (criterion 7): draft the comment for ADO 406949 recording the Qualtrics deprecated-API finding as accepted and outside our control, with the Qualtrics SDK version from `libs.versions.toml`. Posting it is a separate, explicit user action.

## Cross-cutting (hub)

- No change to `docs/cross-platform-flows.md` or `docs/api-contracts.md`: no flow or third-party contract changes.
- Out of scope here, but noted: `docs/architecture.md` lists stale toolchain versions (AGP, Kotlin, compileSdk). Fix it via `/sync-context` separately.

## Next

After tasks are approved: `/speckit.implement MyIsn.Android` → `/speckit.validate` → `/speckit.review` → `/speckit.pull-request`.
