---
name: product-context
description: Use when analyzing or implementing a change that may affect more than one repo.
---

# Product Context Skill

## Repositories

Real paths live in `workspace.config.json` at this hub's root — read `repos.<repo>.path` from there rather than assuming `../<repo>`. Confirm a repo is actually present with `ls <path>` before analyzing it.

## Core rule

Before implementing or analyzing a change, identify which repos are actually affected. Don't assume something without checking `docs/product/README.md` (features and platform parity) and `docs/engineering/api-contracts.md` for that journey.

## Cross-platform checklist

For any change, check:

- **Contract**: the ISN API route it uses (Stoplight is authoritative; `docs/engineering/api-contracts.md`) and the Mockoon route that must mirror it
- **Third-party SDKs** actually integrated (per each `docs/engineering/<stack>-current-state.md`): e.g. MSAL / Azure AD B2C, Jumio, Radar, Firebase (Remote Config, Analytics, Crashlytics), Google / Apple Wallet
- **State**: auth/session and biometric unlock, company connections and the ISN ID, offline-downloaded documents and certificates
- **Sensitive flows** (see `security-review`): login/Jumio, ISN ID wallet, geolocation, certificates, worker forms
- **Analytics events and PII-carrying fields** (see `docs/engineering/observability.md`)
- **User scope**: workers/contractors vs. a company or staff perspective; all 8 app locales for new copy
- **Feature flags**: the same Remote Config key on both apps (see `add-cross-platform-feature-flag`)
- **Tests**, per platform
- **Rollout/implementation order**, including app versions in the field that won't update
- **UI-visible changes**: conformance to `docs/engineering/style-guide.md`

## Third-party contract rules

- Prefer additive changes. Don't remove/rename a field either client depends on without confirming both.
- Document any contract change in the feature's own spec (the work item's `description/spec.md`, and its plan's Third-Party Contract Changes).

## Observability rules

Never log secrets, tokens, authorization headers, payment data, or PII, on either platform. Reference `docs/engineering/observability.md` for the concrete masking rules that exist today.

## Implementation rule

For cross-platform changes:

1. Run `/orchestrate-feature` first if this hasn't happened yet.
2. Confirm/define the third-party contract before either client starts.
3. One work item per stack; implement each with `/speckit-implement`.
4. Add/adjust observability per platform.
5. Validate each work item independently (`/speckit-smoke-tests`, then `/speckit-finish`).
6. `/speckit-pull-request` per work item, only after explicit confirmation.
