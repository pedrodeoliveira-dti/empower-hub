# [407632] iOS: Emergency Notifications modal behavior

- **ADO Link:** https://dev.azure.com/isnsoftware/ISN/_workitems/edit/407632
- **Type:** Spike
- **State:** Committed
- **Area Path:** ISN\Ninja Storm
- **Iteration:** ISN\Ninja Storm\PI16 S5 (Nov 17 - Dec 2)
- **Time commitment:** 8
- **Parent:** [393906] Front End - Emergency Notifications (Feature, Approved)
- **Child:** [426093] Research (Task, In Progress)
- **Related:** [407633] Android: Emergency Notifications modal behavior (Spike, Done, same description)
- **Platform:** iOS

## Description (from Azure DevOps)

Investigate how Emergency Notifications should be triggered, displayed, managed, and dismissed across the Empower app, regardless of the user's current screen or navigation state.

The investigation should identify the technical approach required to support a globally accessible emergency notification modal, persistent banner, synchronized worker status, and reliable backend communication across the app.

The outcome should provide a recommended architecture, identify technical limitations and dependencies, and define the implementation requirements for subsequent PBIs.

### Questions to answer

- **Display over any screen:** how to open the modal on top of any screen, including screens with their own modals, bottom sheets or full-screen flows, within the current navigation architecture.
- **Trigger:** how the app learns about an alert (push, realtime connection, check on app open) in foreground, background and when the app is closed, and how opening from a push lands on the modal.
- **Global state:** where the active alert and the worker's status live so the modal, the banner and the instructions screen stay in sync, including after the app restarts.
- **Persistent banner:** how to render one banner across all screens without each screen implementing it.
- **Offline:** whether a status chosen offline can be queued and sent later, and what that requires.
- **Several alerts:** what the chosen approach implies if more than one alert is active.
- **Accessibility:** focus and screen-reader behavior when the modal opens over another screen.

## References

- [Emergency Notifications Figma (LOFI, linked from ADO)](https://www.figma.com/design/0DFWTldB7pqaZkKuZoW9Um/389878--Emergency-Notifications?node-id=4243-17185&m=dev)
- Figma Hi-Fi (Dev Handoff page): section `4462:40446` ("Live Emergency - In App" `4462:40456`, "Push Notifications" `4462:40869`, "New scenarios" `4619:26669`)
- Android prior art: `MyIsn.Android` branch `origin/feature/ADO-393906-emergency-notifications-data` (not merged)
- Figma LOFI Live Activity mockup: section `4293:13148` ("Live Emergency - Lockscreen and Island iOS Components"); VMS sender form: frame `4300:37702`
- Part 2 inputs (shared in chat, not stored in the hub): the earlier "Spike: Live Activities for Empower" (2026-08-31) and the "Investigação - LiveActivities" question list (sections 1–8)

## Pull history

| Date | Filter used | State at time of pull |
|---|---|---|
| 2026-11-25 | direct ID fetch (407632) | Committed |
