# Product

What Empower is, who uses it, and what each feature does on each platform. Start here: every feature links to its functional doc in [`features/`](features/), which covers the real user journey, the business rules found in code, platform parity, user-facing strings and open questions for a PO.

How the apps are built and run lives in [`../engineering/`](../engineering/): [architecture](../engineering/architecture.md), [API contracts](../engineering/api-contracts.md), [observability](../engineering/observability.md), [style guide](../engineering/style-guide.md), and one current-state baseline per repo.

Everything here is grounded in the real code of `MyIsn.Android` and `MyIsn.iOS` (feature docs as of 2026-09-28); non-obvious claims cite their source file.

## What it is

**Product**: Empower (Android package `com.isn.empower`; iOS app target `Empower`), by **ISN** (ISNetworld, `isnetworld.com`).

A contractor/worker safety-and-compliance companion app. This is inferred from the code in both apps: login is Azure AD B2C via MSAL, and the feature set centers on hazard assessment, safety training and certifications, site-safety "quick checks", toolbox talks, worker forms, acknowledgements, and a digital ID ("ISN ID") that connects a user to one or more companies. No product or business documentation was found in either repo, so treat feature names as what the code calls them, not verified end-user terminology.

**Primary users**: individuals ("ISN ID" holders: workers and contractors) who connect to one or more companies, complete safety training and compliance requirements, and carry a digital ID card. A secondary "company" or "staff" perspective is implied by the connection and visitor-management flows but wasn't independently confirmed.

## Platforms

| Repo | Platform | Role |
|---|---|---|
| `MyIsn.Android` | Android (Kotlin, Jetpack Compose) | Client app |
| `MyIsn.iOS` | iOS (Swift, SwiftUI) | Client app |
| `Mockoon` | — | Local mock backend both clients can point at for local dev (not user-facing) |

No web client exists in this workspace.

## Features and platform parity

One row per feature domain found in the apps (`MyIsn.Android` `app/src/main/java/com/isn/empower/ui/`, `MyIsn.iOS` `Empower/Screens/`), backed by matching API domains in `Mockoon`. The linked feature doc has the details; this table is the cross-platform summary that `/speckit-plan`, `/speckit-finish` and the `cross-platform-reviewer` agent check parity against.

### Identity & Onboarding

| Feature | What it is | Android | iOS | Divergence |
|---|---|---|---|---|
| [Login & Onboarding](features/login-onboarding.md) | Azure AD B2C sign-in (MSAL), email verification, profile match, biometric unlock | Yes | Yes | Same auth provider both sides. Android adds a native "Trouble Logging In?" help screen between Get Started and the B2C account-recovery flow (PBI 403668, `ui/troubleloggingin/`); iOS gets the same screen under PBI 403861. Until 403861 ships, the two platforms diverge at this entry point |
| [Connections](features/connections.md) | Connect to a company via an ISN ID; status, removal, ISN ID recovery | Yes | Yes | — |
| [Visits (Visitor Management)](features/visits.md) | Visit check-in and check-out, tied to a connection | Yes (`ui/visits`, `v1/visits/*`) | Yes (`v1/visits/*` in `Endpoint.swift`) | — |
| [ISN ID Wallet](features/isn-id-wallet.md) | Digital ID card added to the device wallet | Google Wallet (`wallets/google-passes/isn-id-cards`) | Apple Wallet / PassKit (`v2/wallets/apple-passes/isn-id-cards`) | Different endpoints, as expected for native wallets. Mockoon mocks only the `apple-passes` route, a gap for Android local dev (see [API contracts](../engineering/api-contracts.md)) |

### Site Safety

| Feature | What it is | Android | iOS | Divergence |
|---|---|---|---|---|
| [Quick Check](features/quick-check.md) | Site-safety compliance check, including a QR-code flow | Yes (`v4/quick-checks/*`) | Yes (`v4/quick-checks/*`, QR reader) | Largest feature area on both platforms by endpoint count |
| [Hazard Assistant](features/hazard-assistant.md) | AI-assisted hazard scene description and analysis, with a rating step | Yes (`v1/hazard-assistant/*`) | Yes (`v1/hazard-assistant/*`) | — |

### Training & Compliance

| Feature | What it is | Android | iOS | Divergence |
|---|---|---|---|---|
| [Toolbox Talks](features/toolbox-talks.md) | Safety briefings, PDF export, ratings | Yes (`v2/toolbox-talks/*`) | Yes (`v2/toolbox-talks/*`, implied by service naming) | — |
| [Worker Forms](features/worker-forms.md) | Dynamic forms with per-item responses and submission history | Yes (`worker-forms/*`) | Yes (`worker-forms/*`) | — |
| [Written Programs](features/written-programs.md) | Regional compliance documents with opt-ins | Yes | Yes (`v1/written-programs/*` in `Endpoint.swift`) | — |
| [Acknowledgements](features/acknowledgements.md) | Required sign-offs, with history | Yes | Yes (own service under `Networking/Services/`) | — |

### Learning

| Feature | What it is | Android | iOS | Divergence |
|---|---|---|---|---|
| [Courses / LMS](features/courses-lms.md) | Training courses and an LMS integration | Yes, with a v2/v3 split (`v2/courses`, `v3/courses/lms`) | Yes, with the `lmsLibrary` flag gating v2 vs v3 | Both model the same v2→v3 LMS migration; confirm the flag and rollout state match before assuming parity |
| [Course Certificates](features/course-certificates.md) | Certificates for completed training, with history | Yes | Yes | — |

### Utility

| Feature | What it is | Android | iOS | Divergence |
|---|---|---|---|---|
| [Bulletins & Notifications](features/bulletins-notifications.md) | Push and in-app notification center | Yes (`bulletins/*`, `v2/notifications/*`) | Yes (own service) | — |
| [Documents & Folders](features/documents-folders.md) | Document management, downloadable for offline access | Yes | Yes (`folders/*`, `documents/*`) | Both also keep offline/downloaded documents locally (not network calls) |
| [Geolocation ("Fast-Track Check-In")](features/geolocation.md) | Location tracking | Yes (Radar SDK) | Yes (Radar SDK) | Same SDK both sides |
| [Bookmarks / Favorites](features/bookmarks-favorites.md) | Saving items for later | Yes (`v2/bookmarks`) | Yes, under `Screens/Tabs/Documents/Favorites/` | Same naming split on both platforms (internal "Bookmark", UI "Favorites") |

Not a user feature: both apps have a dev/debug environment switcher (Android Dev Options, iOS Dev Sandbox `#if !APPSTORE`), gated out of production and App Store builds. Pointing either app at Mockoon is covered in [architecture](../engineering/architecture.md#local-development-with-mockoon).

## Recurring feature flags worth knowing up front

- **`VisitorManagementSystemFlag`** — gates the entire Visits/VMS surface end-to-end; see [Connections](features/connections.md#related-feature-flags).
- **`PreventConnectionsWithFailureReasonFlag`** — changes whether a failed connection is `INACTIVE` or `SKIPPED`; see [Connections](features/connections.md#related-feature-flags).
- **`lms_library` / `key_learning_management_system`** — the v2→v3 Courses/LMS split; see [Courses/LMS](features/courses-lms.md).
- **`ComposeNavigationFlag`** (Android only) — a pure navigation-architecture migration flag, not a business rule; shows up throughout many ViewModels.

## Known gaps

- No confirmed business or product documentation exists in either app repo or this hub. Everything above is derived from code structure (folder names, endpoint paths, screen names), not from a PRD or design spec.
- `repos/Mockoon/mockoon-configs/mobile/isn-mobile.json` mocks a distinct route set (`v1/sso/connections`, `v1/accounts`, `v1/permissions`, `v1/quarterly-verification`, plus duplicated `hazard-assistant`/`toolbox-talks` routes) that **no consumer was found for** in either app as analyzed; see [API contracts](../engineering/api-contracts.md). It may be a legacy or other consumer, or functionality not yet wired up client-side.
- Worker Forms has no PDF/export flow, unlike every sibling compliance feature. Confirm with the PO whether that's intentional.
- No cap or expiry was found anywhere for offline-downloaded documents, certificates or acknowledgements. Confirm intended limits with the PO.
- Several PII/token logging risks exist on both platforms in non-production build variants; see [observability](../engineering/observability.md).
