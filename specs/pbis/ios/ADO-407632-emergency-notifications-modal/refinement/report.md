# Spike Report — [407632] iOS: Emergency Notifications modal behavior

- **ADO Link:** https://dev.azure.com/isnsoftware/ISN/_workitems/edit/407632
- **Status:** Part 1 (in-app modal, banner, state, trigger, offline, accessibility) — investigation complete; **POC built and smoke-tested** on 2026-11-26 (see "POC results"; VoiceOver on a real device still pending). Part 2 (Live Activities) — research complete against Apple documentation; device verification pending (Part 2 §8).
- **Investigated on:** 2026-11-25, against `MyIsn.iOS` `master` @ `7cd289496`

## TL;DR

The app has **no app-wide presentation layer today**. About 63 files present their own `.sheet` / `.fullScreenCover`, banners exist only on Home, and nothing is injected at the root. A modal that must sit "on whatever screen the worker is in" therefore needs **new infrastructure**, not a new screen.

Recommendation:

1. **Modal:** present it in a **dedicated overlay `UIWindow`** attached to the active `UIWindowScene`. It is the only option that reliably appears above every existing sheet and full-screen cover without dismissing the user's flow. The instructions sheet and the document viewer open **inside that window**.
2. **State:** add a new `EmergencyAlertCenter`, owned by `AppSession` like `APNSManager`. It holds the active alerts, the worker's status and an offline outbox, persisted with `CacheManager`. The server is the source of truth, and every surface (modal, banner, instructions) reads from this one object.
3. **Trigger:** use **APNs push** with a new `emergency` context as the "wake up" signal, plus a **`GET emergency/active` check** on login, cold start, every foreground, and every push tap. The push only nudges; the UI state always comes from the server response. No realtime channel is needed for v1.
4. **Banner:** host it in the **two shared header components**, right below each screen's header: the tab-root header (`UserTopViewRepresentableWrapper`, 6 tab roots) and the pushed-screen navigation bar (`MainToolbarViewModifier`, ~50 screens). The originally proposed root `safeAreaInset` was disproved by the POC: it sits above every header and covered Home's header (see "POC results").
5. **Offline:** queuing a status is feasible, but it is **new code** (no precedent exists). It needs a persisted outbox drained on reconnect or foreground, plus **backend idempotency and a client timestamp**.
6. **Several alerts:** the contract should return a **list**. The center keys everything by `alertId`, and the modal shows one alert at a time from a priority queue. Design has no multi-alert UI yet.
7. **Accessibility:** the codebase has **zero** focus or modality APIs today. The overlay must mark itself modal, move VoiceOver focus to the title, support the escape gesture, and restore focus on dismissal. Cross-window modality must be verified in the POC.

**Blocking dependency:** the API contract does not exist yet. Android built on an *assumed* `GET emergency/active` / `POST emergency/{alertId}/status` that the backend has not confirmed, and the Hi-Fi design needs fields Android's model lacks (see "Contract").

## What was investigated

- ADO 407632, parent Feature 393906, Android twin 407633 (Done, no write-up in the item).
- Figma: the LOFI board linked from ADO (`4243:17185`) **and** the newer Hi-Fi on the Dev Handoff page (`4462:40446`): in-app flows, push flows, "New scenarios", metric triggers and haptic notes.
- Android prior art: branch `origin/feature/ADO-393906-emergency-notifications-data` (72 files, unmerged), including its `docs/TESTING_EMERGENCY_NOTIFICATIONS.md`.
- `MyIsn.iOS` source: app root, navigation, presentation, push stack, lifecycle, state, persistence, networking, connectivity, Home banners, accessibility, targets, entitlements, Info.plist.
- Mockoon (no emergency routes exist) and hub `docs/api-contracts.md`, which lists the endpoints as "not independently confirmed".

## What the design asks for

**Trigger (all flows):** "ISN-ID triggers worker in emergency site". The backend decides who is affected. The device keeps no "currently at site X" state: Radar geofencing is server-side and VMS/QuickCheck check-ins live on the backend.

| Flow | Push (Hi-Fi copy) | Push tap opens | In-app modal |
|---|---|---|---|
| Worker answering | "Fire Alert - Henderson Site" / "Tap to confirm you're safe or request assistance." | "Are you safe?" modal | Illustration, "`<Alert type>` - `<location>`", "An emergency has been reported by `<client>` at your current jobsite.", **No** / **Yes**, "See emergency instructions", X |
| → after **Yes** | — | — | "Your status has been sent to the Client / You're marked as safe." + "See Emergency Instructions" + "Edit my status" |
| → after **No** | — | — | "Help request sent to client / The client will use this to coordinate their response." + same two actions |
| Client already answered | "You're marked safe" or "You're marked as needing help" / "Tap to update your status or view instructions." | Answered modal ("Your status was marked as: Safe" in Hi-Fi) | Same as the answered states |
| No answer required | "Severe Weather - Henderson Site" / "Tap to view details." | **Instructions sheet directly** | "`<client>` is monitoring this situation at your current jobsite. No action is needed at this time." + "See details" |

- **Instructions sheet:** title, INSTRUCTIONS (rich text: bullets and **bold**), DOCUMENTS (list of links that open a document viewer with a back button).
- **Banner:** "Fire Alert - Henderson Site / Your status: Safe | needing help" + "See details" (reopens the modal). Annotated: *"Would stay displayed on whatever screen the worker goes to."* Haptic note: *SUCCESS when displaying banner.*
- **Modal annotation:** *"Would show up on whatever screen the worker is in."*
- **Analytics:** `view_safetycheck_emergency`, `tapped_editstatus_emergency`, `tapped_instructions_emergency`, `tapped_banner_emergency`, `view_noanswer_emergency`.
- **"New scenarios":** an "Enable Notifications" sheet, which matters because the whole feature degrades without push permission.
- **Not in the design:** notification action buttons (Android added "I'm Safe" / "I Need Help" on its own), an offline or pending state, an error state for a failed submit, an "all clear / emergency ended" state, and a multi-alert UI.
- **Figma inconsistencies to flag to design:**
  - The "Marked Unsafe Notification" heading sits over the "You're marked safe" push, and vice versa.
  - The LOFI and Hi-Fi copy differ for the client-answered modal.

## Current iOS baseline (facts)

| Area | Today | Where |
|---|---|---|
| Root | `WindowGroup` → `RootView` switches `AppState.rootFlow` (`.launch` / `.tabBar`). No SceneDelegate, no manual `UIWindow`, no `scenePhase` | `Empower/EmpowerApp.swift:27-65` |
| Tabs | Native `TabView`. Each tab has its own `NavigationState` + `NavigationStack`. `AppRoute` is push-only | `RootTabBarView.swift:14`, `NavigationState.swift` |
| Modals | Local per screen: ~38 `.sheet`, 44 `.customSheet`, 43 `.fullScreenCover`, 18 `.customFullScreenCover` across ~63 files (`HomeView` alone has 18) | `View+Additions.swift:239,263` |
| Global overlays | None. Toast, loading and offline banner are per-screen `.overlay`s, so they render **under** any sheet | `ToastViewModifier.swift:38`, `OfflineBannerView` (~9 screens) |
| UIKit escape hatch | `topViewController`, `dismissAllPresentedViewControllers` (both resolve the **key window**). Used by App Update, Dev Menu, Qualtrics, deep links | `UIApplication+Additions.swift:12-31` |
| Closest modal UI | `PopUpModalView` (centered dimmed card with X) via `.fullScreenCover` + `.dimmingPresentationBackground`. `InstructionsView` (sheet, `[.medium, .large]`). `DocumentRowView`. `AppRoute.documentPreviewer*` (QuickLook) | `PopUpModalView.swift:11`, `InstructionsView.swift:11` |
| Push | Raw APNs (no FCM). `willPresent` → `[.list, .banner]` (**no sound**). `didReceive` → `AppHelper.processPushNotification` → `DeeplinkManager` (warm: `RootTabBarViewModel.apply`; cold or logged out: deferred `NavigationContext`, 1h expiry) | `AppDelegate.swift:97-103`, `AppHelper.swift:77-146`, `DeeplinkManager.swift:66-77` |
| Push contexts | `acknowledgement`, `course`, `document`, `addConnection`, `geofence`, `workerForm` (no `emergency`) | `EmpowerNotification.swift:109-117` |
| Notification extras | No categories or actions, no Service or Content extension, no widget or ActivityKit. Targets: `Empower`, `EmpowerTests` only | `project.pbxproj` |
| Entitlements / plist | `aps-environment` only (no time-sensitive, no critical-alerts, no app groups). `UIBackgroundModes` = `location`, `fetch` (no `remote-notification`) | `Empower.entitlements`, `Info.plist:98-102` |
| Permission | `[.alert, .badge, .sound]`. Prompted from Home (≤ every 30 days), Notifications tab, Settings, Gamification, FastTrack | `APNSManager.swift:62` |
| State | No `@Observable`, no root `.environment`. `AppSession` passed through `init`. Precedents for observed managers: `APNSManager` (`ObservableObject`), `ReachabilityMonitor` | `AppSession.swift:17-143` |
| Persistence | `CacheManager<Value>` (memory + disk, Application Support, `.complete` protection, Combine publisher), cleared only on **explicit** logout | `CacheManager.swift:21-136`, `AppSession.swift:238-257` |
| Connectivity | `ReachabilityMonitor` (`NWPathMonitor`) with `onReconnect`. Offline writes are **blocked, never queued**. No `BGTaskScheduler`, no background `URLSession` | `ReachabilityMonitor.swift:43-155` |
| Home banners | `BannerCarouselItem` inside Home's `ScrollView` (not pinned). The offline banner wins and returns alone | `HomeViewModel+Banners.swift:12-39` |
| Accessibility | Zero uses of `@AccessibilityFocusState`, `UIAccessibility.post`, `.isModal`, `accessibilityViewIsModal` | — |
| Realtime | None (no WebSocket, SSE or Firestore listeners) | — |

## Answers

### 1. Display over any screen

**Recommendation: a dedicated overlay window (`EmergencyWindow`).**

- Create it lazily on the active `UIWindowScene` with `windowLevel = .alert`. Its `rootViewController` is a `UIHostingController` with a clear background, hosting `EmergencyOverlayRootView`, which observes `EmergencyAlertCenter`.
- Show it when the center requests presentation (`isHidden = false`) and hide it when dismissed. When it is hidden, it costs nothing and blocks no touches.
- Inside the window, the overlay owns its own presentation chain:
  - the instructions sheet is a `.sheet` on the overlay's hosting controller;
  - documents use a `NavigationStack` with its own `NavigationState`, reusing `AppRouteViewBuilder` / `DocumentPreviewerView`.
  - Nothing touches the main window's ~63 local presenters, and the user's half-finished flow underneath (a form, a training, the ISN-ID card) is preserved.
- Resign the first responder before presenting. The keyboard lives in a system window that cannot be out-levelled reliably.
- **Required small refactor:** `topViewController` and `dismissAllPresentedViewControllers` resolve `keyWindow`. If the overlay window ever becomes key (it should, for VoiceOver; see §7), those helpers would target the overlay. Deep links would then dismiss the emergency modal instead of the main chain, and App Update would present inside the overlay. Make them resolve the **main** window explicitly (skip `EmergencyWindow`).
- **Interplay:**
  - A deep link or another push while the modal is up routes the main window underneath, and the modal stays on top (desirable).
  - App Update or Qualtrics would appear under the emergency modal (acceptable; to confirm with PO).
  - The overlay is only allowed while `rootFlow == .tabBar`. While on `.launch` (logged out, biometrics), the request is held and replayed after login, as Android does.

**Alternatives rejected:**

| Option | Why not |
|---|---|
| Root `ZStack` / `.overlay` on `RootView` | Renders **under** every sheet or cover, because those are UIKit presentations above the root controller |
| Root `.fullScreenCover` | One controller can present only one modal. It fails or warns when a child already presents a sheet |
| `topViewController.present(...)` (App Update pattern) | Works today for a one-shot screen, but it is fragile here. If SwiftUI dismisses the underlying sheet (state change, deep link calling `dismissAllPresentedViewControllers`), everything presented above it is torn down, including the emergency modal and its instructions sheet. It also fails if the top controller is mid-transition |
| `dismissAllPresentedViewControllers` then present from root | Simplest, but it destroys the user's in-progress flow. Keep only as a fallback if the window approach fails in the POC |

**To validate in a POC:**

- over a `.sheet` with detents, over a `.fullScreenCover` with a nested stack (Hazard Assistant), over the ISN-ID card, and over the App Update screen;
- keyboard up; rotation; Dynamic Type XXXL; dark mode;
- a deep link arriving while the modal is up;
- VoiceOver across windows.

### 2. Trigger

**Recommendation: push as the nudge, server as the truth.**

| App state | Mechanism |
|---|---|
| **Foreground** | `willPresent` with `context == "emergency"`: ask the center to refresh and present the modal (plus a haptic). Return `[.list, .sound]` (or `[.banner, .list, .sound]`; product call) so the system banner does not duplicate the modal. Today `willPresent` never plays sound, which must change for this context. |
| **Background** (suspended) | The system shows the alert. Tap → `didReceive` → `processPushNotification` → new `emergency` branch → `EmergencyAlertCenter.handlePush(alertId)` → `GET emergency/active` → present the correct state. |
| **Killed** | The tap launches the app. The delegate is already set in `didFinishLaunching` (`AppDelegate.swift:39`), so `didReceive` fires. If `rootFlow` is still `.launch`, hold the request (without the 1h `NavigationContext` expiry) and present after login or biometrics. |
| **Opened without tapping the push** / push disabled / push lost | `GET emergency/active` on: login bootstrap (`RootTabBarViewModel.init`, next to the notifications fetch), cold start, **every** `willEnterForeground` (app level in `EmpowerApp`, not Home's observer, which only runs while Home is alive), and after each status submit. |

Details:

- **Why the server decides the screen:** the Hi-Fi routes the same context to three different destinations: the ask modal, the answered modal, or the instructions sheet (no-answer). It also shows client-set status pushes. A push payload can be stale (the client changed the status, or the alert ended). The tap re-fetches and the center maps the server state to UI: `requiresResponse && workerStatus == nil` → ask; `workerStatus != nil` → answered (wording depends on *who* set it); `!requiresResponse` → instructions or no-answer modal.
- **Payload (proposed):**
  - `aps.alert` (title/body)
  - `aps.sound`
  - `aps["interruption-level"] = "time-sensitive"`
  - `data = { context: "emergency", notificationId, emergencyId }`
  - This keeps the existing `data.context` / `notificationId` parsing (`AppHelper.swift:142-146`).
- **Interruption level:**
  - **Time-sensitive** needs the `com.apple.developer.usernotifications.time-sensitive` entitlement (no Apple review). It breaks through Focus and Scheduled Summary. **Recommended for v1.**
  - **Critical alerts** bypass the mute switch and Do Not Disturb. They need Apple's approval of an entitlement request plus a separate `.criticalAlert` authorization. This is a legitimate life-safety use case, but it is a product, legal and Apple-lead-time decision. Raise it now because approval takes time.
  - Both are configuration changes, and the hub constitution forbids signing changes as a side effect, so this needs an explicit PBI and owner.
- **Silent pushes** (`content-available`) are not recommended as the trigger. iOS throttles them and does not deliver them after a force-quit. They would also need `remote-notification` in `UIBackgroundModes`. They are only worth adding later to pre-warm state or the badge.
- **Realtime** (WebSocket/SSE): not needed for v1. Nothing exists to reuse, and push plus foreground plus post-submit refresh covers the flows. Revisit only if the client's changes must reflect while the app is open and no push is sent for them.
- **Notification action buttons** (Android parity) are possible with `UNNotificationCategory`, but they are **not in the iOS design**. They also need a background-capable authenticated submit (MSAL silent token from the background; locked-device keychain accessibility; `.authenticationRequired`?). Part 2 recommends Live Activity buttons instead, which run in the app process after the device is unlocked (Part 2 §6, open question 17).
- **Ending an emergency:** no design or contract exists. Assume `GET` returns no active alert and the center clears the banner. Should a "resolved" push exist? (Open question.)

### 3. Global state

**Recommendation: a new `EmergencyAlertCenter`.**

- It is a `@MainActor final class EmergencyAlertCenter: ObservableObject`, owned by `AppSession` and injected into ViewModels through `init`. This follows the `APNSManager` / `ReachabilityMonitor` precedent; the codebase uses no `@Observable` or root environment yet, so the new object should not be the first.
- `@Published private(set) var alerts: [EmergencyAlert]`: server state, sorted by priority.
- `@Published private(set) var presentation: EmergencyPresentation?`: which alert and which screen (`.ask`, `.answered`, `.noAnswer`, `.instructions`), plus whether it is in edit mode.
- `outbox: [PendingStatus]`: see §5.
- Commands: `refresh()`, `handlePush(alertId:)`, `present(alertId:)`, `dismiss()`, `submit(status:for:)`, `clear()`.
- **Consumers:** the overlay window root (modal and instructions), the root banner, and analytics. All of them read the same published values, so the modal, banner and instructions cannot drift.
- **Persistence:** add a `CacheManager<EmergencyAlertsResponse>` instance in `ApplicationStorage` (disk-backed, file-protected, publisher).
  - On launch, render the cached banner immediately, then refresh.
  - **The server always wins**, except for a not-yet-synced outbox entry. The UI shows the local choice until the POST succeeds.
- **Logout:** call `clear()` on **every** logout. A non-explicit logout (token refresh failure) currently keeps `CacheManager` contents (`AppSession.swift:137`), so emergency data could otherwise leak across accounts on a shared device. Either clear explicitly or key the cache by user.
- **Caveat:** `CacheManager` uses `.complete` file protection, so its files are unreadable while the device is locked. This matters only for notification actions. Live Activity buttons require the device to be unlocked first (Part 2 §6).

### 4. Persistent banner

> **Superseded by the POC** (see "POC results", row 6): the root inset below places the banner *above* each header. The banner now lives in the shared header components instead. The analysis below is kept for history.

**Recommendation: one `EmergencyBannerView` (an `ISNBanner` red theme, or a new variant).**

- Install it once with `.safeAreaInset(edge: .top)` on the `TabView` in `RootTabBarView`, driven by `EmergencyAlertCenter`.
  - It appears on every tab and every pushed screen, with zero per-screen work, and pushes content down instead of covering it.
  - "See details" → `center.present(alertId)` + `tapped_banner_emergency`, with a success haptic on first display.
- **Remove or skip** any emergency entry from Home's `BannerCarouselItem`. There must be one banner, not two.
- Home's banner logic returns only the offline banner when offline (`HomeViewModel+Banners.swift:12-39`). The emergency banner lives outside that logic, so it **coexists** with offline, which is also when it matters most.
- **Limitations:**
  - The banner does **not** show on sheets or full-screen covers presented by screens (they sit above the root). A cover like Hazard Assistant or Toolbox Talks hides it while open; it reappears when the cover closes.
  - Showing it there too would require either (a) a compact pinned strip in the overlay window that *covers* content and nav-bar buttons, or (b) a `.emergencyBanner()` modifier on every cover root (dozens of call sites, which is exactly what the spike wants to avoid). **Design must confirm** that "whatever screen" can exclude modal flows.
  - **Placement differs from Figma:** a root inset sits **above** each screen's header or navigation bar. Figma shows it **below** Home's custom header. Need a design check for the non-Home screens (navigation bar titles, Liquid Glass bars on iOS 26).

### 5. Offline

**Yes, it can be queued. Nothing in the app does this today**, so it is new infrastructure.

- **Client:**
  - Persisted **outbox** (`alertId`, `status`, `answeredAt` client timestamp, `attempts`) in `CacheManager` or `UserDefaultsStorage`.
  - Optimistic UI: the modal and banner show the chosen status with a pending indicator.
  - Drain triggers: `ReachabilityMonitor` `onReconnect`, app foreground, launch, after login, and a backoff retry for 5xx or timeouts.
  - Wrap in-flight submits in `beginBackgroundTask` (precedent: download use cases).
  - **Optional:** a background `URLSession` upload task lets the system deliver the request when the network returns even while the app is suspended. Caveats: the auth header is baked in at enqueue time (the MSAL access token can expire before delivery, so a 401 is possible); it is cancelled if the user force-quits; and it needs `handleEventsForBackgroundURLSession`. Evaluate in the POC; it is not required for v1.
- **Backend (required for correctness):**
  - `POST` must be **idempotent** and accept `answeredAt`, so a late "SAFE" does not overwrite a newer "UNSAFE" or a status the client set meanwhile.
  - It must return a distinguishable error if the alert has ended (for example 404/409), so the client drops the entry.
- **Also cache for offline reading:**
  - the alert text and instructions (part of the persisted response);
  - the **documents** (evacuation map, contact list). These are the most useful offline content and are only URLs today. Should they be prefetched? (Open question.)
- **Product honesty:** the app cannot guarantee delivery while offline. Design must define the copy ("We'll send your status as soon as you're back online") and the failure or retry states. None are drawn.

### 6. Several alerts

The window approach handles this naturally (one window, content switches), but the **contract and design must account for it now**:

- **Contract:** `GET` returns `alerts: [...]` with a `priority` / `createdAt`. Android's own TODO says the same: "hold a list ordered by backend priority (the highest-priority unanswered one auto-opens)".
- **Center:** everything is keyed by `alertId`: presentation, outbox, analytics, and push routing (`emergencyId` in the payload). Duplicate pushes for the same id are de-duplicated.
- **Modal:** shows one alert at a time.
  - Auto-present the highest-priority **unanswered** `requiresResponse` alert.
  - After answering or closing, present the next unanswered alert, or stop? (Open question.)
- **Banner:** one banner. With more than one alert it needs either a summary ("2 active emergencies") opening a picker, or a carousel. Design has neither.

### 7. Accessibility

There is no precedent in the codebase, so all of this is new and must be part of the overlay PBI's acceptance criteria:

- **Modality:**
  - Set `accessibilityViewIsModal = true` on the overlay root (or `.accessibilityAddTraits(.isModal)` on the card container) so VoiceOver cannot reach the screen behind.
  - Make the overlay window key while shown (requires the `keyWindow` refactor in §1) and return key status to the main window on dismissal.
  - **Verify in the POC** that modality holds across windows.
- **Focus:**
  - On present, post `.screenChanged` with the alert title, or use `@AccessibilityFocusState` on the title.
  - On dismiss, post `.screenChanged` so focus lands on the banner ("Fire Alert, Henderson Site. Your status: Safe", with a "See details" button) rather than an arbitrary element.
- **Escape:** `.accessibilityAction(.escape)` behaves like X (two-finger Z gesture).
- **Labels:**
  - The thumbs buttons are icon-first, so they need explicit labels ("No, I need help" / "Yes, I'm safe").
  - X → "Close".
  - Documents are announced as links with their names.
- **Announcements:** after a submit, announce the result ("Status sent: Safe", or "Will be sent when you're back online").
- **Dynamic Type:** the card must scroll at accessibility sizes; the fixed-height card in Figma will not fit at XXXL.
- **Other:** colour is not the only signal (No/Yes text plus icons; Safe/Unsafe illustrations with labels). Respect Reduce Motion for the present animation. Add a haptic (success on banner per design; consider warning on modal present).

## Proposed architecture

```
APNs push (context=emergency, emergencyId)        App lifecycle (login, cold start, foreground)
        │  willPresent / didReceive                          │
        ▼                                                    ▼
AppHelper.processPushNotification ──► EmergencyAlertCenter (AppSession-owned, @MainActor, ObservableObject)
                                        │  alerts[] · presentation · outbox
                                        │  refresh() ⇄ EmergencyService ── GET emergency/active
                                        │  submit()  ⇄ EmergencyService ── POST emergency/{id}/status
                                        │  persist   ⇄ CacheManager (+ outbox)      ▲
                                        │                                          │ onReconnect
                                        │                               ReachabilityMonitor
                 ┌──────────────────────┴───────────────────────┐
                 ▼                                              ▼
   EmergencyWindow (UIWindow, level .alert)        RootTabBarView.safeAreaInset(.top)
     UIHostingController(EmergencyOverlayRootView)   EmergencyBannerView  ── "See details" → present()
       ├─ modal card: ask / answered / no-answer
       ├─ .sheet → Emergency instructions
       └─ NavigationStack → DocumentPreviewerView
```

## Contract (proposed — to agree with backend once, for both platforms)

Android's assumed model: `id`, `alertType`, `alertSubtitle`, `description`, `siteLocation`, `clientName`, `workerStatus` (`SAFE|UNSAFE|null`), `requiresResponse`, `instructionSteps: [String]`, `documents: [{id, name, url}]`; `POST {status}`.

Gaps found against the Hi-Fi design and the questions above:

| Need | Why | Proposed field |
|---|---|---|
| A list, not a single object | Several alerts (§6) | `alerts: [...]`, `priority`, `createdAt` |
| Who set the status | Client-answered copy ("Your status was marked as") differs from worker-answered copy ("sent to the Client") | `statusSetBy: WORKER\|CLIENT`, `statusUpdatedAt` |
| Rich instructions | Hi-Fi uses bold inside bullets | `instructions` as limited markdown or HTML vs. plain `instructionSteps` |
| Offline-safe submit | §5 | `POST {status, answeredAt}`, idempotent; ended-alert error code |
| End of emergency | Banner must disappear | Empty `alerts` (or `state: RESOLVED`); optional "resolved" push |
| Documents | Open in the existing previewer, offline | Reuse an existing document type/id if VMS documents already exist, else `url` + size/extension |
| Push payload | Routing | `data.context = "emergency"`, `notificationId`, `emergencyId`; `interruption-level` |

Mockoon has **no** emergency routes yet (a separate repo: add them through a cross-repo plan, `/orchestrate-feature`). The hub `docs/api-contracts.md` should be updated once the backend confirms the contract.

## Android alignment and divergences

| Topic | Android branch | Recommendation for iOS (and to align with Android) |
|---|---|---|
| Over any screen | Separate `EmergencyActivity` | Overlay `UIWindow` (the iOS equivalent of "a separate top-level surface") |
| Banner | **Home carousel only** | Design says "every screen". iOS uses a root inset; Android should align |
| Trigger | Push context `emergency` + param = alertId; check on start. Data-only pushes dropped (TODO); **10 s spike delay** before opening (FIXME) | Same context name and param. No artificial delay: present when `rootFlow == .tabBar` |
| Notification actions | "I'm Safe" / "I Need Help", WorkManager submit | Not in the iOS design; decide with Live Activities (Part 2) |
| Offline | WorkManager `CONNECTED` constraint for action submits only | Outbox for **all** submits (in-app too) |
| Model | Single alert, no `statusSetBy`, plain steps | See "Contract" |

## Implementation PBIs (proposed breakdown)

Sizes are preliminary relative estimates for planning, not commitments.

| # | PBI | Size | Depends on |
|---|---|---|---|
| 1 | **Contract and data layer**: `EmergencyService` (`service` skill from YAML), schemas, `Endpoint`, Spy, fixtures, feature flag `emergencyNotifications` (`feature-flag` skill), Mockoon routes (cross-repo) | M | Backend contract |
| 2 | **`EmergencyAlertCenter`**: state, `CacheManager` persistence, refresh triggers (login, cold start, foreground, post-submit), logout clearing, unit tests | M | 1 |
| 3 | **Overlay window infrastructure**: `EmergencyWindow` + presenter, `keyWindow` helper refactor, accessibility modality and focus, hold-until-logged-in (approach proven by the POC; VoiceOver on device still to verify) | M | 2 |
| 4 | **Modal UI**: ask / answered (worker vs client) / no-answer states, instructions sheet, documents inside the overlay, analytics events, haptics (`figma-implement-ios` with Hi-Fi nodes) | L | 3 |
| 5 | **Global banner**: hosted in the two shared headers via an environment value, `ISNBanner` variant, coexistence with the offline banner, behaviour inside full-screen flows (design decision), accessibility | M | 2 |
| 6 | **Push**: `NotificationType.emergency`, routing branch, foreground presentation with sound, time-sensitive entitlement (explicit config change), Dev Menu push simulator case | M | 2, 3 |
| 7 | **Offline outbox**: persistence, drain on reconnect/foreground, pending UI, backend idempotency | M | 2, backend |
| 8 | *(Part 2)* **Live Activity foundation**: widget extension target + signing (explicit config PBI), `NSSupportsLiveActivities`, `EmergencyActivityAttributes`, token upload + relaunch reconciliation, Dev Menu screen | M | Backend token-based APNs |
| 9 | *(Part 2)* **Live Activity UI + buttons**: all presentations, `LiveActivityIntent`, deep links into the overlay, sync through `EmergencyAlertCenter` | M–L | 3, 8, design within 160 pt |
| 10 | Critical-alerts entitlement request (if product decides) | S (lead time is Apple's) | Product |

**POC done:** see "POC results" below for what the throwaway branch `spike/ADO-407632-emergency-overlay` proved.

## Risks

- **No backend contract.** Everything above the data layer can be built against a mock, but the shape (list, `statusSetBy`, idempotency) changes the center's design. This is the critical path.
- **Cross-window accessibility** behaviour is still the least certain technical point. The POC implements it, but VoiceOver could not be run on a real device (POC results, row 8). Verify on a device before PBI 4.
- **`keyWindow`-based helpers** are used by deep links, App Update, Dev Menu and Qualtrics. *Mitigated by the POC:* one `mainWindow` helper keeps them on the main window (rows 2–3).
- **Banner coverage** depends on screens using the two shared headers. Screens with a custom header (for example the first screen of a full-screen flow) show no banner unless they host it themselves (POC results, F2).
- **Push permission:** if denied, the worker only learns about an emergency on the next app open. This is a life-safety gap; product should know and consider the "Enable Notifications" scenario plus critical alerts.
- **Account switching:** the non-explicit logout keeps cached data. Clear emergency state explicitly.

## Open questions

**Product / design**
1. Can "whatever screen" exclude sheets and full-screen flows for the **banner**? Where does the banner sit on screens with a navigation bar (above or below the bar)? *Partly answered (POC review):* right below each screen's header. Full-screen flows: still open (question 19).
2. Several alerts: banner summary or carousel? Auto-present the next unanswered alert after answering?
3. Offline: copy and states for a queued status. Failure and retry state for a submit error (none drawn).
4. "All clear": what does the worker see when the emergency ends? Should the banner just disappear?
5. Foreground push: show the system banner in addition to the modal, or only the modal?
6. Closing the modal (X) without answering: re-present on next app open or foreground, or only via the banner? (LOFI "Reopen Modal" suggests only the banner.)
7. Critical alerts (bypass silent mode): pursue Apple's entitlement?
8. Fix the swapped "Marked Safe / Unsafe Notification" labels and align the client-answered copy between LOFI and Hi-Fi.
9. Should the emergency modal sit above App Update / Qualtrics, or should those wait?

**Backend**
10. Confirm or replace the assumed `GET emergency/active` / `POST emergency/{id}/status`, including the gaps in "Contract".
11. How is "worker in emergency site" determined? *Partly answered:* the VMS "Send Emergency Notification" form targets "Onsite Visitors" or "All of today's visitors" (Part 2, "Related VMS find"), so presence comes from VMS check-in. Still open: how a VMS visitor maps to an Empower user, and whether a worker can be at two sites with alerts.
12. Push payload and interruption level. Is a push sent when the **client** sets the worker's status and when an alert ends?
13. The VMS form says attachments are PDFs ≤ 10 MB **"sent via email only"**. Will documents be exposed to Empower at all? If so, as existing documents (reuse the previewer by id) or URLs, and can they be prefetched for offline use?

## POC results

**Branch:** `MyIsn.iOS` `spike/ADO-407632-emergency-overlay` (throwaway, never merged; 7 commits on `master` @ `7cd289496`). **Tested:** 2026-11-26, iPhone 18 Pro simulator on iOS 26, English (US), Remote Mock. **Data:** mock scenarios triggered from a Dev Menu screen. The POC has no networking, push routing or offline outbox.

**What was built:**

- `EmergencyAlertCenter`, owned by `AppSession`. For the POC it persists in `UserDefaults`; PBI 2 uses `CacheManager`. It is cleared on every logout.
- `EmergencyWindow` (level `.alert`) and `EmergencyOverlayPresenter`. A fresh window is created per presentation and released on dismiss. The presenter holds a request until `rootFlow == .tabBar`.
- The modal card is placeholder UI: ask, answered (worker or client) and no-answer states, plus edit status and the instructions sheet.
- The banner is hosted in the two shared headers.
- Accessibility: modality, focus, escape gesture, labels, announcement and Reduce Motion.

**Results** (27 manual smoke tests: 24 pass, 1 blocked, 1 not run, 1 recorded behaviour; 15 screenshots):

| # | Risk or question | Result |
|---|---|---|
| 1 | Overlay above every surface | **Pass.** The card appeared above the Dev Menu (a UIKit-presented controller), a detent sheet, a full-screen cover with a nested sheet (Toolbox Talks), the ISN ID card and the App Update screen. After closing, the flow underneath was intact. With the keyboard up, the keyboard is dismissed first, then the card appears. **Approach confirmed:** a clear hosting root with `.fullScreenCover` and the existing `dimmingPresentationBackground`. The `ZStack` fallback was not needed. |
| 2 | `keyWindow` helpers with a second window | **Pass.** One `UIApplication.mainWindow` helper that skips `EmergencyWindow` fixed all 12 call sites. Tapping a notification while the modal was up routed the main window underneath, and the modal stayed on top. |
| 3 | Dev Menu, App Update and SDK presenters while the modal is up | **Pass.** They present in the main window, under the overlay. |
| 4 | Touches after dismissal | **Pass.** No invisible layer blocks touches, after either closing or submitting. |
| 5 | Nested presentation inside the overlay | **Pass.** The instructions sheet opens above the card at half height. |
| 6 | Global banner placement | **Root `safeAreaInset`: fail.** It placed the banner above every header and drew over Home's header, which ignores the top safe area. **Fixed in the POC:** the banner is hosted by `UserTopViewRepresentableWrapper` (6 tab roots) and by `MainToolbarViewModifier` (pushed screens, `safeAreaBar` on iOS 26). They find the center through an environment value set on the `TabView`. The banner now sits right below the header on every tab and pushed screen, reopens the modal, shows the current status, summarises two alerts, and coexists with the offline banner. |
| 7 | Banner inside full-screen flows (finding F2) | **Inconsistent.** In Toolbox Talks the first screen has a custom header and shows no banner, while deeper screens using `mainToolbar` show it (below their own topic bar). Needs a design decision (question 19). |
| 8 | Accessibility | **Partly verified on the simulator** with Accessibility Inspector: labels, the header trait, the banner as a single button, the escape action, and Reduce Motion (fade instead of slide). **Not verified:** VoiceOver modality across windows, focus moves and haptics, because no real device was available. |
| 9 | Dynamic Type at AX5 | **Pass.** The card fits without scrolling, because StyleKit fonts scale much less than system fonts. The banner wraps to 3 lines and takes about 15% of the screen, pinned under the header. |
| 10 | Hold until logged in | **Pass.** An alert triggered on Welcome opened as soon as the tab bar appeared. |
| 11 | Relaunch persistence (finding F3) | **Blocked by the mock environment.** On cold start the mock token refresh fails, so `LaunchViewModel` logs out and the center is cleared. The real implementation must call `GET emergency/active` in the login bootstrap. Re-check on QA with a real account. |
| 12 | Logout | **Pass.** Everything is cleared. |

**POC bug, fixed on the branch:** the Dev Menu pickers were tagged by `id` instead of by value, so they could not change selection.

**New open questions:**

19. Should full-screen flows (Toolbox Talks, Hazard Assistant, Add Quick Check) show the banner? If not, the environment value is not passed into covers. If yes, each flow's first screen must host it.
20. The emergency banner and the red "Currently Offline" banner stack together on Home. Is a combined or less competing treatment wanted?
21. At the largest text sizes the pinned banner takes about 15% of the screen on every screen. Is that acceptable, or should it collapse or scroll?

**Still to verify before PBI 3 and PBI 4:**

- VoiceOver on a real device: focus must not leave the card, focus moves to the title on present and to the banner on dismiss, and a success haptic plays once per alert.
- Relaunch persistence on QA.

## Part 2 — Live Activities

Researched on 2026-11-25. It answers the question list in "Investigação - LiveActivities.md" (sections 1–8 below follow its numbering) and reviews the earlier spike "Spike: Live Activities for Empower" (2026-08-31).

**Sources:** first-party Apple documentation, read from the DocC pages themselves; the Human Interface Guidelines; the WWDC23 session 10185 transcript; and Apple's "10 questions with the Live Activities team". Apple Developer Forums posts are cited **only** where an Apple engineer replied, and are marked as such. Developer anecdotes are labelled *unofficial*. Links are in "Part 2 sources" at the end.

### Part 2 TL;DR

- **Feasible on our iOS 17 minimum target**, with push-to-start gated to iOS 17.2+.
  - **New infrastructure:** a Widget Extension target, `NSSupportsLiveActivities`, an `ActivityAttributes` type shared by the app and the extension, and a `LiveActivityIntent` for the buttons.
  - **Backend work:** a **token-based (JWT) APNs connection** (required for the `liveactivity` push type), and storage of **two new token kinds** per device and per activity.
- **Biggest correction to the August spike:** Live Activity buttons **do not run on a locked device**. Apple: *"On a locked device, buttons and toggles are inactive and the system doesn't perform actions unless a person authenticates and unlocks their device."* "I'm safe / Need help" from the Lock Screen therefore always means Face ID / passcode first.
- **Second correction:** the system ends a Live Activity after **8 hours** (it stays on the Lock Screen for up to 4 more hours, 12 hours maximum), not "~4 hours". Emergencies longer than 8 hours need a restart strategy.
- **The current Figma mockup exceeds Apple's size limits.** The Lock Screen card is 177 pt tall; Apple's limit is 84–160 pt, and the system *"may truncate a Live Activity if its height exceeds 160 points."*
- **Live Activities have their own per-app setting**, separate from notifications. Apple does not document what happens to Live Activity *alerts* (sound and banner) when notification permission is off, and developer reports conflict. **This must be measured on a device**, which is exactly what the Debug-menu scenario (§8) is for.
- **Recommendation:** keep the in-app modal (Part 1) as the **primary** surface, and treat the Live Activity as an **accelerator**. It is never the only channel, because the user can disable it, it can be truncated or stale, it is not shown in CarPlay with buttons, and it can't run actions while locked.

### What the design shows (LOFI page, section `4293:13148` "Live Emergency – Lockscreen and Island iOS Components")

| Flow | Lock Screen card | Tap / button result | Dynamic Island |
|---|---|---|---|
| Worker answering | "LIVE · EMPOWER · 2m ago", "Fire Alert - Henderson Site", "Are you safe?", **Yes** / **No** | **No** → "You're marked as needing help" + "See Emergency Instructions" (opens the in-app instructions sheet). **Yes** → "You're marked safe" + "Need help? Tap to change" (opens the in-app "Are you safe?" modal) | Compact: tap opens the app's answering card ("By tapping the island it will open the answering card"). Long press → expanded with "I'm safe" / "I'm Not Safe" |
| Client answered | "You're Marked Safe" / "You're Marked Unsafe" variants, "Updated 1m ago" | Same follow-up links into the app | Same |
| No answer required | "Severe Weather - Henderson Site", "We're monitoring this situation. No action needed.", "See details" | Opens the instructions sheet | Same, no buttons |

**Design issues to raise:**

- **Height:** the card is 177 pt; the maximum is 160 pt, so it will be truncated.
- **Button labels are inconsistent:** Yes/No on the Lock Screen, "I'm safe / I'm Not Safe" in the expanded island, "I'm Safe / Need Help" in the August spike.
- **The HIG prefers a single interactive element** ("prefer limiting it to a single element"). Two buttons are allowed but need justification.
- **Privacy:** the HIG says *"Avoid displaying sensitive information… could be viewed by casual observers"*. "You're marked as needing help" is shown on the Lock Screen and the Always-On display.

**Related VMS find** (same LOFI page, frame `4300:37702`, "Send Emergency Notification" web form):

- Recipients are **"Onsite Visitors" / "All of today's visitors"**, so presence comes from VMS check-in. This answers Part 1 open question 11.
- A **"track responses"** toggle ("Turn off for informational alerts only") maps to `requiresResponse`.
- Types: Active Shooter, Fire Alert, Gas Leak, Severe Weather, or a custom one-time notification.
- Title, plus a message of **up to 1000 characters**.
- PDF attachments of **≤ 10 MB, "sent via email only"**. Do in-app documents exist at all? See Part 1 open question 13.
- Today the channel is "SMS and email"; Empower push and Live Activities would be new channels.

### Review of the August 2026 spike

The overall direction holds: the feature is feasible, push-driven, needs a widget extension, uses `LiveActivityIntent` buttons, and needs a token-based APNs connection. These points need correcting or completing:

| # | August spike said | Verified against Apple sources | Impact |
|---|---|---|---|
| 1 | Two buttons on the Lock Screen let the worker answer directly | **Buttons are inactive on a locked device until the person authenticates and unlocks** (Adding interactivity…) | UX: "one tap" is really "Face ID + tap". Design and PO must know |
| 2 | "System auto-dismisses after ~4 hours" | **Active for up to 8 h**, then ended. It stays on the Lock Screen up to 4 h more (12 h maximum). An ended activity is dismissed by default 4 h after ending (Displaying live data…) | Long emergencies need a new activity (push-to-start again) or must fall back to the in-app banner and push |
| 3 | "Memory ceiling ~30 MB" | **Not found in Apple docs.** Documented limits: **4 KB** for static + dynamic data, images no larger than the presentation, height truncated above 160 pt | Replace with the documented limits |
| 4 | "Push-to-start token: one per device" | It is per **`ActivityAttributes` type** (`Activity<Attributes>.pushToStartTokenUpdates`, static) and **can change**; the server must replace the old token | Backend token schema |
| 5 | "Need Help fires the intent and deep-links" | A button "should do more than open the app"; to open the app, use `Link` / `widgetURL`. An intent *can* bring the app forward: `supportedModes` (iOS 26), or `openAppWhenRun` (deprecated in iOS 26) | Feasible. Prefer: button = intent (submit + optimistic update); follow-up state = `Link` into the app (matches the mockup) |
| 6 | "`perform()` time budget: low single-digit seconds" | **No documented figure.** Documented: a `LiveActivityIntent` runs **in the app's process** | Keep `perform()` short; don't promise a number |
| 7 | "Settings → Face ID & Passcode" to disable | Apple Support: **Settings → Apps → [App] → Live Activities** (per app) | Copy for the help text |
| 8 | "Updates go to everyone monitoring" | Each worker's device has its **own** activity and token. Channels (iOS 18 broadcast) fit content that is the same for everyone, not per-worker status | Backend design |
| 9 | Not covered | 8-hour limit, stale date, 4 KB, relevance score for several alerts, force-quit token issues, CarPlay disabling buttons, Watch Smart Stack and Mac menu bar surfaces, notifications-off behaviour, the "no answer required" flow | Covered below |

### 1. Push notifications and payload

**Q: What payload starts (triggers) a Live Activity?**

A `liveactivity` push to the **push-to-start token** (iOS 17.2+). It requires `event: "start"`, `attributes-type`, `attributes`, `content-state`, and an **`alert`**, which is mandatory for start ("By including an alert… you avoid surprising them"):

```json
{
  "aps": {
    "timestamp": 1764072000,
    "event": "start",
    "attributes-type": "EmergencyActivityAttributes",
    "attributes": { "emergencyId": "alert-123", "siteName": "Henderson Site", "alertType": "Fire Alert" },
    "content-state": { "phase": "awaitingAnswer", "workerStatus": null, "statusSetBy": null, "updatedAt": 1764072000 },
    "alert": { "title": "Fire Alert - Henderson Site", "body": "Are you safe?", "sound": "default" },
    "relevance-score": 100,
    "stale-date": 1764075600,
    "input-push-token": 1
  }
}
```

- `input-push-token: 1` (iOS 18+) asks the system to issue an update token for the new activity.
- iOS 18+ can also use `input-push-channel` for broadcast updates. Broadcast cannot *start* an activity.
- Field names under `attributes` / `content-state` must match the Swift types exactly. Apple: *"don't use any custom JSON encoding strategies"*.

**Q: How should the backend send it?**

- **Connection:** HTTP/2 to APNs with a **token-based (JWT, `.p8`) connection**. WWDC23-10185: *"This push type is only available to servers with token-based connection to APNs."*
- **Headers:**
  - `apns-push-type: liveactivity`
  - `apns-topic: <bundleID>.push-type.liveactivity`
  - `apns-priority: 10` (immediate; counts toward an hourly budget) or `5` (low priority, doesn't count)
- **Events:**
  - `update`: needs `content-state`; optional `alert`, `stale-date`, `relevance-score`.
  - `end`: include the final `content-state`; optional `dismissal-date` (in the past = remove now; otherwise within 4 h).
- **Ordering:** `timestamp` (seconds) lets the system always show the newest state.
- **Budget:** emergencies are low-frequency. Use priority 10 for start and alerting updates, 5 for cosmetic ones. `NSSupportsLiveActivitiesFrequentUpdates` is not needed.
- **Open question:** does our backend already use a token-based (`.p8`) APNs connection, or certificates?

**Q: How is a Live Activity identified so the backend knows which one to update?**

- **On device:** each `Activity` has a local `id`. The backend never sees it.
- **Backend side:** identified by the **per-activity push token** (`activity.pushTokenUpdates`). Tokens can change; the server must replace the old one.
- **Starting:** uses the **push-to-start token** (`Activity<EmergencyActivityAttributes>.pushToStartTokenUpdates`, per attributes type).
- **Recommendation:**
  - Put `emergencyId` in `attributes` so the app can map `Activity.activities` ↔ the alert in `EmergencyAlertCenter`.
  - The app uploads `(userId, deviceId, emergencyId, activityPushToken)` whenever a token arrives.
  - The app uploads the push-to-start token after login and on every rotation.
  - Clear all tokens on logout.
- **Limit:** static plus dynamic data must stay **≤ 4 KB**. Do not put the instructions or the 1000-character message in the activity; the activity deep-links to the app for those.

### 2. Permissions and authorization

**Q: How do Live Activity permissions work?**

- There is no runtime request API and no prompt API. Live Activities are allowed by default once `NSSupportsLiveActivities = YES`, and the person can turn them off per app (Settings → Apps → Empower → Live Activities).
- The app reads `ActivityAuthorizationInfo().areActivitiesEnabled` and observes `activityEnablementUpdates`.
- `Activity.request` throws `ActivityAuthorizationError`: `.denied`, `.visibility` (started from the background), `.attributesTooLarge` (> 4 KB), `.globalMaximumExceeded` / `.targetMaximumExceeded`, `.unsupported`, and others.
- *Unofficial:* developers report a one-time **"Allow / Don't Allow"** card on the Lock Screen the first time a push-started activity appears (Feedback FB22062904). This is not documented by Apple; verify on a device.

**Q: Is the Live Activity permission separate from notification permission? Does it work with notifications disabled?**

- **Separate settings and separate APIs:**
  - Notifications: `UNUserNotificationCenter` authorization.
  - Live Activities: `ActivityAuthorizationInfo`.
  - Apple also states *"you can't use the User Notifications framework to register your Live Activity for push notifications. Instead, you use ActivityKit to obtain a push token."*
- **Not documented by Apple:**
  - whether a Live Activity started or updated by push still *alerts* (sound, banner or expanded Dynamic Island) when notification permission is denied;
  - whether the push-to-start token is issued in that case.
  - The only forum answer saying they are "independent" is from a developer, not Apple (thread 755825).
- **Status:** plausible but unconfirmed. Run the §8 Debug-menu scenario on a physical device and record the result here.

**Q: How should the app manage and check these authorizations?**

- **Live Activities:** at launch and on `activityEnablementUpdates`, read `areActivitiesEnabled` and send it to the backend (for example with the token upload), so the server knows whether to rely on the Live Activity or only on the regular push.
- **Notifications:** keep using `APNSManager` (`[.alert, .badge, .sound]`).
- **Fallback:** the emergency must **always** also go out as a regular time-sensitive push (Part 1 §2). The in-app modal opens on the next launch or foreground regardless.
- **In-app hint:** if Live Activities are disabled, show a non-blocking hint ("Turn on Live Activities to see emergencies on your Lock Screen") with `UIApplication.openSettingsURLString`. A precedent exists: `UIApplication.openSettingsAction()`.

### 3. Creation and behaviour with the app closed

**Q: Are Live Activities created inside the app?**

- **From the app, in the foreground only:** `Activity.request(...)`. From the background it fails with `.visibility`. Apple: *"you can only start a Live Activity while the app is in the foreground, unless you … start the Live Activity using a LiveActivityIntent."*
- **From a `LiveActivityIntent`:** the system launches the app process without opening the app (for example Siri, a Shortcut, or a control). This is not useful for server-triggered emergencies.
- **Remotely by push-to-start (iOS 17.2+), with no app running:** *"the system … starts a new Live Activity, wakes up your app, and grants it background runtime"*. During that wake-up the app receives the per-activity update token.

**Q: If the app is closed and the backend sends a Live Activity push, can it be shown? How does the flow work?**

- **Yes, via push-to-start.** The Live Activity itself is rendered by the system and the widget extension, *not* by the app process. Apple Q&A: *"Live Activity life cycles aren't tied to the host app's process, so they'll stay if the app is force quit."*
- **Flow:**
  1. The backend sends a `start` push to the push-to-start token.
  2. The system shows the card, lights the screen and plays the alert sound.
  3. The system wakes the app in the background.
  4. The app receives `Activity.activityUpdates` and `pushTokenUpdates`, uploads the update token, and syncs `EmergencyAlertCenter` (`GET emergency/active`).
- **Risk, force-quit and cold launch:**
  - An Apple DTS engineer acknowledges a likely **bug** with push-to-start / update tokens not being delivered in some launch states (thread 805324, Feedback FB21158660, "assigned to the correct team", June 2026).
  - Developers (*unofficial*) report the activity appears after a force-quit but the update token never arrives, so the server can't update or end it.
  - **Mitigations:**
    - the app re-syncs on every launch and foreground (`Activity<…>.activities`, re-uploads tokens, ends stale activities locally);
    - the server falls back to a normal push;
    - the activity carries a `stale-date`.
  - **Verify on device** across: foreground, background, terminated by the system, and force-quit.

### 4. Silent push

**Q: Does a silent push with Live Activity information reach the app?**

- Yes, as a **background notification** (`content-available: 1`, `apns-push-type: background`, `apns-priority: 5`). It requires the **`remote-notification` background mode**, which we do not have today (`UIBackgroundModes` = `location`, `fetch`). It is delivered to `application(_:didReceiveRemoteNotification:fetchCompletionHandler:)` with up to 30 s.
- Apple: background notifications are low priority, *"the system doesn't guarantee their delivery"*, may be throttled, and you shouldn't send *"more than two or three per hour"*.
- **A silent push cannot *start* a Live Activity:** the app is in the background, so `request` fails with `.visibility`. It *can* update or end an existing one (*"You can update or end a Live Activity while your app is in the background"*), but the `liveactivity` push type is the reliable tool for that.

**Q: Is it received with the app closed?**

- **Terminated by the system:** yes. The system launches the app in the background.
- **Force-quit by the user:** **no**. Apple: *"the system does not automatically launch your app if the user has force-quit it"*, and held background notifications are discarded.

**Q: Is it received with notifications disabled?**

- **Yes.** Apple (`registerForRemoteNotifications()`): *"If you do not request and receive authorization… the system delivers all remote notifications to your app silently."* The APNs device token is issued regardless of authorization.

**Conclusion:** don't build the emergency on silent pushes. Use `liveactivity` pushes for the activity, a regular time-sensitive alert push for the notification, and the server check on app open (Part 1 §2).

### 5. Updating a Live Activity

**Q: How do backend events update an active Live Activity?**

- Send `liveactivity` pushes with `event: "update"` or `"end"` to the per-activity token. This works with the app suspended or killed. The system wakes the **widget extension** to render.
- Add an `alert` only for changes the worker must notice, such as the client marking them, or the emergency changing.
- Use `stale-date` so the card can show "may be outdated" when no update arrives (`context.isStale`).
- At the end of an emergency, send `end` with the final state ("All clear") and a short `dismissal-date`.
- Apple caveat: pushes may not arrive (no network), and a push arriving after the activity ended is ignored. *"Update your Live Activity from your app in addition to push notifications."*

**Q: How do in-app events and interactions update it?**

- **From the app:** `activity.update(_:alertConfiguration:)` / `activity.end(_:dismissalPolicy:)`, in the foreground or background.
- **Proposal:** `EmergencyAlertCenter` is the only writer. On every state change (modal answer, `GET` refresh, client change, push tap, offline outbox flush), it finds the activity by `emergencyId` in `Activity<EmergencyActivityAttributes>.activities` and updates or ends it.
- **From the Live Activity's own buttons:** the `LiveActivityIntent.perform()` runs **in the app process**. It calls the same `EmergencyAlertCenter.submit(...)`, which updates the activity optimistically and then POSTs. On failure, it reverts the activity state or marks it pending (offline outbox, Part 1 §5).
- **Ordering:** both server and app write the state, so carry an `updatedAt` in `content-state` and let the newest write win (the APNs `timestamp` serves the same purpose).

### 6. Customization and interaction

**Q: How do we customize the design?**

- SwiftUI inside the widget extension's `ActivityConfiguration`. **All presentations are required:** Lock Screen (also used as the banner on devices without a Dynamic Island, and in StandBy), Dynamic Island compact leading/trailing, minimal, and expanded. The system also shows it on a paired Apple Watch (Smart Stack), in CarPlay, and in the Mac menu bar.
- **Constraints:**
  - Lock Screen and expanded height: **84–160 pt** (truncated above 160).
  - HIG standard Lock Screen margin: **14 pt**.
  - Custom background is allowed only on the Lock Screen (`activityBackgroundTint`); check the system dismiss-button colour with `activitySystemActionForegroundColor`.
  - Must work in Dark Mode and Always-On.
  - The system ignores custom animation modifiers and uses system transitions.
  - No network access and no location inside the activity.
  - No `ScrollView` / `TextField`; data ≤ 4 KB.
- **StyleKit:** fonts and colours would need to be available to the extension target (for example by linking StyleKit or duplicating the tokens).
- **Accessibility:** add labels for every presentation, especially the compact and minimal glyphs.

**Q: How do we add buttons and actions?**

- `Button(intent:)` / `Toggle(isOn:intent:)` with a type conforming to **`LiveActivityIntent`** (iOS 17+).
  - Use pre-filled parameters (for example `MarkSafetyStatusIntent(emergencyId:status:)`); widgets don't resolve parameters.
  - Buttons work in the **Lock Screen and expanded presentations only**, never in compact/minimal or CarPlay.
  - They are inactive while the device is locked.
- **Target membership:** the intent type must be in the **app target**, because the system runs it there. In practice it is also compiled into the extension so the `Button` can reference it.
- **Data access:** because the intent runs in the app process, it can use `AppSession` services and the MSAL token. **No app group is strictly required for this design**; it becomes necessary only if the extension must read shared files.
- **Locked device:** since the device must be unlocked first, the Part 1 §3 caveat about `.complete` file protection does not apply to Live Activity buttons.
- **Opening the app:** use `widgetURL(_:)` (one per view hierarchy; it covers the whole card and the compact/minimal presentations) and `Link` (Lock Screen and expanded presentations) with an `empower://emergency/<id>?screen=ask|instructions` URL. These reach `onOpenURL` and then `AppHelper.open(url:)`, which must route to the Part 1 overlay. With no URL, the app receives an `NSUserActivity` of type `NSUserActivityTypeLiveActivity`.

**Q: How do we observe and react to taps?**

- There is no tap callback in the UI. A button tap equals an execution of the intent's `perform()` in the app, so put the analytics there (for example `tapped_safe_liveactivity`).
- A link tap arrives as a URL in `onOpenURL`.
- Lifecycle observers in the app: `activity.activityStateUpdates` (including `.dismissed` when the person swipes the card away, and `.stale`), `contentUpdates`, `pushTokenUpdates`, and `Activity.activityUpdates` (activities started by push).
- After a button tap, the system re-renders the activity. Use `invalidatableContent()` on views waiting for the result.

### 7. Integration with the app and the in-app modal

The in-app modal is answered by Part 1. The sync contract between the two surfaces:

| Event | Live Activity | In-app (Part 1) |
|---|---|---|
| Emergency raised | `start` push (iOS 17.2+), plus the regular push in parallel | Modal on tap, open or foreground (`GET emergency/active`) |
| Worker answers in the modal | `EmergencyAlertCenter` → `activity.update` (answered state); the server also sends an `update` | Answered state, banner |
| Worker taps Yes/No on the card (after unlocking) | `LiveActivityIntent` → center → optimistic `activity.update` + POST | Next time the app shows: answered state (same center) |
| Client sets the status | Server `update` push with `alert` | Next refresh or push: "Your status was marked as…" |
| "Need help? Tap to change" / "See Emergency Instructions" / island tap | `widgetURL` / `Link` → deep link | Overlay opens on the ask modal or the instructions sheet |
| Emergency ends | Server `end` + `dismissal-date`; the app also ends it locally on the next sync | Banner removed |
| 8 h elapsed | System ends it | Banner and modal unaffected; the backend may `start` again if still active (open question) |
| Live Activities disabled / push-to-start unavailable (< 17.2) | None | Unchanged: the in-app modal and regular push remain the full experience |

**Other app events that affect the activity:**

- **Logout:** end all activities and delete the tokens on the server.
- **Account switch:** the same, plus end activities whose `emergencyId` doesn't belong to the new user.
- **Offline answer:** update the card optimistically ("Sending…"); the outbox flush confirms it.
- **Feature flag off:** end the activities and don't upload tokens.

### 8. Debug menu

Extend the existing Dev Menu (precedent: `Dev Sandbox/Push Notifications/DevMenuPushNotificationsViewModel.swift`, a local-push simulator). Proposed "Live Activities" screen, internal builds only:

1. **Status panel** (live):
   - `areActivitiesEnabled`, `frequentPushesEnabled`;
   - notification `authorizationStatus` (APNSManager);
   - iOS version (push-to-start needs 17.2);
   - count and list of `Activity<EmergencyActivityAttributes>.activities` with `id`, `activityState`, `emergencyId` and `content.state`.
2. **Tokens:** show and copy the **push-to-start token** and each activity's **update token**, so a tester can send real pushes from Apple's **Push Notifications Console** or `curl` (sandbox), as Apple's testing guide describes.
3. **Local scenarios** (foreground `Activity.request` + `update` / `end`):
   - start "awaiting answer";
   - switch to marked safe / marked unsafe / client-marked;
   - "no answer required";
   - stale (set `staleDate` = now + 10 s);
   - end immediately / end with default dismissal;
   - two concurrent activities with different `relevanceScore`.
4. **Deep-link checks:** buttons that open the same `empower://emergency/...` URLs the card uses.
5. **"Notifications disabled" scenario.** An app cannot revoke its own notification permission, so the screen guides the tester:
   1. Open Settings (button), turn off Notifications for Empower, and leave Live Activities on.
   2. Come back; the status panel confirms `authorizationStatus = denied` and `areActivitiesEnabled = true`.
   3. Copy the push-to-start token and send a `start` push with `alert` (Console or curl).
   4. Record whether the card appears, whether it alerts (sound / screen wake / expanded island), and whether update tokens arrive.
   - Repeat with Live Activities **off** and notifications **on**, and with the app **force-quit**.
   - Record the results in this report (section 2 and section 3 open items).
6. **Gating:** debug builds only, like the rest of the Dev Menu.

The Simulator can receive ActivityKit pushes on an Apple-silicon / T2 Mac running macOS 13+. Token issuance and locked-device behaviour must be tested on a **physical device**.

### Part 2 requirements summary

- **iOS:**
  - a Widget Extension target with Live Activity. This is a new target, bundle ID and provisioning profile, a signing change that needs an explicit PBI and owner per the hub constitution;
  - `NSSupportsLiveActivities = YES`;
  - a shared `EmergencyActivityAttributes`;
  - a `LiveActivityIntent` (`MarkSafetyStatusIntent`);
  - presentations for Lock Screen, compact, minimal and expanded;
  - deep-link routing to the overlay;
  - `EmergencyAlertCenter` as the single writer;
  - token upload (push-to-start and per-activity) and relaunch reconciliation;
  - Dev Menu screen;
  - analytics.
- **Backend:**
  - token-based APNs (`.p8`);
  - push-to-start token storage per user and device, and update tokens per emergency, user and device, with rotation and invalidation;
  - `start` / `update` / `end` pipeline with `timestamp`, `stale-date`, `relevance-score`, `dismissal-date`;
  - a regular time-sensitive push in parallel;
  - restart for emergencies longer than 8 hours (if desired);
  - `areActivitiesEnabled` reporting.
- **Design:**
  - fit the Lock Screen card within 160 pt;
  - provide compact, minimal and expanded designs;
  - unify the button labels;
  - decide whether two buttons are justified versus the HIG's single-element preference;
  - privacy of "needing help" on the Lock Screen;
  - stale and "all clear" states.

### Part 2 open questions

14. Backend APNs: token-based (`.p8`) or certificate today? Which team owns Live Activity token storage?
15. Should the Lock Screen show the worker's status ("needing help") at all (privacy), or a neutral "Response sent"?
16. Emergencies longer than 8 hours: re-start the Live Activity, or rely on the banner and push after the system ends it?
17. Notification actions vs Live Activity buttons (Part 1 §2): pick one out-of-app answering mechanism. **Recommendation:** Live Activity buttons, with the regular push as fallback; no notification actions.
18. Device results for: notifications off + Live Activities on; Live Activities off; force-quit + push-to-start (filled in by the §8 Debug-menu run).

### Part 2 sources

- Apple — ActivityKit: https://developer.apple.com/documentation/activitykit
- Apple — Displaying live data with Live Activities (8 h / 12 h limits, 4 KB, foreground start, presentations, 160 pt): https://developer.apple.com/documentation/activitykit/displaying-live-data-with-live-activities
- Apple — Starting and updating Live Activities with ActivityKit push notifications (headers, payloads, tokens, push-to-start, budget, dismissal-date, stale-date, relevance-score, testing): https://developer.apple.com/documentation/activitykit/starting-and-updating-live-activities-with-activitykit-push-notifications
- Apple — Activity (foreground-only start, background update): https://developer.apple.com/documentation/activitykit/activity
- Apple — pushToStartTokenUpdates (iOS 17.2): https://developer.apple.com/documentation/activitykit/activity/pushtostarttokenupdates
- Apple — ActivityAuthorizationInfo: https://developer.apple.com/documentation/activitykit/activityauthorizationinfo
- Apple — ActivityAuthorizationError: https://developer.apple.com/documentation/activitykit/activityauthorizationerror
- Apple — ActivityUIDismissalPolicy: https://developer.apple.com/documentation/activitykit/activityuidismissalpolicy
- Apple — Launching your app from a Live Activity: https://developer.apple.com/documentation/activitykit/launching-your-app-from-a-live-activity
- Apple — Linking to specific app scenes from your widget or Live Activity: https://developer.apple.com/documentation/widgetkit/linking-to-specific-app-scenes-from-your-widget-or-live-activity
- Apple — Adding interactivity to widgets and Live Activities (locked-device rule, LiveActivityIntent runs in app process): https://developer.apple.com/documentation/widgetkit/adding-interactivity-to-widgets-and-live-activities
- Apple — LiveActivityIntent: https://developer.apple.com/documentation/appintents/liveactivityintent
- Apple — supportedModes (iOS 26) / openAppWhenRun (deprecated): https://developer.apple.com/documentation/appintents/appintent/supportedmodes
- Apple — Developing a WidgetKit strategy (no network in Live Activities, Link support): https://developer.apple.com/documentation/widgetkit/developing-a-widgetkit-strategy
- Apple — Sending notification requests to APNs (`liveactivity` push type): https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns
- Apple — Establishing a token-based connection to APNs: https://developer.apple.com/documentation/usernotifications/establishing-a-token-based-connection-to-apns
- Apple — Pushing background updates to your App (silent push limits): https://developer.apple.com/documentation/usernotifications/pushing-background-updates-to-your-app
- Apple — application(_:didReceiveRemoteNotification:fetchCompletionHandler:) (force-quit not relaunched): https://developer.apple.com/documentation/uikit/uiapplicationdelegate/application(_:didreceiveremotenotification:fetchcompletionhandler:)
- Apple — registerForRemoteNotifications() (delivered silently without authorization): https://developer.apple.com/documentation/uikit/uiapplication/registerforremotenotifications()
- Apple — Generating a remote notification (payload keys, interruption-level): https://developer.apple.com/documentation/usernotifications/generating-a-remote-notification
- Apple — Testing notifications using the Push Notification Console: https://developer.apple.com/documentation/usernotifications/testing-notifications-using-the-push-notification-console
- Apple — HIG: Live Activities (sizes, 14 pt margins, single interactive element, sensitive information): https://developer.apple.com/design/human-interface-guidelines/live-activities
- Apple — WWDC23 10185 "Update Live Activities with push notifications" (token-based only): https://developer.apple.com/videos/play/wwdc2023/10185/
- Apple — "10 questions with the Live Activities team" (lifecycle independent of the app process; note: its "no interactive buttons" answer predates iOS 17): https://developer.apple.com/news/?id=qpqf1gru
- Apple Support — Turn off Live Activities per app: https://support.apple.com/guide/iphone/view-live-activities-iph3d92302ee/ios
- Apple Developer Forums, Apple DTS reply (push-to-start / token bug, FB21158660): https://developer.apple.com/forums/thread/805324
- Apple Developer Forums, Apple Frameworks Engineer (throttling; wake in background on push-to-start): https://developer.apple.com/forums/thread/775968
- Apple Developer Forums (no Apple reply; unofficial "independent of notifications" claim): https://developer.apple.com/forums/thread/755825
