# PBI 406949: Android: Empower edge-to-edge actions - Google Play vitals

**Azure DevOps**: https://dev.azure.com/isnsoftware/ISN/_workitems/edit/406949
**Status**: Draft
**Type / Tags**: Mobile Engineering PBI · Android; Dev Testable; DTI; PI16; Tech Debt
**Sprint**: PI16 S5 (Nov 17 - Dec 2)
**Parent**: 395018 · **Child tasks**: 406946 (Development), 406947 (Code Review) · **Related**: 406834 (DEX optimization, Play vitals)
**Branch**: `feature/406949-edge-to-edge-play-vitals` (MyIsn.Android, from `master`)

## Scope

| Repo | Impact | Why |
|---|---|---|
| MyIsn.Android | Required | Target of both Google Play vitals findings. |
| MyIsn.iOS | No impact | Android/Play-only platform requirement; iOS already lays out with SwiftUI safe areas. |
| Mockoon | No impact | No API, route, or payload change. |

## Summary

Google Play Console vitals reports two edge-to-edge findings for the Empower Android app:

1. **"Edge-to-edge may not display for all users"**: largely already handled. The app targets SDK 36 and both activities (`MainActivity`, `TrainingLauncherActivity`) already enable edge-to-edge.
2. **"Your app uses deprecated APIs"** (`setStatusBarColor` / `getStatusBarColor` / `setNavigationBarColor`). The two call sites Play reports are both inside libraries, not first-party code:
   - Material Components' bottom-sheet dialog (`com.google.android.material.bottomsheet.a.onCreate`). Per the PBI, it falls back to the deprecated APIs because the app theme (`AppTheme`, a Material 2 theme) is not recognized as edge-to-edge-aware.
   - The Qualtrics SDK (`com.qualtrics.digital.ui.EdgeToEdge.enableWhenSupportedFor`). We can't fix this from our side.

This PBI removes the bottom-sheet call site by upgrading Material Components to a version that skips the deprecated calls on Android 15 and later. The PBI originally assumed a theme change would do this. A library check during planning showed it doesn't, so the app theme's base stays unchanged and the app stays light-only. It then verifies that the screens the theme drives still look right, and records the Qualtrics finding as accepted.

Three small related clean-ups were added during clarification (2026-11-16):
- remove an unused, deprecated system-bar library
- replace the deprecated keyboard-resize mode on the Support screen
- remove obsolete theme attributes and an unused bottom-sheet style

## User Story / Problem Statement

As the Empower Android team, we want the app to stop triggering Google Play's deprecated edge-to-edge API warning from code we control. Then our Play vitals stay clean, and the app keeps displaying correctly on current and future Android versions, where edge-to-edge is mandatory.

Users should see **no visible change**. Content must never be hidden under the status bar, navigation bar, or display cutout. System-bar icons must stay legible.

## Acceptance Criteria

1. **Given** the change is in place and the device runs Android 15 or later, **when** any bottom sheet in the app is opened, **then** the app no longer calls the deprecated status/navigation-bar color APIs on its behalf. Proof for the PR is local evidence: the relevant library source path, plus a debugger or log capture showing the deprecated call is not reached when a bottom sheet opens. Confirming on Play Console vitals happens after release and does not block this PBI.
2. **Given** a bottom sheet is opened from any screen, **when** it is shown with 3-button navigation and with gesture navigation, **then** its content and buttons are fully visible, nothing sits under the status or navigation bar, and the system-bar icons remain legible against the background.
3. **Given** a bottom sheet with a text field is opened, **when** the keyboard appears, **then** the focused field and its action buttons stay visible above the keyboard.
4. **Given** the main app shell (bottom navigation bar and the screens hosted in it), **when** the user moves between the main tabs, **then** the bottom navigation bar, top bars and screen content look the same as before the change: same colors, no content clipped under system bars, and no extra or missing gap above the navigation bar.
5. **Given** the theme change, **when** the existing Compose screens are opened (sample: Home, Settings, Onboarding, QR scanner, Document viewer), **then** their colors, typography, dialogs, snackbars and date pickers look unchanged. The theme change has no side effects on them.
6. **Given** the device is in system dark mode, **when** the app is used, **then** it looks the same as today. The theme change does not introduce dark styling or illegible system-bar icons.
7. **Given** the Qualtrics deprecated-API finding, **when** this PBI is closed, **then** that finding is documented on the work item as accepted and outside our control, with the Qualtrics SDK version noted.
8. **Given** the change, **when** it is verified on Android 11 (API 30, minimum supported), Android 14 (API 34), Android 15 (API 35) and Android 16 (API 36), **then** criteria 2–6 and 9–10 hold on each.
9. **Given** the Support screen, **when** the user focuses a text field and the keyboard opens, **then** the field and the send/submit action stay visible above the keyboard. **When** the user leaves the screen, other screens' keyboard behavior is unchanged.
10. **Given** the app's dependency list and theme files, **when** the change is reviewed, **then** they contain no unused, deprecated system-bar library and no theme attributes or styles that are obsolete or unused. Removing them causes no visible change (verified under criteria 4–6).

## Third-Party Contract Impact

None. No provider in `docs/api-contracts.md` changes, and Mockoon needs no update. The only third-party angle is SDK internals:
- **Material Components (1.12.0):** the call site this PBI removes. An upgrade is allowed in this PBI only if the plan's library-source check shows the theme change alone doesn't stop the fallback. Widgets that may look different after an upgrade are covered by criteria 4–5: bottom navigation, snackbar, date picker and bottom sheets.
- **Qualtrics:** accepted. It changes only if a later SDK version fixes it, which is a separate PBI.

## Cross-Platform Consistency Notes

None. This is an Android platform compliance item with no user-visible behavior to mirror on iOS.

## Out of Scope

- iOS and Mockoon.
- A full Material 2 → Material 3 migration of the app's View-based styles. Only what is needed to stop the bottom-sheet fallback is in scope.
- A screen-by-screen inset regression of all Compose screens. Those already handle insets themselves; criterion 5 is a sample check only.
- Fixing the Qualtrics SDK call site.
- Introducing a dark theme. The app stays light-only, so the new base theme is Light, not DayNight (decided 2026-11-16).
- Landscape and display-cutout inset fixes on the Document viewer and Training WebView. These are a candidate follow-up PBI.
- Upload to Play's internal test track as a completion criterion.

## Clarifications (2026-11-16)

- **Base theme:** unchanged (`Theme.MaterialComponents.Light.NoActionBar`), decided at plan approval (Option A). This supersedes the earlier "Material 3 Light" answer, which rested on the PBI's premise that a theme change fixes the finding.
- **Material Components upgrade:** 1.12.0 → 1.14.0. The library check found that 1.12.0 and 1.13.0 call `setStatusBarColor` from the bottom-sheet dialog whatever the theme, and that 1.14.0 skips the call on API ≥ 35. See `plan.md`.
- **Criterion 1 proof:** local evidence in the PR. Confirming on Play vitals is a post-release follow-up.
- **Added to scope:**
  - remove `accompanist-systemuicontroller` (`gradle/libs.versions.toml:144,262`)
  - replace the deprecated keyboard-resize mode on the Support screen (`SupportScreen.kt:77`)
  - remove `colorPrimaryDark`, `windowLightNavigationBar` and the unused `BottomSheetDialogInputDocumentFloating` style
- **Not added:** landscape and cutout insets (see Out of Scope).

## Open Questions

1. **PBI wording vs. code.** Two places don't match:
   - The PBI names `BaseBottomSheetDialogFragment`. In code, the base class is `BaseBottomSheetDialogFragmentCompose`, and its subclasses' content is Compose.
   - The PBI describes a "legacy XML/DataBinding surface". In code, that surface is only `activity_main.xml` (NavHost plus the Material `BottomNavigationView`); all screens are Compose-backed fragments.

   Confirm that "XML surface" in criterion 4 means the app shell plus all bottom sheets.
2. **Device matrix.** Does QA have a device or emulator with a display cutout, and API 30, 34, 35 and 36 images available?
