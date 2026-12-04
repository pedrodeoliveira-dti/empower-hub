# API Contracts

**Real API documentation:** the ISN Stoplight project — <https://isnetworld.stoplight.io/docs/isn-empower/docs/empower/project-empower-apis>. It is the authoritative contract for the real backend; requires ISN access and is not readable by Claude from this hub (no Stoplight connector), so paste the relevant endpoint spec into the session when a task depends on it.

**Mocked routes:** `repos/Mockoon/mockoon-configs/` — this repo has no app code, only Mockoon mock-server environment exports. Real backend hostnames were not discoverable from either client repo (they come from remote config at runtime — see [architecture](architecture.md)), so Mockoon's routes are the most concrete *in-workspace* contract, but they can drift from Stoplight — Stoplight wins on conflict.

How the mock server is built (one merged file, routes prefixed by folder) and how to point each app at it: [architecture → Local development with Mockoon](architecture.md#local-development-with-mockoon). Which features use which domain, per platform: the parity table in [`docs/product/README.md`](../product/README.md#features-and-platform-parity).

## Environment: `default.json` (no prefix)

| Method | Path | Response | Consumed by |
|---|---|---|---|
| GET | `/health` | 200 `{"status":"ok"}` | Infra/health check — not called by either app's endpoint list |

## Environment: `empower/empower.json` (prefix `empower/`) — 140 routes, 27 folders (counted 2026-11-30)

This is the environment both `MyIsn.Android` (`IsnService.kt`, 118 endpoints) and `MyIsn.iOS` (`Endpoint.swift`, ~90 endpoints) actually target — nearly every domain below has a same-domain match in both apps' own endpoint lists (confirmed at the domain level; not every individual route was cross-checked one-by-one).

| Domain (Mockoon folder) | Representative routes | Consumed by |
|---|---|---|
| Profile | `GET/POST/DELETE /profile`, `/profile/photo`, `/profile/push-notification-preferences`, `/profile/deletion-request`, `/profile/feedback` | Android, iOS |
| Connections (v1/v2/v2.1) | `POST/GET /v2/connections`, `PATCH /v2.1/connections/{id}`, `GET /connections/{id}/profileImage`, `GET /connections/{id}/companyLogo`, `POST /v2/connections/profile-match`, `POST /v2/connections/isn-id-recovery` | Android, iOS |
| Visitor Connections / Visits (v1) | `GET/POST /v1/visits`, `GET/POST /v1/visits/connections`, `POST /v1/visits/{id}/check-ins`, `POST /v1/visits/{id}/check-outs`, `DELETE /v1/visits/{id}`, `PATCH /v1/visits/connections/{id}` | Android, iOS |
| Quick Checks (v1–v4) | `GET /quick-checks`, `DELETE /quick-checks/{id}`, `GET /v2/quick-checks/new/initial-parameters`, `GET /v4/quick-checks/new/additional-parameters`, `POST/GET /v4/quick-checks`, `POST /v4/quick-checks/qr-ids`, `POST /v4/quick-checks/{id}/assignment`, `POST /v4/quick-checks/{id}/copy`, `GET /v3/quick-checks/{id}/share-info`, `GET /v3/quick-checks/{id}/operator-qualifications/{oqReportId}` | Android, iOS |
| Hazard Assistant (v1) | `GET /v1/hazard-assistant/config`, `GET/POST /v1/hazard-assistant/hazard-analyses`, `GET /v1/hazard-assistant/hazard-analyses/{id}/pdf`, `POST/PUT /v1/hazard-assistant/ratings`, `POST /v1/hazard-assistant/scene-descriptions` | Android, iOS |
| ToolboxTalks (v1/v2) | `GET /v2/toolbox-talks`, `/config`, `/{id}`, `GET/POST /v2/toolbox-talks/{id}/pdf`, `POST /v2/toolbox-talks`, `POST/PUT /v2/toolbox-talks/ratings` | Android, iOS |
| Courses (v2/v3) | `GET /v2/courses`, `/v2/courses/{id}`, `POST /v2/courses/{id}/launch`, `POST /v2/courses/{id}/viewed-status`, `POST/PUT /v2/courses/ratings...`, `GET /v3/courses`, `/v3/courses/lms`, `/v3/courses/lms/categories`, `POST /v3/courses/lms/enrollments`, `/requests`, `/searches` | Android, iOS — both model the same v2→v3 LMS split |
| CourseCertificates (v2) | `GET /v2/course-certificates`, `/{id}`, `/{id}/document`, `/{id}/images/preview`, `/{id}/history` | Android, iOS |
| WorkersAcknowledgement / Acknowledgements (v1) | `GET /acknowledgements`, `/summary`, `/{id}`, `/{id}/history`, `POST /acknowledgements/{id}/acknowledgement` | Android, iOS |
| WorkerForms (v1) | `GET /worker-forms`, `/summary`, `/{id}`, `/{id}/history`, `POST /{id}/category-filters`, `/items/{itemId}/responses`, `/submissions` | Android, iOS |
| Written Programs (v1) | `GET /v1/written-programs`, `/regions`, `/opt-ins`, `GET /v1/written-programs/documents/{id}` | Android, iOS |
| Bulletins (v1) | `GET /bulletins`, `/summary`, `PATCH /bulletins/{id}`, `POST /bulletins/updates`, `GET /bulletins/documents/{id}` | Android, iOS |
| Notifications (v1/v2) | `GET /v2/notifications`, `POST /v2/notifications/acknowledgments`, `POST /notifications/push-registrations`, `POST /notifications/{id}` | Android, iOS |
| Documents (v1) | `GET/PATCH/DELETE /documents/{id}`, `POST /documents`, `GET /documents/images/{id}` | Android, iOS |
| Folders | `GET/POST/PATCH/DELETE /folders`, `/folders/{id}` | Android, iOS |
| Bookmarks (v2) | `GET/POST/DELETE /v2/bookmarks` | Android, iOS (`case bookmarks` in `Endpoint.swift`) |
| Wallet | `POST/PUT /v2/wallets/apple-passes/isn-id-cards` | **iOS only, confirmed.** Android calls `wallets/google-passes/isn-id-cards` for the same feature (Google Wallet) — **no matching Mockoon route found for the Android path.** This is a real local-dev gap: add a `google-passes` route to `empower/empower.json` if Android needs to mock this flow locally. |
| WorkReadyProfile (v1) | `GET/POST/DELETE /work-ready-profile/*` (job-titles, skills, experiences) | Not independently confirmed against either app's endpoint list — worth verifying |
| Emergency Notifications | `GET /emergency/active`, `POST /emergency/{id}/status` | Not independently confirmed against either app's endpoint list — worth verifying |
