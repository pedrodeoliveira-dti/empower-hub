# Plan: 405695 Android: Improve Online Training Experience

**Approval Status**: Approved
**Approved By**: Pedro de Oliveira
**Approved At**: 2026-10-14
**Approval Notes**: Approved as written, including decisions D1–D8 and the excluded spike extras. Amended 2026-10-14 during `/speckit.implement`, by Pedro de Oliveira's decision: D2 refined. The spike shows the course exits on its own right after the alert, so exit navigation is held while the Retry/Exit dialog is open; see D2.

## Cross-Platform Summary

This is an Android-only change to the in-app course launcher (`TrainingLauncherActivity` and its WebView). Courses will survive Home presses and phone calls, fit the phone, support pinch-zoom and fullscreen video (in the main course and in popups), recover from renderer crashes, and, behind a new remote-config flag, replace the course's "connection lost" alert with a native **Retry / Exit** dialog. The work ports the relevant parts of `origin/spike/online-training-experience-investigation` item by item, adjusted where the spike was riskier than this spec needs (see Decisions D1–D8). There is no API, Mockoon, or iOS change.

## Per-Repo Plan

### MyIsn.Android Plan

**Branch**: `feature/405695-improve-online-training-experience`, cut from `origin/master`. `master` is the integration branch (#1946 merged there today); `develop` hasn't moved since 2023. There is no `release/v3.10.0` branch yet, and the PBI is tagged `V3.10.0`.

**Grounding** (read this session, on `master`):

- Paths below are relative to `app/src/main/java/com/isn/empower/`.
- `ui/training/launchcourse/TrainingLauncherActivity.kt` is a legacy DataBinding Activity.
  - `onStop` calls `stopLoading`, `clearCache(true)` and `clearHistory` on every stop (:136-145). That is the main reason a course is lost after backgrounding.
- `ui/bindingadapters/WebViewBindingAdapter.kt` configures the WebView.
  - Popups use an unsafe cast (:57) and are never removed.
  - Every `onReceivedError`, sub-resources included, shows the "Training is not launching" dialog.
  - There are no zoom, fullscreen, renderer-gone or HTTP-error handlers.
- The manifest declares MainActivity as `singleTask`, and it owns every deep link and App Link filter (`AndroidManifest.xml:91`).
- Push notifications target MainActivity with `ACTION_VIEW` and no activity flags (`ui/util/SystemTrayNotifier.kt:86-104`).
- The launch URL comes from `POST v2/courses/{id}/launch`. `forceFrameset` does not appear anywhere in the client, so the backend adds it.
- The training WebView is the only WebView in the app code. Third-party SDKs (Pendo, Qualtrics) run their own WebViews in the same process.
- Kover excludes `MainActivity`, `TrainingLauncherActivity`, `*Binding*` and `*BindingAdapter*` (`build.gradle.kts:133-139`). New logic therefore goes into small classes that are covered by tests (repo rule: 100% coverage in `:app`/`:data`).

**Port map (spike → this PBI):**

| Item | Spec | Port | Adjustment vs. spike |
|---|---|---|---|
| 0. WebView created in code instead of XML | prerequisite | As-is | Required for recreate-on-crash and state restore |
| 1. Restore on background | S1, S2, S3, S18 | Adjusted | D1 generalized intent guard; D8 timers always resumed |
| 2. Strip `forceFrameset` | S4, S5 | Adjusted | Extracted to a tested helper; case-insensitive key match; other params, fragment and encoding preserved |
| 3. Zoom | S6 | Adjusted | D4: same settings on popup WebViews |
| 4. Fullscreen video | S7–S10 | As-is | Main and popup; Back exits fullscreen first |
| 5. Hardening | S15, S16, S17, S19 | Adjusted | D5 only `mailto:`/`tel:` leave the app; D7 main-frame-only errors; recovery policy extracted and tested |
| 6. Connection lost | S11–S14, S11a | Adjusted | D2 dialog triggered by the suppressed alert; D3 Retry = reload; behind the new flag |
| Spike extras | — | **Excluded** | 60 s load-timeout dialog, "Leave this training?" confirmation, Retry/Exit on the not-launching dialog, `LinearProgressIndicator`, connectivity snackbar and offline suspension, hung-renderer termination, black background, unrelated MainActivity edits |

**Decisions needing approval at Gate 1:**

- **D1: Launch mode.** Take the spike's `singleTask` → `singleTop` + `alwaysRetainTaskState`, but make the duplicate guard in MainActivity general.
  - On master, `singleTask` means any launcher or VIEW intent clears the course off the stack.
  - With `singleTop` alone, a push or App Link tapped while a course is open would stack a second MainActivity on top of the course.
  - The guard runs when MainActivity is not the task root:
    - a launcher `ACTION_MAIN` intent → `finish()`, so the course stays on top (S1, S2);
    - any other intent (push, deep link, App Link) → re-dispatch it to the root MainActivity with `FLAG_ACTIVITY_CLEAR_TOP | FLAG_ACTIVITY_SINGLE_TOP`, then `finish()`. That reproduces today's behavior (S18, OQ-8 default).
  - The push `PendingIntent` gets the same two flags.
  - The guard's decision is a pure function covered by unit tests.
  - *Alternative considered:* a trampoline launcher Activity that keeps `singleTask`. Rejected because it is untested and affects the splash and startup path.
- **D2: Connection-lost trigger.** The spike suppresses the course's alert and shows the native dialog only if the course then navigates to the exit URL within the 10 s window. That design silently swallows the alert when no exit follows, and it can block a genuine course-finished exit (Technical Notes).
  - Proposed instead: within the failure window, suppressing an alert shows the Retry/Exit dialog immediately.
  - *Refined during implementation (user decision, 2026-10-14):* the spike confirmed that SCORM players navigate to the exit URL on their own right after the alert. So **while the Retry/Exit dialog is open**, an exit-URL navigation is held: it does not close the course, and the user's Retry or Exit decides. Outside that state, exit-URL navigation is never intercepted, so a real "course finished" exit always closes the course as today.
  - Rollback is S11a (flag off).
- **D3: Retry semantics.** Retry calls `WebView.reload()` on the current course page, as on the spike, with no new launch API call (Clarifications OQ-3). Renderer recovery recreates the WebView and loads the sanitized launch link held in `LauncherUIModel`.
- **D4: Zoom on popups.** Apply the zoom and overview settings to popup WebViews too, because popup courses render their content there (S9). The spike applied them to the main WebView only.
- **D5: External links.** Only `mailto:` and `tel:` open externally (S17). The spike routed every non-http(s) scheme to `ACTION_VIEW`, which could catch `about:`, `data:` and `blob:` in sub-frames.
- **D6: Error dialog unchanged.** S15 and S16 reuse today's OK-only "Training is not launching" dialog. Retry/Exit on that dialog stays out (spike extra).
- **D7: Main-frame-only errors.** `onReceivedError` and `onReceivedHttpError` act only on the main frame, as on the spike. This intentionally changes master's behavior: a failed sub-resource, such as a tracking pixel, will no longer kill the course.
- **D8: Timers.** Per-instance `onPause`/`onResume` on every course WebView, plus `pauseTimers()`/`resumeTimers()` paired in the Activity's `onPause`/`onResume`. `resumeTimers()` always runs; the spike skipped it when offline, which would freeze SDK WebViews process-wide. `clearCache(true)` moves from `onStop` to WebView destruction.

**Affected code areas** (`:app` unless noted):

- `AndroidManifest.xml`: the MainActivity launch mode and `alwaysRetainTaskState`. The TrainingLauncherActivity `configChanges` already covers rotation, so S5 is handled by the WebView viewport.
- `MainActivity.kt`: the intent guard (D1).
- `ui/util/SystemTrayNotifier.kt`: push `PendingIntent` flags (D1).
- `ui/training/launchcourse/TrainingLauncherActivity.kt`:
  - create, destroy and recreate the WebView in code;
  - save and restore state;
  - lifecycle (D8);
  - the fullscreen container and the Back order (fullscreen → popup → course exit, S10, S19);
  - popup add and cleanup.
- `res/layout/activity_training_launcher.xml`: replace the WebView with a container and add the fullscreen video container.
- `ui/bindingadapters/WebViewBindingAdapter.kt`, which becomes a plain `configureCourseWebView(...)` extension:
  - settings (zoom D4, autoplay);
  - chrome client (fullscreen, safe popup cast, `onCloseWindow`, `onJsAlert` per D2);
  - web client (`onRenderProcessGone`, main-frame HTTP errors, `mailto:`/`tel:`).
- `ui/training/launchcourse/TrainingActivityViewModel.kt`: the connection-lost dialog state, Retry and Exit events, and the "recovery exhausted" path into the existing error dialog.
- New tested helpers in `ui/training/launchcourse/` (final names set in `tasks.md`):
  - launch-URL sanitizer (item 2);
  - course-host failure window and alert-suppression policy (item 6, injectable clock);
  - renderer-recovery attempt policy (max 3, reset on a successful page load);
  - external-scheme check;
  - MainActivity intent-guard decision.
- `:data` `repository/featureflag/FeatureFlag.kt` and the related registration: a new remote flag for item 6, added with the repo's `feature-flag` skill. Proposed key: `key_training_connection_lost_dialog`. Default per OQ-14 (proposed: on).

**Data & API layer:**

- No request, model, or endpoint change. `LaunchCourseRequest` and `POST v2/courses/{id}/launch` are untouched.
- The only `:data` change is the new feature flag, which comes from Remote Config through `FeatureFlagRepository`.

**Presentation & UI:**

- Connection-lost dialog, using the existing dialog mechanism of the launcher ViewModel (per the repo's `.claude/rules/dialog-type.md`):
  - title: reuse `compose` `currently_unavailable` ("Currently Unavailable"), which already exists in all 8 locales;
  - message: **new** `training_launcher_connection_lost_message`, "This is unavailable while offline. Please try again later.", in English only until OQ-2 is answered;
  - positive button: reuse `all_dialog_button_positive_retry_label`;
  - negative button: **new** "Exit" label, English only until OQ-2. `authentication_error_dialog_negative_button_label` is not reused because it is auth-specific.
- The standard app dialog styling is used (OQ-11 default). No new screen and no Compose migration of this legacy Activity; that is out of scope.
- Fullscreen hides the toolbar and the system bars and restores them on exit.

**Test plan:**

- *Unit (JUnit4, Mockito, Truth, Turbine, Robolectric where `Uri` is needed), targeting 100% of new code:*
  - **URL sanitizer:**
    - removes `forceFrameset=true` in any case;
    - keeps other params, order, fragment and encoding;
    - leaves the URL unchanged when the param is absent.
  - **Failure window and alert policy:**
    - inside vs. outside the window;
    - a different host is ignored;
    - flag off → never suppress.
  - **Recovery policy:**
    - 1–3 attempts recover;
    - the 4th exhausts;
    - the count resets after a page load.
  - **Scheme check:** `mailto:`/`tel:` return true; `http(s)`, `about:`, `data:`, `blob:` and `intent:` return false.
  - **Intent-guard decision:**
    - task root → proceed;
    - not root + launcher MAIN → finish;
    - not root + VIEW or push → redirect.
- *ViewModel (`TrainingActivityViewModelTest`, extended):*
  - connection-lost dialog emitted;
  - Retry → reload event;
  - Exit → exit event;
  - recovery exhausted → existing error dialog;
  - the existing OK-only error dialog test stays green (D6).
- *Feature flag:* the tests the repo's `feature-flag` skill prescribes.
- *Manual device QA* (evidence goes into `pr-evidence.md`), run against a real environment because Mockoon serves no SCORM content:
  - S1–S19 on the reference courses (OQ-10), on API 30 (minSdk) and API 36.
  - The S18 regression matrix:
    - cold start;
    - launcher reopen with and without a course open;
    - push tap with and without a course open;
    - App Link with and without a course open;
    - login and logout;
    - "Don't keep activities" on.
  - S11a with the flag toggled through Dev Options or Remote Config.

## Third-Party Contract Changes

| Contract | Before | After | Type |
|---|---|---|---|
| Empower API `POST v2/courses/{id}/launch` | Response launch URL loaded as returned | Same request and response; the client removes `forceFrameset=true` from the URL before loading it | **No contract change** (client-side consumption only). Older app versions keep today's behavior. Needs backend/LMS agreement (OQ-4) |
| LMS course content (SCORM/Captivate, ISN `Quiz.js`) | Loaded unchanged | Loaded unchanged. The app suppresses the course's JS alert only inside the failure window, with the flag on | Not a contract; behavior varies by course |
| Mockoon `empower/empower.json` launch route | Returns a placeholder `launchUrl` | Unchanged | No Mockoon update |

## Observability Plan

- **Analytics:** no new events (OQ-13 default). The existing `"Training - Launcher"` screen view and the `training_launched` event are unchanged.
- **Logging:** Timber only, which is silent in `productionRelease`. Never log a launch URL, a query string, or page content, because the launch link may carry session parameters (constitution §7). The spike logs full URLs (`WebViewBindingAdapter.kt` spike :289, :349); the port logs the host or the event name only.
- **Crash reporting:** no new Crashlytics calls (OQ-13 default).
- **PII masking:** no new fields.

## Implementation Order

There is a single repo. Implementation follows this order inside MyIsn.Android, so each step builds on the last and the risky app-wide change lands alone:

1. Feature flag for item 6 (`feature-flag` skill), plus tests.
2. Item 0: WebView created in code and the popup safety and cleanup refactor. No behavior change beyond the popup fixes.
3. Item 3: zoom on main and popup WebViews (D4).
4. Item 4: fullscreen video on main and popup WebViews, and the Back order.
5. Item 2: the `forceFrameset` sanitizer. Per the Technical Notes it depends on step 4 for popup fullscreen.
6. Item 5: renderer recovery, main-frame HTTP errors (D7), `mailto:`/`tel:` (D5).
7. Item 6: the connection-lost dialog (D2, D3), behind the flag.
8. Item 1: launch mode, the intent guard, push flags (D1), state and lifecycle (D8). Last, because it is the only app-wide change and needs the full S18 regression pass.
9. Update the existing tests, add the new ones, and run the repo checks: ktlint, detekt and unit tests. Ask before running them, per standing preference.

## Risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | The launch-mode change (D1) affects every way into the app: deep links, App Links, push, login and restart | Generalized guard, push flags, and the S18 regression matrix on device; the change lands in its own step (8) |
| R2 | `saveState`/`restoreState` restores navigation history, not SCORM JS state. S1 relies on the Activity **not** being destroyed | Not clearing in `onStop` plus D1 is the real fix. Process death is out of scope (OQ-5). Verify with "Don't keep activities" |
| R3 | Global `pauseTimers`/`clearCache` affect SDK WebViews (Pendo, Qualtrics) in the same process | D8: always resume, clear the cache only on destroy (less often than today) |
| R4 | The alert heuristic (D2) may replace a non-fatal course alert inside the 10 s window | Only within the window after a failure on the course host; the S14 check on the Captivate reference course; the S11a flag is the rollback (OQ-7) |
| R5 | A launch link or course page that is single-use or time-limited breaks Retry or recovery (OQ-3) | Accepted in Clarifications. QA verifies on the reference courses and escalates if it fails |
| R6 | Stripping `forceFrameset` varies by course and could break a course type that needs it (OQ-4) | Backend/LMS confirmation; QA on the resize and popup reference courses |
| R7 | D7 changes master's behavior: sub-resource errors no longer show the error dialog | Intended (fewer false failures); S16 still covers main-frame errors |
| R8 | The legacy Activity and BindingAdapter are excluded from Kover, so the glue code there is unit-untested | Logic extracted into tested helpers; manual device QA covers the glue |
| R9 | Missing translations for the new message and Exit label (OQ-2) | English fallback (`MissingTranslation` is a lint warning, `lint.xml:23`); a release blocker until translations arrive |
| R10 | Effort: the PBI's "Dev: 2" estimate assumed porting the spike, and this plan adds D1, D2, the tests and the regression matrix | Flag at Gate 1; the excluded spike extras offset some of it |
| R11 | The spike branch is 12 commits behind `master` | Manual port per item; master has only touched the manifest since then, outside the MainActivity block |
| R12 | No reference courses or test environment identified yet (OQ-10) | Blocking for validation, not for development |
