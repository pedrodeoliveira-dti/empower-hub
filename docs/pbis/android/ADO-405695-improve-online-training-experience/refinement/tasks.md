# Tasks: 405695 Android: Improve Online Training Experience

**Approval Status**: Approved
**Approved By**: Pedro de Oliveira
**Approved At**: 2026-10-14
**Approval Notes**: Approved as written, including the connection-lost flag defaulting to `true` (OQ-14 proposed default). The user chose to implement in MyIsn.Android's working tree with `master` checked out and no branch created ("only implement, don't create or commit anything"). Changes stay uncommitted, so no commit lands on `master`. T01 stays open: `feature/405695-improve-online-training-experience` must be created, carrying the uncommitted changes, before any commit.

Source: `plan.md` in this folder, approved 2026-10-14. `D#` refers to the plan's decisions, `S#` to the spec's scenarios and `OQ-#` to the spec's Open Questions. Detail lives in the plan; these tasks only order and gate the work. The spike branch `origin/spike/online-training-experience-investigation` is a **reference only**: port by hand and never merge it.

## MyIsn.Android

Paths are relative to `MyIsn.Android/`:
- `app/...` = `app/src/main/java/com/isn/empower/`
- `app-test/...` = `app/src/test/java/com/isn/empower/`
- `data/...` = `data/src/main/java/com/isn/empower/data/`
- `data-test/...` = `data/src/test/java/com/isn/empower/data/`
- `launch/` = `app/.../ui/training/launchcourse/`

### Setup

- [ ] **T01: Branch.** `feature/405695-improve-online-training-experience` is checked out, cut from an up-to-date `origin/master`, with a clean tree. Implementation does not start on `master`.

### :data: feature flag for the connection-lost handling (S11a)

- [x] **T02: Flag tests (test-first).** Follow the repo's `feature-flag` skill, Files 6–7:
  - in `data-test/.../config/IsnRemoteConfigRepositoryImplTest.kt`, add `training_connection_lost_dialog` to `defaultRemoteConfigFeaturesJson` and `defaultRemoteConfigFlags`, plus the "available" and "not available" tests;
  - in `data-test/.../featureflag/FeatureFlagRepositoryImplTest.kt`, add the new case.
  - Default value is **`true`** (OQ-14 proposed default).

  *Done when:* the tests exist and fail only because the flag does not exist yet.
- [x] **T03: Flag.** Add `TrainingConnectionLostDialogFlag` with key `key_training_connection_lost_dialog` through the repo's `feature-flag` skill (Remote category, default `true`), touching Files 1–5, 8 and 9:
  - `FeatureFlag.kt` (the `data object` and `allRemoteFlags`)
  - `IsnRemoteConfigFeatureFlags.kt`
  - `IsnRemoteConfigRepository.kt` (interface and impl, with a fallback consistent with `true`)
  - `FeatureFlagRepository.kt`
  - `app/src/main/res/xml/remote_config_defaults.xml`
  - `app/.../ui/devoptions/FlagCategory.kt`
  - the dev-options label in `compose/src/main/res/values/strings.xml`

  Keep every entry in alphabetical order.
  *Done when:* T02 passes and the flag shows in Dev Options.

### :app: pure helpers (test-first; Kover-covered)

These hold all the new decision logic, so the Kover-excluded Activity and BindingAdapter code stays thin (plan R8).

- [x] **T04: Sanitizer tests.** Create `app-test/.../launch/CourseLaunchUrlSanitizerTest.kt`. Cover:
  - `forceFrameset=true` removed whether it is the first, middle or last param;
  - case-insensitive key and value;
  - other params, their order, the fragment and percent-encoding kept;
  - a URL without the param left unchanged;
  - `forceFrameset=false` left unchanged.

  Use Robolectric if `Uri` is used.
- [x] **T05: Sanitizer.** Create `launch/CourseLaunchUrlSanitizer.kt` (item 2, S4).
  *Done when:* T04 passes.
- [x] **T06: Connection-loss policy tests.** Create `app-test/.../launch/CourseConnectionLossPolicyTest.kt` with an injectable clock. Cover:
  - a failure recorded for the course host, then an alert inside the 10 s window → show the dialog;
  - an alert outside the window → don't show;
  - a failure on another host → don't show;
  - flag off → never show;
  - no failure recorded → don't show.
- [x] **T07: Connection-loss policy.** Create `launch/CourseConnectionLossPolicy.kt` (item 6, D2).
  - Times carry an `Ms` suffix, per the repo convention.
  - The class makes no exit-URL decisions (D2).

  *Done when:* T06 passes.
- [x] **T08: Recovery policy tests.** Create `app-test/.../launch/RendererRecoveryPolicyTest.kt`. Cover:
  - attempts 1–3 → recover;
  - attempt 4 → exhausted;
  - a successful page load resets the count;
  - a reset after exhaustion allows recovery again.
- [x] **T09: Recovery policy.** Create `launch/RendererRecoveryPolicy.kt` with max attempts = 3 (item 5, S15).
  *Done when:* T08 passes.
- [x] **T10: External-link check tests.** Create `app-test/.../launch/CourseExternalLinkTest.kt`.
  - `mailto:` and `tel:` (any case) → true.
  - `http:`, `https:`, `about:blank`, `data:`, `blob:`, `intent:`, `javascript:` and an empty string → false.
- [x] **T11: External-link check.** Create `launch/CourseExternalLink.kt` (item 5, D5, S17).
  *Done when:* T10 passes.
- [x] **T12: Intent-guard tests.** Create `app-test/.../ui/LaunchIntentGuardTest.kt`. Cover:
  - task root → Proceed, for any intent;
  - not root + `ACTION_MAIN`/`CATEGORY_LAUNCHER` → FinishDuplicate;
  - not root + `ACTION_VIEW` (push extras or deep-link data) → RedirectToRoot;
  - not root + a null action → RedirectToRoot.
- [x] **T13: Intent guard.** Create `app/.../ui/LaunchIntentGuard.kt`, a pure decision function of `isTaskRoot`, action and categories (item 1, D1).
  *Done when:* T12 passes.

### :app: strings and ViewModel (S11–S13, S15, S16)

- [x] **T14: English strings.** In `app/src/main/res/values/strings.xml`, add:
  - `training_launcher_connection_lost_message`: "This is unavailable while offline. Please try again later."
  - `all_dialog_button_negative_exit_label`: "Exit"

  Nothing is added to the `values-*` locales: translations are pending (OQ-2), so the strings fall back to English.
  The title reuses `compose` `currently_unavailable` and the Retry button reuses `all_dialog_button_positive_retry_label`.
- [x] **T15: ViewModel tests (test-first).** Extend `app-test/.../launch/TrainingActivityViewModelTest.kt`, putting a `FeatureFlagRepository` mock in the `KoinTestRule` module:
  - **connection lost** → `showErrorDialog` with:
    - the new tag;
    - title `currently_unavailable`;
    - the T14 message;
    - positive Retry and negative Exit;
    - `isSingleButtonDialog = false` and `isCancelable = false`.
  - **Retry close action** → a reload event is emitted.
  - **Exit close action** → `navigateBack`.
  - **Flag** → `isConnectionLostHandlingEnabled` mirrors the flag, both on and off.
  - **Recovery exhausted** → the existing "not launching" dialog (D6).
  - The existing 7 tests stay green; the OK-only dialog is unchanged.
- [x] **T16: ViewModel.** In `launch/TrainingActivityViewModel.kt`:
  - inject `FeatureFlagRepository` with `by inject()`, as `TrainingDetailsViewModel` does;
  - expose `isConnectionLostHandlingEnabled`;
  - add `onConnectionLost()` and `onRendererRecoveryExhausted()` to `TrainingLaunchListener` (`app/.../ui/bindingadapters/WebViewBindingAdapter.kt`);
  - add the connection-lost dialog and its close actions in `resolveDialogCloseActions`;
  - emit the reload event as `.claude/rules/viewmodel.md` prescribes for new events.

  *Done when:* T15 passes.

### :app: WebView glue (Kover-excluded; verified by manual QA in T26)

These tasks follow the plan's Implementation Order. The changes are in:
- `launch/TrainingLauncherActivity.kt`
- `app/.../ui/bindingadapters/WebViewBindingAdapter.kt`
- `app/src/main/res/layout/activity_training_launcher.xml`

- [x] **T17: Item 0, the WebView created in code, plus popup safety (S19).**
  - Layout: replace the XML `WebView` with a container and add a `fullscreenVideoContainer`.
  - `TrainingLauncherActivity`:
    - create the WebView in code;
    - if creating the WebView fails, show the existing "not launching" dialog;
    - destroy the WebView and its popups in `onDestroy`.
  - Turn the `setCourseUrlToLoad` `@BindingAdapter` into a `WebView.configureCourseWebView(...)` extension.
  - Popups:
    - safe cast `as? WebView.WebViewTransport`;
    - track open popups;
    - `onCloseWindow` removes and destroys the popup;
    - keep the SafeBrowsing check.
  - Back order: popup history → close popup → course exit (`Control.TriggerLegacyReturnToLMS()` unchanged).
- [x] **T18: Item 3, zoom (S6, D4).** Set `loadWithOverviewMode`, `setSupportZoom(true)`, `builtInZoomControls = true` and `displayZoomControls = false` on the main WebView **and** on popups.
- [x] **T19: Item 4, fullscreen video (S7–S10).**
  - `onShowCustomView`/`onHideCustomView` on both the main and popup chrome clients, through a fullscreen listener in the Activity.
  - Hide the toolbar and system bars on enter, and restore them on exit.
  - Set `mediaPlaybackRequiresUserGesture = false` on main and popup.
  - Back exits fullscreen first, before T17's order applies.
- [x] **T20: Item 2, `forceFrameset` (S4, S5).** Run the launch URL through `CourseLaunchUrlSanitizer` before the first load and before every recovery load (T21).
- [x] **T21: Item 5, hardening (S15–S17, D5, D7).**
  - `onRenderProcessGone`:
    - drop the dead WebView;
    - ask `RendererRecoveryPolicy` whether to recover;
    - if so, recreate and load the sanitized launch URL, deferring until `onResume` if the Activity isn't resumed;
    - if exhausted, call `onRendererRecoveryExhausted()`.
  - Reset the policy on a successful page load.
  - `onReceivedError` and `onReceivedHttpError` act on the **main frame only** → `onErrorReceived()`.
  - `shouldOverrideUrlLoading`: if `CourseExternalLink` matches → `ACTION_VIEW` outside the app, and the course stays open. Exit-URL handling is unchanged.
  - Timber logs the host or the event name only, never a URL or query string (plan Observability).
- [x] **T22: Item 6, connection-lost handling (S11–S14, S11a, D2, D3).**
  - Record course-host failures from `onReceivedError`/`onReceivedHttpError`, sub-resources included, into `CourseConnectionLossPolicy`.
  - `onJsAlert`: if `isConnectionLostHandlingEnabled` is true and the policy says to show → `result.confirm()` and `onConnectionLost()`. Otherwise use the default behavior.
  - Never intercept exit-URL navigation.
  - The reload event triggers `webView.reload()`, not a new launch API call.
- [x] **T23: Item 1a, the course screen's lifecycle and state (S1–S3, D8).**
  - Remove `stopLoading`, `clearCache` and `clearHistory` from `onStop`. `clearCache(true)` runs only when the WebView is destroyed.
  - `onSaveInstanceState` → `saveState`. On recreate → `restoreState` and skip the initial load.
  - `onPause`: call `onPause()` on the main and popup WebViews, then `pauseTimers()`.
  - `onResume`: call `resumeTimers()` (**always**, D8), then `onResume()` on each WebView.
- [x] **T24: Item 1b, app-wide launch behavior (S1, S2, S18, D1).** This is the app-wide step; it lands last and alone.
  - `app/src/main/AndroidManifest.xml`: change MainActivity from `launchMode="singleTask"` to `"singleTop"` and add `alwaysRetainTaskState="true"`.
  - `app/.../ui/MainActivity.kt`: at the start of `onCreate`, apply `LaunchIntentGuard`.
    - FinishDuplicate → `finish()`.
    - RedirectToRoot → restart the same intent with `FLAG_ACTIVITY_CLEAR_TOP | FLAG_ACTIVITY_SINGLE_TOP`, then `finish()`.
  - `app/.../ui/util/SystemTrayNotifier.kt` `createPendingIntent`: add `FLAG_ACTIVITY_CLEAR_TOP | FLAG_ACTIVITY_SINGLE_TOP` to the intent.

  *Done when:* the S18 matrix in T26 passes.

### Implementation notes (2026-10-14)

T02–T24 are written in the working tree on `master`, uncommitted (see Approval Notes). They are **not compiled or tested yet**: that happens in T25, and any task whose validation fails is reopened. Deviations and additions to the plan:

- **D2 refined** (user decision, recorded in `plan.md`): while the Retry/Exit dialog is open, the course's own exit navigation is held. The ViewModel also guards against duplicate dialogs and shows the dialog again on resume, because `onStop` dismisses every dialog.
- **T03:** the flag getter follows the repo's real pattern (`getFeatureFlagsOrDefaults()`), not the skill template's `?: false`. The default is `true` in both `IsnRemoteConfigFeatureFlags` and `remote_config_defaults.xml`, because `RemoteConfigDefaultsTest` requires them to match.
- **T17:** the `PopupListener` fun interface is replaced by `CourseWebViewHost` (popups, fullscreen and renderer callbacks), declared in `TrainingLauncherActivity.kt`. The toolbar close icon still exits the course directly, as on `master`. Only Back follows the fullscreen → popup → exit order.
- **T19:** includes the spike's black default video poster.
- **T21/T22:**
  - One `CourseConnectionLossPolicy` per course is shared by the main WebView and its popups, and popups also intercept the alert, so popup courses (S9) get the dialog too. On the spike, only the main WebView did.
  - Retry reloads the topmost course WebView.
  - A renderer loss is handled once per crash, even though every WebView reports it.
- **T24:**
  - A duplicate MainActivity skips `cleanUp()`, because `BiometricHandler` and `DynamicLinkController` are Koin singletons the root instance still uses. The spike's guard had this bug.
  - The redirect adds `FLAG_ACTIVITY_NEW_TASK` and a marker extra, so a deep link started in another app's task can never loop.
- **Detekt:** `@Suppress("TooManyFunctions")` on `TrainingLauncherActivity`, following the `MainActivity` precedent.

### Validation

Ask the user before running any Gradle task (standing preference). Nothing is reported as passed unless it actually ran.

- [x] **T25: Static checks, unit tests and build.**
  - `./gradlew ktlintCheck`, then `./gradlew detekt`.
  - `./gradlew :data:testDebugUnitTest :app:testDebugUnitTest`.
  - `./gradlew koverHtmlReport`, with 100% coverage on the new `launch/*` helpers, `LaunchIntentGuard`, the ViewModel changes and the flag code.
  - `./gradlew assembleDebug`.

  Record the output in `pr-evidence.md` through `/speckit.validate`.

  *Result (2026-10-14, run in the working tree on `master` with the user's go-ahead), all exit 0:*
  - `ktlintCheck` passed.
  - `detekt` passed after one fix: it flagged `TooGenericExceptionCaught`, so the WebView creation now catches `AndroidRuntimeException`.
  - Full unit test suites: `:data` 1,998 tests, `:app` 7,316 tests, 0 failures, 0 errors. The 52 skipped tests were already skipped before this change.
  - `koverVerifyMain` passed in both modules.
  - New classes: 100% line and branch coverage, after adding one more sanitizer test for a `?` inside the fragment. The new flag lines are fully covered too.
  - `:app:assembleInternalDebug` succeeded.
  - The first compile also caught a public function exposing an internal type (`configureCourseWebView` is now `internal`).
- [ ] **T26: Manual device QA.** Run against a real environment; Mockoon serves no SCORM content. Use the reference courses from OQ-10, which **blocks this task**.
  - S1–S19 on API 30 and API 36.
  - S11a with the flag toggled in Dev Options.
  - The S18 matrix:
    - cold start;
    - launcher reopen with and without a course open;
    - push tap with and without a course open;
    - App Link with and without a course open;
    - login and logout;
    - "Don't keep activities" on.

  Record the evidence in `pr-evidence.md`. Steps that can't run are logged as manual follow-ups, never faked.
- [x] **T27: Manual security and hygiene check.** Use the hub's `security-review` checklist:
  - file access is still off;
  - no new JS interface;
  - SafeBrowsing is kept on popups;
  - only `mailto:`/`tel:` leave the app;
  - autoplay applies to the training WebView only;
  - no URL is logged.

  Product code contains no reference to the hub, `specs/` or `.claude` (constitution §4).
  Record the result as verified, not verified or unable to verify.

  *Result (2026-10-14, code review): verified.*
  - `allowFileAccess = false` on every course WebView.
  - 0 `addJavascriptInterface` calls.
  - `startSafeBrowsing` still guards popup creation.
  - Only `mailto:`/`tel:` leave the app (`CourseExternalLink`, unit-tested).
  - `mediaPlaybackRequiresUserGesture = false` is set only in the training WebView configuration.
  - Logs carry only a scheme, host, status code or error code, never a URL.
  - A per-file grep of changed product files finds no hub, `specs/` or `.claude` references.

  Runtime behavior is covered by T26.

## Hub

- [ ] **T28: Cross-platform flows doc.** In `docs/cross-platform-flows.md`, in the Courses / LMS / Certificates row, note the Android-only course-launcher behavior and that iOS has not been assessed (OQ-9). Do this at PR time. The file already has an unrelated uncommitted edit (PBI 403668), so edit only that row.
- No `docs/api-contracts.md` task: no contract shape changes (plan, Third-Party Contract Changes).

## Follow-ups outside the repo (not executed by `/speckit.implement`)

- Set the Firebase Remote Config value for `key_training_connection_lost_dialog` per environment (OQ-14). This is an ops step.
- Get translations of the T14 strings for de, es, fr, it, nb, nl and pt (OQ-2). This blocks release.
- Get the reference courses and test accounts (OQ-10). This blocks T26.
- Get backend/LMS confirmation on the single-use launch link (OQ-3) and on removing `forceFrameset` (OQ-4).
