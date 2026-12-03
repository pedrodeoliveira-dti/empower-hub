# Spike Results — [407632] iOS: Emergency Notifications modal behavior (Part 1)

- **ADO:** [407632](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/407632) (Spike) · Parent Feature [393906] · Android twin [407633]
- **Date:** 2026-11-26 · **Baseline:** `MyIsn.iOS` `master` @ `7cd289496`
- **Scope:** Part 1 — in-app modal, banner, state, trigger, offline, several alerts, accessibility. Part 2 (Live Activities) is in [report.md › Part 2](report.md#part-2--live-activities).
- **Detailed investigation:** [report.md](report.md) (this file is the summary deliverable).

## 1. Summary

**Verdict: feasible, with new app-wide infrastructure.** The app has no app-wide presentation layer today (about 63 files present their own sheets and covers, banners exist only on Home), so the emergency modal and banner need a small set of new building blocks rather than a new screen.

| | |
|---|---|
| **Proven by the POC** | The modal in a dedicated overlay window appears above every surface tried (sheets, full-screen flows, nested sheets, ISN ID card, App Update, Dev Menu, keyboard) and leaves the flow underneath intact. One `mainWindow` helper keeps deep links, Dev Menu and SDK presenters on the main window. The banner sits right below each screen's header via two shared header components. Requests are held until the user is logged in. |
| **Not proven yet** | VoiceOver modality and focus across windows, and haptics (no real device available). Alert persistence across relaunch (the mock login logs out on cold start). |
| **Blocking dependency** | The backend contract (`GET emergency/active`, `POST emergency/{id}/status`) is assumed, not confirmed. |
| **Decisions needed** | Banner inside full-screen flows; stacked emergency + offline banners; banner size at large text; several-alerts UI; critical alerts entitlement. |

## 2. Scope and method

- **Questions:** the seven from the ADO item (display over any screen, trigger, global state, persistent banner, offline, several alerts, accessibility).
- **Sources:**
  - Figma LOFI board linked from ADO (`4243:17185`) and the newer Hi-Fi on the Dev Handoff page (`4462:40446`);
  - the Android prior art (branch `origin/feature/ADO-393906-emergency-notifications-data`, not merged);
  - `MyIsn.iOS` source (root, navigation, presentation, push, lifecycle, persistence, connectivity, accessibility);
  - Mockoon and hub `docs/api-contracts.md`.
- **Proof of concept:** throwaway branch `spike/ADO-407632-emergency-overlay` (7 commits, never merged). Mock data only, triggered from a new Dev Menu screen (scenario + delay). No networking, push routing or offline outbox.
- **Testing:** 27 manual smoke tests on the iPhone 18 Pro simulator (iOS 26, English US, Remote Mock), 15 screenshots.

## 3. Answers to the seven questions

| Question | Answer | POC |
|---|---|---|
| **Display over any screen** | A dedicated overlay `UIWindow` (`windowLevel = .alert`) on the active scene. Its clear root presents the card with the app's usual `.fullScreenCover` + `dimmingPresentationBackground`; the instructions sheet and documents open inside that window. Root overlays, a root `.fullScreenCover` and `topViewController.present` were rejected (they render under sheets, conflict with existing presentations, or get torn down with them). | ✅ Proven |
| **Trigger** | Push with a new `emergency` context is only the "wake up"; the UI state always comes from `GET emergency/active`, called on login, cold start, every foreground and every push tap. Foreground pushes present the modal (with sound); taps route to it; a cold launch holds the request until the tab bar. Silent pushes and realtime channels are not needed for v1. | Hold-until-login ✅; push not built |
| **Global state** | A new `EmergencyAlertCenter` (`@MainActor ObservableObject`) owned by `AppSession`: active alerts, presentation, status, outbox. Persisted with `CacheManager`; server wins except for unsynced outbox entries. Cleared on **every** logout. | ✅ One object drives modal, banner and Dev Menu |
| **Persistent banner** | One `ISNBanner`-based banner hosted by the two shared header components: `UserTopViewRepresentableWrapper` (all 6 tab roots) and `MainToolbarViewModifier` (pushed screens), found through an environment value set on the root `TabView`. Revised from the originally proposed root `safeAreaInset` (finding F1). | ✅ After F1 fix |
| **Offline** | Feasible but new: a persisted outbox (`alertId`, `status`, `answeredAt`), optimistic UI, drained on reconnect, foreground, launch and login. Requires backend idempotency, an `answeredAt` timestamp and a distinguishable "alert ended" error. | Not built |
| **Several alerts** | The contract returns a list with `priority`; everything is keyed by `alertId`; the modal shows one alert at a time, auto-presenting the highest-priority unanswered one; the banner summarises ("2 active emergencies"). Design has no multi-alert UI yet. | ✅ Priority + summary banner |
| **Accessibility** | Overlay marked modal (`accessibilityViewIsModal` on window and root, `.isModal` on the card), focus to the title on present and to the banner on dismiss, escape gesture = close, explicit labels, status announcement, no slide under Reduce Motion. No precedent existed in the codebase. | ⚠️ Simulator only; VoiceOver pending |

## 4. Recommended architecture

```text
APNs push (context=emergency, emergencyId)        App lifecycle (login, cold start, foreground)
        │  willPresent / didReceive                          │
        ▼                                                    ▼
AppHelper.processPushNotification ──► EmergencyAlertCenter (AppSession-owned, @MainActor, ObservableObject)
                                        │  alerts[] · presentation · outbox
                                        │  refresh() ⇄ EmergencyService ── GET emergency/active
                                        │  submit()  ⇄ EmergencyService ── POST emergency/{id}/status
                                        │  persist   ⇄ CacheManager (+ outbox) ◄── ReachabilityMonitor.onReconnect
                 ┌──────────────────────┴───────────────────────────┐
                 ▼                                                  ▼
   EmergencyOverlayPresenter → EmergencyWindow (.alert)     Environment value on root TabView
     clear root → .fullScreenCover + dimming                  ├─ UserTopViewRepresentableWrapper (tab roots)
       ├─ modal card: ask / answered / no-answer              └─ MainToolbarViewModifier (pushed screens)
       └─ .sheet → instructions · documents                         └─ EmergencyBannerView → "See details" → present()
```

| Component | Role | Notes from the POC |
|---|---|---|
| `EmergencyAlertCenter` | Single source of truth | Also de-duplicates the banner haptic, since several banner hosts are alive at once |
| `EmergencyOverlayPresenter` | Shows/hides the window from `presentation` × `rootFlow` | Fresh window per presentation, released on dismiss; dismiss callback guarded by window identity; resigns the keyboard first |
| `EmergencyWindow` | Marker `UIWindow` subclass | Lets helpers skip it |
| `UIApplication.mainWindow` | Key window unless it is `EmergencyWindow`, else the first normal-level window | Used by `topViewController` and `dismissAllPresentedViewControllers`; fixes all 12 call sites at once |
| `EmergencyBannerSlot` | Banner host inside the shared headers | Opaque only under the navigation bar (`safeAreaBar` on iOS 26) |

## 5. POC results

| # | Risk or question | Result | Evidence |
|---|---|---|---|
| 1 | Overlay above every surface | **Pass** — Dev Menu (UIKit-presented), detent sheet, full-screen cover with a nested sheet, ISN ID card, App Update, keyboard (dismissed first). Flow underneath intact after closing. The `ZStack` fallback was not needed. | ![Modal over sheet](screenshots/snap02-training-sortfilter-modal.png) ![Modal over cover + sheet](screenshots/snap03-toolbox-picker-modal.png) |
| 2 | `keyWindow` helpers with a second window | **Pass** — a notification tapped while the modal was up routed the main window underneath; the modal stayed on top. | T6 |
| 3 | Dev Menu, App Update, SDK presenters while the modal is up | **Pass** — they present in the main window, under the overlay. | T7, T27 |
| 4 | Touches after dismissal | **Pass** — no invisible layer, after closing or submitting. | T8 |
| 5 | Nested presentation inside the overlay | **Pass** — instructions sheet above the card. | ![Instructions inside overlay](screenshots/snap04-modal-instructions-sheet.png) |
| 6 | Banner placement | **Root inset: fail** (above every header; covered Home's header). **Shared-header hosting: pass** on every tab and pushed screen; reopens the modal, shows the status, summarises two alerts, coexists with the offline banner. | ![Before](screenshots/snap08-banner-root-before.png) ![After, Home](screenshots/snap08-banner-home.png) ![After, pushed screen](screenshots/snap10-banner-pushed-folder.png) ![Two alerts](screenshots/snap12-banner-two-alerts.png) |
| 7 | Banner inside full-screen flows | **Inconsistent** (F2). | ![Banner inside Toolbox Talks](screenshots/extra-toolbox-details-banner.png) |
| 8 | Accessibility | **Partly verified** with Accessibility Inspector (labels, header trait, banner as one button, escape, Reduce Motion). **Not verified:** VoiceOver across windows, focus moves, haptics. | T19–T21; T23 not run |
| 9 | Dynamic Type at AX5 | **Pass** — card fits; banner wraps to 3 lines (~15% of the screen). | T19 |
| 10 | Hold until logged in | **Pass** — triggered on Welcome, opened when the tab bar appeared. | T26 |
| 11 | Relaunch persistence | **Blocked** by the mock environment (F3). | T24 |
| 12 | Logout | **Pass** — everything cleared. | T25 |

**Totals:** 24 pass · 1 recorded behaviour (T16) · 1 blocked (T24) · 1 not run (T23, no device).

## 6. Findings

- **F1 — Banner placement (fixed in the POC).** The app hides the system navigation bar on tab roots and draws its own header, so a root `safeAreaInset` can only sit above every header; it also drew over Home's header, which ignores the top safe area. Hosting the banner in the two shared header components puts it right below the header everywhere they are used.
- **F2 — Banner inside full-screen flows is inconsistent.** In Toolbox Talks the first screen (custom header) shows no banner; deeper screens using `mainToolbar` show it, below their own topic bar.
- **F3 — Relaunch clears alerts with the mock login.** On cold start the mock token refresh fails, `LaunchViewModel` logs out, and the center (cleared on every logout) loses its alerts. In production the same happens on session expiry, so `GET emergency/active` must run right after login.
- **POC bug (fixed on the branch):** Dev Menu pickers were tagged by `id` instead of value and could not change selection.
- **Observations:** StyleKit fonts scale much less than system fonts at accessibility sizes; at AX5 the pinned banner takes about 15% of every screen; the emergency and "Currently Offline" banners stack on Home.

## 7. Limitations and dependencies

- **Backend contract** — not confirmed; shape changes the center (list, `statusSetBy`, idempotency, `answeredAt`, end-of-emergency, documents).
- **Push** — a push when the client sets the status or the alert ends is undecided; with notification permission denied the worker only learns on the next app open (life-safety gap).
- **Entitlements** — time-sensitive interruption level (no Apple review) recommended for v1; critical alerts need Apple approval and a separate authorization. Both are configuration changes → explicit PBI and owner.
- **Banner coverage** — screens with a custom header outside the two shared components show no banner unless they host it.
- **Documents** — the VMS form sends PDF attachments by email only; exposure to Empower is unknown.
- **No realtime channel** in v1 (push + foreground + post-submit refresh cover the flows).

## 8. Proposed contract (to agree once with backend, for both platforms)

| Need | Why | Proposed field |
|---|---|---|
| A list, not a single object | Several alerts | `alerts: [...]`, `priority`, `createdAt` |
| Who set the status | Client-set copy differs from worker-set copy | `statusSetBy: WORKER \| CLIENT`, `statusUpdatedAt` |
| Rich instructions | Hi-Fi uses bold inside bullets | limited markdown/HTML vs plain `instructionSteps` |
| Offline-safe submit | Late answers must not overwrite newer ones | `POST {status, answeredAt}`, idempotent; ended-alert error |
| End of emergency | Banner must disappear | empty `alerts` (or `state: RESOLVED`); optional "resolved" push |
| Documents | Previewer and offline | existing document id, or `url` + size/extension |
| Push payload | Routing | `data.context = "emergency"`, `notificationId`, `emergencyId`; `interruption-level` |

Android's assumed model (`id`, `alertType`, `alertSubtitle`, `description`, `siteLocation`, `clientName`, `workerStatus`, `requiresResponse`, `instructionSteps`, `documents`) is the starting point.

## 9. Android alignment

| Topic | Android branch | iOS recommendation |
|---|---|---|
| Over any screen | Separate `EmergencyActivity` | Overlay `UIWindow` |
| Banner | Home carousel only | Every screen, below the header (Android should align with design) |
| Trigger | Push context `emergency`; 10 s spike delay | Same context; no delay, hold until logged in |
| Notification actions | "I'm Safe" / "I Need Help" | Not in the iOS design; Live Activity buttons preferred (Part 2) |
| Offline | WorkManager for action submits only | Outbox for all submits |
| Model | Single alert, no `statusSetBy` | See §8 |

## 10. Follow-up PBIs

| # | PBI | Size | Depends on | Acceptance notes from the POC |
|---|---|---|---|---|
| 1 | Contract and data layer: `EmergencyService` (`service` skill), schemas, fixtures, feature flag, Mockoon routes (cross-repo) | M | Backend contract | — |
| 2 | `EmergencyAlertCenter`: state, `CacheManager`, refresh triggers (incl. right after login — F3), logout clearing, tests | M | 1 | Verify relaunch persistence on QA |
| 3 | Overlay window infrastructure: window + presenter, `mainWindow` refactor, modality and focus, hold until logged in | M (was M–L) | 2 | Port the POC approach; VoiceOver on device before closing |
| 4 | Modal UI from Hi-Fi (`figma-implement-ios`): ask / answered (worker vs client) / no-answer, instructions, documents, analytics, haptics | L | 3 | Card must scroll at large sizes even if StyleKit fonts currently don't need it |
| 5 | Global banner in the shared headers, `ISNBanner` variant, offline coexistence, flows decision, accessibility | M (was S–M) | 2 | Questions 19–21 answered first |
| 6 | Push: `NotificationType.emergency`, routing, foreground sound, time-sensitive entitlement (explicit config), Dev Menu push case | M | 2, 3 | — |
| 7 | Offline outbox: persistence, drain, pending UI | M | 2, backend | Needs copy and states from design |

PBIs 8–10 (Live Activity foundation, Live Activity UI and buttons, critical-alerts entitlement) are described in [report.md › Part 2](report.md#part-2--live-activities).

## 11. Risks

1. **No backend contract** — critical path; the shape changes the center.
2. **Cross-window VoiceOver** — implemented but unverified on a device.
3. **Banner coverage** — depends on screens using the shared headers (F2).
4. **Push permission denied** — the worker learns only on the next app open; consider the "Enable Notifications" scenario and critical alerts.
5. **Account switching** — emergency state must be cleared on every logout (done in the POC).

## 12. Open questions

**Product / design**

1. Banner on sheets and full-screen flows? *Partly answered:* right below each screen's header; flows still open (19).
2. Several alerts: summary or carousel? Auto-present the next unanswered alert?
3. Offline: copy and states for a queued status; submit failure and retry states.
4. "All clear": what the worker sees when the emergency ends.
5. Foreground push: system banner in addition to the modal?
6. Closing without answering: re-present on next open, or only via the banner?
7. Critical alerts: pursue Apple's entitlement?
8. Figma: swapped "Marked Safe / Unsafe" labels; LOFI vs Hi-Fi client-answered copy.
9. Emergency modal above App Update / Qualtrics, or should those wait? (The POC shows the modal above them.)

**New from the POC** (numbers continue after Part 2's 14–18)

19. Should full-screen flows (Toolbox Talks, Hazard Assistant, Add Quick Check) show the banner?
20. Emergency and "Currently Offline" banners stacked on Home: combined or less competing treatment?
21. At the largest text sizes the pinned banner takes ~15% of every screen: acceptable, collapse, or scroll?

**Backend**

10. Confirm or replace the assumed endpoints, including §8.
11. Mapping a VMS onsite visitor to an Empower user; one worker at two sites with alerts.
12. Push payload and interruption level; pushes for client-set status and alert end.
13. Will documents (PDFs, "sent via email only" in VMS) be exposed to Empower?

## 13. Next steps

1. Run VoiceOver and haptics on a real iPhone with the POC branch (test T23 in the smoke-test runbook).
2. Verify relaunch persistence on QA with a real account.
3. Contract session with backend (§8, questions 10–13), then update hub `docs/api-contracts.md`.
4. Design review of questions 1, 2, 19, 20, 21 with the POC screenshots.
5. Create PBIs 1–7, plus an explicit configuration PBI for the time-sensitive entitlement.

## 14. Appendix

**POC branch** `spike/ADO-407632-emergency-overlay` (never merged):

| Commit | Change |
|---|---|
| `a007b6642` | Emergency alert center + Dev Menu trigger |
| `c52f6154b` | Overlay window + `mainWindow` helper |
| `41aca9ef8` | Modal states + instructions sheet |
| `6cbf45168` | Root banner (later replaced) |
| `7042fea46` | Accessibility |
| `0223c87c2` | Fix: Dev Menu pickers |
| `6b6a644d3` | Banner below screen headers (F1) |

**Smoke tests** (27, runbook kept locally in the iOS repo, not committed): Batch A, no code — 25 tests (overlay surfaces, modal states, banner, text size, motion, labels, lifecycle); Batch B, temporary App Update forcing — 1 test; Batch C, real device — 1 test (not run).

**Screenshots in this folder:** `screenshots/` — 8 key images referenced in §5. The full set of 15 (plus 3 extras) stays with the local runbook.

**References:** Figma LOFI `4243:17185`, Hi-Fi `4462:40446` ("Live Emergency - In App" `4462:40456`, "Push Notifications" `4462:40869`, "New scenarios" `4619:26669`); Android branch `origin/feature/ADO-393906-emergency-notifications-data`.
