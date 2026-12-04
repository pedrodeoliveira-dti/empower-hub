# Plan: 406949 Android: Empower edge-to-edge actions - Google Play vitals

**Approval Status**: Approved
**Approved By**: pedrodeoliveira-dti
**Approved At**: 2026-11-16
**Approval Notes**: Option A approved: Material 1.12.0 → 1.14.0, AppTheme parent unchanged. Spec updated to match.

## Cross-Platform Summary

This is an Android-only change; iOS and Mockoon are not affected (see spec Scope).

The plan's first step was to check whether a theme change removes Material's deprecated calls (spec Open Question 1). **It does not.** Decompiling the Material Components bottom-sheet dialog (bytecode inspected 2026-11-16) shows:

| Material version | `BottomSheetDialog.onCreate` | `onAttachedToWindow` |
|---|---|---|
| 1.12.0 (current) | `Window.setStatusBarColor(0)` on every API ≥ 21, whatever the theme | `Window.getNavigationBarColor()`, only when the theme sets `enableEdgeToEdge`. So an edge-to-edge theme *adds* a flagged call. |
| 1.13.0 | Same direct `setStatusBarColor` call | Same direct `getNavigationBarColor` call |
| **1.14.0** (latest stable) | Calls `EdgeToEdgeUtils.setStatusBarColor`, which **skips the call when `SDK_INT >= 35`** | Calls `EdgeToEdgeUtils.getNavigationBarColor`, also skipped on API ≥ 35 |

So the fix for the bottom-sheet finding is **upgrading Material Components from 1.12.0 to 1.14.0**. No `AppTheme` parent change is needed. The 1.14.0 POM requires core 1.16.0, activity 1.8.0 and appcompat 1.7.0. The app already uses those versions or newer (core-ktx 1.16.0, activity 1.10.1, appcompat 1.7.1), and compileSdk is 37, so the upgrade shouldn't force any other dependency bumps.

**⚠ Decision needed at this gate.** During clarification, you chose a Material 3 **Light** `AppTheme`, on the PBI's premise that a theme change fixes the finding. That premise turned out to be false. Changing the base theme would also restyle every View-based Material widget: the bottom navigation, snackbar, date picker, `AlertDialog`s, text input layouts and bottom-sheet container. That adds regression risk and does nothing for the Play finding. **Recommendation: Option A.**

- **Option A (recommended):** upgrade Material to 1.14.0 and keep the `AppTheme` parent (`Theme.MaterialComponents.Light.NoActionBar`) as it is. The theme files only lose obsolete attributes. Approving A also approves a small spec update: Summary and acceptance criterion 1 wording, and Open Question 1 resolved.
- **Option B:** Option A plus switching `AppTheme` to a Material 3 Light parent, as clarified earlier. That roughly doubles the visual smoke surface, and every View widget may need style overrides to keep its current look.

The rest of this plan assumes **Option A**. The clarified add-ons are unchanged:
- remove accompanist
- fix the Support screen keyboard handling
- remove obsolete theme attributes and the unused style

## Per-Repo Plan

### MyIsn.Android Plan

Branch: `feature/406949-edge-to-edge-play-vitals`, from `master`.

**Affected code areas:**

- `gradle/libs.versions.toml`
  - line 48: `material = "1.12.0"` → `"1.14.0"`
  - remove line 144 (`google-accompanist-systemuicontroller`) and its entry in the `compose` bundle (line 262)
  - if `accompanist` (line 17) has no remaining users, remove that version key too
- Gradle lockfiles: `app/gradle.lockfile` and `compose/gradle.lockfile`, plus any other module's lockfile the regeneration changes. Regenerate per `docs/DEPENDENCY_LOCKING.md`:
  ```
  ./gradlew :app:dependencies :data:dependencies :compose:dependencies :dependencies --write-locks
  ```
  Regenerate on top of the committed files and never delete them. **Running this needs your OK first**, per your standing rule.
- `app/src/main/res/values/styles.xml`
  - `AppTheme`: drop `colorPrimaryDark` (:7). This attribute only drove the pre-Lollipop status-bar color; the `@color/colorPrimaryDark` color itself stays, because `res/color/all_cards_checkable_background.xml` uses it.
  - `MaterialCalendarTheme`: drop `colorPrimaryDark` (:633).
  - `Theme.App.Starting`: drop `android:windowLightNavigationBar` (:15), but only if the splash screen still shows dark nav-bar icons on API 30 and 34 without it. If it changes the splash, keep the attribute and note why in the PR.
  - Delete the unused `BottomSheetDialogInputDocumentFloating` style (:639-642). It's unreferenced in `app/src` and `compose/src`; re-grep including layouts before deleting.
- `app/src/main/res/values-v31/styles.xml:6`: drop `colorPrimaryDark`.
- `app/src/main/java/com/isn/empower/ui/settings/support/SupportScreen.kt`
  - Remove the `DisposableEffect` that switches the window to `SOFT_INPUT_ADJUST_RESIZE` (:75-83), along with its now-unused imports (`WindowManager`, and `LocalActivity` if unused).
  - Handle the keyboard per `.claude/rules/compose-screen.md` "Keyboard (IME)":
    - `imePadding()` on the content after `consumeWindowInsets(paddingValues)` (:130-132)
    - hide the `FooterWithPrimaryButton` `bottomBar` while `rememberIsKeyboardVisible()` is true
    - `clearFocusAndHideKeyboardOnTap()` on the content container
    - check that the last text field uses `ImeAction.Done`
  - Confirm whether the bottom navigation is visible on this destination, which decides whether `contentWindowInsets = WindowInsets(0,0,0,0)` stays. If the nav is hidden, the footer needs `navigationBarsPadding()`.
- **Not touched:**
  - the `AppTheme` parent (Option A)
  - `BaseBottomSheetDialogFragmentCompose` and its 18 subclasses (they get the fix through the library)
  - `MainActivity` / `TrainingLauncherActivity` edge-to-edge setup
  - Compose screens other than Support
  - CI/CD and signing

**Data & API layer:**
- No changes to requests or models, Koin modules, or environment config.

**Presentation & UI:**
- No intended visual change.
- Watch for widgets that may look different after the Material upgrade: `BottomNavigationView` (`activity_main.xml:49-63`), `Snackbar` (`Widget.SnackBar`), `MaterialDatePicker` (`MaterialCalendarTheme`), the bottom-sheet container and drag handle, `SimpleDialogFragment`'s `AlertDialog`, and `TextInputLayout` (`AddDocumentInputEditTextLayout`).
- Any visible difference gets fixed with a targeted style override, not a theme rewrite.

**Test plan:**
- **Unit:** none expected. No new branches are added in `:app` or `:data`, since the Support screen change removes code and adds only modifiers. Run the existing `SupportViewModelTest` and the full `./gradlew test`, ktlint and detekt, each **after asking you**.
- **Proof for criterion 1** (local evidence, per clarification):
  1. Attach the bytecode table above to `pr-evidence.md`. It shows the library source path for 1.12.0 vs 1.14.0.
  2. On an API 35 and an API 36 emulator, debug build: put a method breakpoint on `android.view.Window#setStatusBarColor`, `#setNavigationBarColor` and `#getNavigationBarColor`, then open three bottom sheets: TakePhoto, SelectFolder and TrainingConsent. The breakpoint must not hit, or any hit must have a non-Material caller, which gets recorded.
  3. Repeat once on `master` to show it *does* hit before the change.
- **Manual smoke** (spec criteria 2–10):
  - API 30, 34, 35 and 36; 3-button and gesture navigation; system dark mode ON on at least API 36
  - all bottom sheets, at least the 6 listed in the impact analysis
  - main tabs with bottom nav, in both `HazardAssistantFlag` variants
  - snackbar, date picker and dialogs
  - Support screen with the keyboard open and after leaving it, plus one other form screen to confirm unchanged keyboard behavior
  - splash screen on API 30 and 34
  - Compose sample: Home, Settings, Onboarding, QR scanner, Document viewer
  - Qualtrics survey, to confirm it still opens
- **Before/after screenshots** for each bottom sheet and the main shell, stored as PR evidence.

## Third-Party Contract Changes

None. No provider in `docs/api-contracts.md` changes, and Mockoon needs no update. The only change is the Material Components library version (1.12.0 → 1.14.0) and dropping the unused Accompanist system UI controller. The Qualtrics call site stays (spec criterion 7): record its current SDK version from `libs.versions.toml` on the work item.

## Observability Plan

None. No new logs or analytics events, and no PII.

## Implementation Order

Android only, done as one PR in small commits, so a Material-related regression can be bisected.

1. **Accompanist removal:** catalog entry and bundle, then regenerate lockfiles. Lowest risk, with no runtime use.
2. **Material 1.12.0 → 1.14.0:** catalog version and lockfiles. Then run the breakpoint proof and the bottom-sheet and widget smoke.
3. **Theme clean-up:** `colorPrimaryDark` items, the unused style, and the conditional splash attribute.
4. **Support screen keyboard handling.**
5. **Full manual smoke matrix and evidence**, then `/speckit.validate` and `/speckit.review`.

## Risks

- **Play's check may be static.** If Play scans bytecode rather than runtime calls, it may still list the guarded calls inside `EdgeToEdgeUtils`, because the call instructions remain in Material 1.14.0, just unreachable on API ≥ 35. This can only be confirmed after a release reaches Play vitals, which the spec already says is a post-release follow-up. If it stays flagged, it's library-internal like Qualtrics.
- **Material 1.14.0 may change View widget visuals.** It skips 1.13, so release notes for both versions must be read during implementation. Mitigation: before/after screenshots and targeted style overrides.
- **Material minimum compileSdk / AGP requirements.** The app's compileSdk 37 and AGP 9.1.1 should satisfy them. Confirm against the release notes before upgrading.
- **Splash nav-bar icons** on API 30-34 if `windowLightNavigationBar` is dropped. This is handled by the conditional removal above.
- **Support screen** keyboard and footer behavior regresses. Mitigation: follow the documented IME pattern and test with the keyboard open.
- **Option B, if chosen,** greatly widens the regression surface. See the decision above.
