# PBI 405695: Android: Improve Online Training Experience

**Azure DevOps**: https://dev.azure.com/isnsoftware/ISN/_workitems/edit/405695
**Status**: Draft
**Work item**: Mobile Engineering PBI · Committed · `ISN\Ninja Storm\PI16 S2 (Oct 6 - Oct 19)` · Tag `V3.10.0` · Effort 3 · Product: Empower - Training/LMS
**Related**: Parent Feature [406661](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/406661) (Empower Front End - Enhancements PI16) · Predecessor Spike [399446](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/399446) (Done) · Child tasks 406672 Development, 406673 Code Review, 406674 QA Test, 406675 Create Test Plan, 406676 Design Review
**Reference branch**: `MyIsn.Android` `origin/spike/online-training-experience-investigation`. Per the PBI's Technical Notes comment (2026-09-30), port the changes item by item and do not merge the branch, because it also contains spike work outside this PBI.

## Scope

| Repo | Impact | Why |
|---|---|---|
| MyIsn.Android | **Impacted** | All work is in the in-app course launcher and how the app resumes from the background |
| MyIsn.iOS | No impact (out of scope) | The PBI is Android-only. iOS parity has not been assessed; see Cross-Platform Consistency Notes |
| Mockoon | No impact | No API contract change. Course content is served by the LMS host and is not mocked |

## Summary

On Android, online training courses that open inside Empower are unreliable. After a phone call or a Home press they seem to close. They render as fixed desktop pages, can't be zoomed, and can't play video fullscreen. After a lost connection they can get stuck with no way to recover. This PBI fixes all of that: courses survive interruptions, fit the phone, support pinch-zoom and fullscreen video, recover from in-app crashes, and offer **Retry** / **Cancel** when the connection is lost. Spike 399446 recommended improving the existing in-app web experience rather than building a native course player.

## User Story / Problem Statement

As a worker taking a required online training course in Empower on Android, I want the course to stay where I left it after interruptions, fit my screen, and let me recover from errors, so that I can finish required training on my phone without losing my place.

Problems observed (from the PBI description and Technical Notes):

1. After a phone call or a Home press, reopening Empower from the launcher puts the Home screen on top of the course. Users think the course has closed.
2. Courses render as fixed desktop pages because the mobile launch link turns off the course's own resizing.
3. Course content can't be zoomed or fit to the screen.
4. The fullscreen button on course videos does nothing, especially in courses that open in a popup.
5. The app's own course screen has crash and leak points: there is no recovery when the web renderer is killed, popups are never cleaned up, and server errors are treated as a successful load.
6. When the connection drops, the course shows a "communication with the server has been lost" alert. Acknowledging it can leave the course unusable, with no way to reload it.

## Acceptance Criteria

S1–S14 come from the PBI's Acceptance Criteria; the wording is lightly tightened but the intent is unchanged. S11a is new and covers the remote-config flag decided in Clarifications. S15–S19 come from PBI description item 5 and the Technical Notes, which have no PBI scenario, and were accepted in Clarifications.

### Interruption and restore

**S1: Course is restored after backgrounding**
- Given a course is open
- When the user presses Home and then reopens Empower from the launcher icon
- Then the same course is displayed at the point where the user left it
- And the user is not taken to the Home or Training Details screen

**S2: Course is restored after a phone call**
- Given a course is open
- When the user receives a phone call and then ends it
- Then the course is still open at the point where the user left it

**S3: Video resumes after backgrounding**
- Given a video is playing in a course
- When the app is briefly backgrounded and then reopened
- Then the video can continue from the position where it was interrupted, without restarting from the beginning (whether playback resumes automatically: OQ-6)

### Layout and zoom

**S4: Course fits the phone screen**
- Given a course that supports resizing
- When the course is opened on a phone
- Then the course content fits the available screen width
- And a fixed desktop layout is not shown

**S5: Course adjusts to device orientation**
- Given a course is open
- When the device is rotated
- Then the course content adjusts to the new orientation

**S6: Pinch-to-zoom**
- Given course content is displayed
- When the user pinches
- Then the content zooms in and out
- And the page can be scrolled while zoomed
- And no on-screen zoom buttons are shown

### Fullscreen video

**S7: Enter fullscreen video**
- Given a course contains a video with a fullscreen option
- When the user taps the fullscreen button
- Then the video fills the available screen
- And the app toolbar and the system bars are hidden

**S8: Fullscreen video in a standard course**
- Given a course opened normally contains a video with a fullscreen option
- When the user enters fullscreen
- Then the video is displayed fullscreen

**S9: Fullscreen video in a popup course**
- Given a course opened in a popup contains a video with a fullscreen option
- When the user enters fullscreen
- Then the video is displayed fullscreen

**S10: Exit fullscreen video with Back**
- Given a video is playing fullscreen
- When the user presses Back
- Then fullscreen ends
- And the user is back in the course
- And the course is not closed

### Connection lost

**S11: Retry option appears when the connection is lost**
- Given a course is open
- When the device stays offline long enough for the course's connection-lost error to trigger
- Then the app shows a dialog titled **"Failed to load training"** with the message **"Looks like you're offline. Establish internet connection and try again."** and the buttons **Retry** and **Cancel** (Cancel closes the course)
- And the course's default connection-lost alert is not shown

**S11a: Connection-lost handling can be turned off remotely**
- Given the connection-lost handling has been turned off through remote configuration
- And a course is open
- When the device stays offline long enough for the course's connection-lost error to trigger
- Then the course's default connection-lost alert is shown, as in the current release
- And the app's Retry/Cancel dialog is not shown

**S12: Retry reloads the course once the connection is back**
- Given the connection-lost dialog is shown
- And the device is back online
- When the user taps **Retry**
- Then the course reloads

**S13: Exit closes the course from the connection-lost dialog**
- Given the connection-lost dialog is shown
- When the user taps **Cancel**
- Then the course is closed

**S14: The course's own dialogs are preserved**
- Given a course shows one of its own standard dialogs, such as Captivate's **"Resume Presentation?"**
- When the dialog is triggered
- Then the course's dialog is shown as usual
- And the connection-lost handling does not replace it or interfere with it (known limitation: OQ-7)

### Hardening and non-regression

**S15: Course recovers when the in-app browser engine stops**
- Given a course is open
- When the system stops the component that renders the course, for example under memory pressure
- Then the course reloads instead of the screen closing or the app crashing
- And if this keeps happening (the limit is set in `plan.md`), the user sees an error message and can leave the course instead of reloading endlessly

**S16: Server error while loading a course shows an error**
- Given the user launches a course
- When the course host answers the course page request with an error
- Then the app shows its course error message instead of a blank page or a raw error page

**S17: Email and phone links in a course open the device app**
- Given course content contains an email or phone link
- When the user taps it
- Then the device's email or phone app opens
- And the course stays open in Empower

**S18: Other ways into the app are unaffected**
- Given Empower is not showing a course
- When the user opens Empower from the launcher icon, a push notification, or a deep link, or after signing in or restarting the app
- Then the user lands on the same screen as in the current release

**S19: Closing a course works as before**
- Given a course is open and not in fullscreen
- When the user closes the course (the close action or Back)
- Then course progress is saved as in the current release
- And the user returns to the screen they launched the course from

## Third-Party Contract Impact

- **Empower API / Mockoon: no change.** Courses are still launched through the existing course-launch request (Mockoon `empower/empower.json` already mocks `POST /v2/courses/{id}/launch`, per `docs/api-contracts.md`). No Mockoon update is needed.
- **Client-side change to the launch link.** The backend adds `forceFrameset=true` to mobile launch links, which makes ISN's course script (`Quiz.js`) turn off resizing. The app will remove that parameter before opening the link (S4). This is not an API shape change, and older installed app versions keep their current behavior, so there is no compatibility risk to them. It does change how the backend's link is used, so the backend/LMS owners need to agree to it (OQ-4).
- **Reloading the launch link.** Retry (S12) reloads the current course page and crash recovery (S15) reloads the launch link already in hand. Neither calls the launch API again; that was decided in Clarifications, and `plan.md` D3 has the detail. Whether the link is single-use or time-limited is still unconfirmed (OQ-3); QA verifies the behavior on the reference courses.
- **Course content is third-party or ISN content** (SCORM players such as Adobe Captivate, ISN `Quiz.js`) served by the LMS host. The app does not modify it, and behavior varies by course: some custom video players have no fullscreen button, and resizing support differs between courses.

## Cross-Platform Consistency Notes

- **Android only.** The equivalent iOS screen (`LaunchCourse/Course/LaunchCourseView`, per `docs/features/courses-lms.md`) has not been checked for the same problems. Once this ships, Android will have a Retry/Cancel connection-lost dialog and fullscreen video in popups, and iOS may behave differently. Whether to assess iOS parity is OQ-9.
- When this ships, note the divergence in the Courses row of `docs/cross-platform-flows.md` (at PR time, not now).
- Both platforms already save progress on exit through the same JS call (`Control.TriggerLegacyReturnToLMS()`, per `docs/features/courses-lms.md`), so S19 must not change that call.

## Security and Privacy Notes

- No change to authentication, or to which data the course receives.
- Only email and phone links may leave the app (S17); every other external link behaves as it does today.
- Course launch links may carry session parameters. Never write a launch link, a URL query string, or course page content to logs or analytics (never-log list, constitution §7).
- Popup windows opened by a course stay inside the course screen and are cleaned up when the course closes.

## Out of Scope

- A native (non-web) course player. Spike 399446 evaluated it and did not choose it.
- Failures inside the course content itself, such as course scripts or custom video players without a fullscreen button.
- Backend changes, including having the server stop adding `forceFrameset=true`.
- MyIsn.iOS and Mockoon.
- Spike-branch work this spec does not list, including the connectivity snackbar in the branch's last commit (Clarifications).
- Restoring a course after Android has terminated the app process (OQ-5).
- Changes to how the LMS stores course progress.

## Clarifications

Recorded 2026-10-14 by `/speckit.clarify`, answered by Pedro de Oliveira.

| # | Decision |
|---|---|
| OQ-1 | S15–S19 are accepted as acceptance criteria. The spike's connectivity snackbar is out of scope. |
| OQ-2 (copy) | Dialog title is "Currently Unavailable", the message is "This is unavailable while offline. Please try again later.", and the buttons are **Retry** and **Exit**. The text comes from the image attached to the PBI; the button labels follow the PBI's AC. **Superseded 2026-10-19 (Pedro de Oliveira):** use the iOS course offline alert's copy and buttons instead: "Failed to load training" / "Looks like you're offline. Establish internet connection and try again." / **Retry** and **Cancel**. This reuses the existing translated `:compose` strings, so the translation part of OQ-2 below no longer applies. |
| OQ-3 (approach) | Retry and crash recovery reload the same launch link, as on the spike branch, without calling the launch API again. We accept the risk; QA verifies it on the reference courses and escalates if the link turns out to be single-use. |
| OQ-12 | Only the connection-lost handling (S11–S14) sits behind a remote-config flag; see S11a. Everything else ships without a flag, and S18 covers the app-wide resume change. |

## Open Questions

Each question has a proposed default, which applies only if nobody answers before `/speckit.plan`.

| # | Question | Owner | Proposed default |
|---|---|---|---|
| OQ-2 | Who provides translations of the connection-lost dialog copy for every language the app supports? | PO / Localization | **Blocking for release, not for development.** English is used until translations arrive; no translation is invented |
| OQ-3 | Backend still needs to confirm whether the launch link is single-use or time-limited (the approach itself is decided, see Clarifications). | Backend / LMS | Non-blocking; QA verifies |
| OQ-4 | Is it safe for the app to remove `forceFrameset=true` from launch links? Does any course type or backend behavior depend on it? | Backend / LMS | Remove it, pending confirmation |
| OQ-5 | If Android terminates Empower in the background (a long call, low memory), should the course reopen? | PO | Out of scope; the user returns to the app as today |
| OQ-6 | S3: does the video resume automatically on return, or does it keep its position until the user taps play? | PO | Position kept; the user resumes manually |
| OQ-7 | The Technical Notes describe a known limitation: for a few seconds after any failed request to the course host, the connection-lost handling hides every course alert, which could swallow a real "course finished" alert. Is that acceptable against S14? | PO / Tech lead | Acceptable only if S14 passes on the reference courses (OQ-10); the S11a flag is the rollback |
| OQ-8 | While a course is open, what should happen when the user taps a push notification or a deep link? | PO | Same as the current release |
| OQ-9 | Should a follow-up PBI assess the same problems on iOS? | PO | Raise a follow-up assessment item |
| OQ-10 | Which reference courses and environment/accounts will QA use? Needed: a Captivate course with "Resume Presentation?", a popup course, a course with a fullscreen video, and a course that supports resizing. This feeds Create Test Plan task 406675. | QA / PO | **Blocking for validation** |
| OQ-11 | Does the connection-lost dialog need its own design (Design Review task 406676), or can it reuse the app's standard dialog? | Design | Reuse the standard app dialog (`docs/style-guide.md`) |
| OQ-13 | Should renderer crashes, connection-lost events, or retries be reported (non-fatal crash report or analytics)? | PO / Tech lead | No new reporting |
| OQ-14 | Should the connection-lost flag (S11a) default to on or off at release? | PO / Tech lead | On, with remote off as the rollback | opa teste
