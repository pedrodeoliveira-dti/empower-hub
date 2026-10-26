# Tasks: 403668 Android: Implement "Trouble Logging In?" Flow

**Approval Status**: Approved
**Approved By**: pedrodeoliveira-dti
**Approved At**: 2026-10-07
**Approval Notes**: Approved as written. The user chose to implement in MyIsn.Android's working tree with `master` checked out and no branch created yet. Changes stay uncommitted, so no commit lands on `master`; T01 stays open, and `feature/403668-trouble-logging-in-flow` must be created (it carries the uncommitted changes) before any commit.

Source: `plan.md` (Approved 2026-10-07) in this folder. Every "Step N" below refers to that plan's build walkthrough — the plan holds the full detail (string table, State fields, navigation XML rules); these tasks only order and gate the work.

## MyIsn.Android

Paths are relative to `MyIsn.Android/`. `compose/...` = `compose/src/main/java/com/isn/empower/compose/`; `app/...` = `app/src/main/java/com/isn/empower/`; `app-test/...` = `app/src/test/java/com/isn/empower/`.

### Setup

- [ ] **T01 — Branch.** `feature/403668-trouble-logging-in-flow` is checked out, cut from up-to-date `master` (the user creates it). Implementation does not start on `master`.

### :compose — foundations (plan Steps 1–5)

- [x] **T02 — English strings.** Add every key from plan Step 1 to `compose/src/main/res/values/strings.xml`, grouped under one `<!-- Trouble Logging In -->` comment. Reuse `getstartedscreen_trouble_logging_in` for the title; mark `trouble_logging_in_support_phone_number` `translatable="false"`.
  *Done when:* keys compile, and the `%1$s` placeholders match the plan.
- [x] **T03 — UI model.** Create `compose/.../screens/troubleloggingin/model/TroubleLoggingInIssue.kt` with entries `DID_NOT_RECEIVE_CODE`, `PHONE_NUMBER_CHANGED`, `NO_ACCESS_TO_PHONE_OR_EMAIL`.
- [x] **T04 — State.** Create `compose/.../screens/troubleloggingin/TroubleLoggingInState.kt` with the fields from plan Step 3: `expandedIssue`, `onBackClick`, `onIssueClick`, `onChangeMyNumberClick`, `onContactSupportClick`. No default values.
- [ ] **T05 — `NumberedStepsCard`.** Create `compose/.../screens/troubleloggingin/composables/NumberedStepsCard.kt` per plan Step 4, with a private preview. Map tokens from Figma nodes `4439:4181` / `4264:5091` with the repo's `figma-to-compose` skill.
  *Done when:* the preview matches Figma using only `IsnColors`/`EmpowerTypography`/`Spacing`/`Radius` tokens (no `Dimens.kt`, no raw colors).
- [ ] **T06 — Screen.** Create `compose/.../screens/troubleloggingin/TroubleLoggingInScreen.kt` per plan Step 5:
  - `LargeTopAppBar`, the subtitle, three `IssueAccordion`s built on `BasicAccordion` with a local header, and the sticky `ISNButton` PRIMARY footer.
  - Topic bodies with `LinkAnnotation` links and bold spans.
  - `TestTagState(origin = "TroubleLoggingInScreen")` tags, plus accordion `Role.Button` + `stateDescription` + 48dp header.
  - Previews for 4 scenarios.

  `BasicAccordion.kt` stays unmodified.
  *Done when:* all 4 previews render and match Figma frames `4205:1183` (collapsed), `4439:4181`, `4264:5091` and `4275:5665`.
  *Implementation note (2026-10-07):* T05 and T06 are written and `:compose` compiles. They stay open until someone renders the previews (Android Studio or a device) and compares them with Figma. Two deviations from the plan:
  - Both buttons use `ic_icons_global_phone`, whose path is identical to the Figma asset, instead of `ic_phone_20px`.
  - The accordion header draws `ic_chevron` with `contentDescription = null` instead of the shared `ChevronIcon`, which TalkBack announces as "Chevron Icon".

### :app — analytics and navigation prerequisites (plan Steps 9–10)

These come before the ViewModel tests because the tests compile against the generated SafeArgs `Directions` and the new analytics entry.

- [x] **T07 — Analytics screen name.** In `app/.../ui/util/FirebaseHelper.kt` → `AnalyticsScreenTagName`, add `TROUBLE_LOGGING_IN("Trouble Logging In")` right before `TROUBLE_VERIFYING_EMAIL`. The name and value are provisional (OQ-7).
- [x] **T08 — Nav graph.** In `app/src/main/res/navigation/main_nav_graph.xml`:
  - Add the `troubleLoggingInFragment` destination in region (T), with `action_troubleLoggingInFragment_to_loginFragment` (4 anims, `popUpTo="@id/getStartedFragment"`, `popUpToInclusive="true"`).
  - Add `action_getStartedFragment_to_troubleLoggingInFragment` inside `getStartedFragment` (4 anims, no `popUpTo`).

  *Done when:* SafeArgs generates `TroubleLoggingInFragmentDirections` and the new `GetStartedFragmentDirections` action.

### :app — ViewModel, test-first (plan Steps 6–8)

- [x] **T09 — Write `TroubleLoggingInViewModelTest`** at `app-test/.../ui/troubleloggingin/TroubleLoggingInViewModelTest.kt`, following `.claude/rules/testing-viewmodel.md`. It covers the 7 cases in the plan's test plan: issue expand / collapse / switch, Change My Number Directions, Back, `ACTION_DIAL` `CallActionIntentEvent` (pattern: `HomePhaseThreeViewModelTest.kt:5029`), and the analytics screen name. Use the repo's `add-tests` skill.
  *Done when:* the test compiles and fails only because the ViewModel doesn't exist yet or is incomplete.
- [x] **T10 — Implement `TroubleLoggingInViewModel`** at `app/.../ui/troubleloggingin/TroubleLoggingInViewModel.kt` per plan Step 6, using the standard regions and the `SUPPORT_PHONE_NUMBER` constant.
  *Done when:* T09 passes.
- [x] **T11 — StateConverter.** Create `app/.../ui/troubleloggingin/TroubleLoggingInStateConverter.kt` per plan Step 7 (`collectAsStateWithLifecycle()`, method references).
- [x] **T12 — Fragment.** Create `app/.../ui/troubleloggingin/TroubleLoggingInFragment.kt` per plan Step 8 (`BaseFragmentCompose`, `by viewModel()`, one-line `GetContent()`).
- [x] **T13 — DI.** In `app/.../di/AppModule.kt`, add `viewModel { TroubleLoggingInViewModel() }` next to `TroubleVerifyingViewModel`.

### :app — entry point switch, test-first (plan Step 10)

- [x] **T14 — Update `GetStartedViewModelTest`** (`app-test/.../ui/onboarding/GetStartedViewModelTest.kt`): the `onRecoverAccountClicked` test asserts `Directions(actionGetStartedFragmentToTroubleLoggingInFragment())` and still verifies `TAPPED_TROUBLE_LOGGING`.
  *Done when:* it fails against the current code.
  *Implementation note (2026-10-07):* the red run before T15 was cut off when the session ended, so the failure was never actually observed. After T15 the test passes (10/10 in the class).
- [x] **T15 — Switch `GetStartedViewModel.onRecoverAccountClicked()`** (`app/.../ui/onboarding/GetStartedViewModel.kt`) to the new action, keeping the Firebase event and the method name.
  *Done when:* T14 passes.

### Translations (plan Step 11, OQ-9 decision)

- [x] **T16 — Draft translations.** Add every non-`translatable="false"` key from T02 to `compose/src/main/res/values-{pt,es,de,it,nb,fr}/strings.xml`, keeping `%1$s` intact. Put each group under `<!-- FIXME: PBI 403668 — draft translations, pending native-speaker review -->` so it can't ship unreviewed. `values-nl` is not touched (OQ-8).
  *Superseded 2026-10-07:* the user's translation table replaces the drafts. All 8 locales (including `values-nl`) are generated from it, and a script confirmed every string matches the table exactly (21 keys × 8 locales = 168, 0 mismatches). The table row `noAccess.call` is held back pending OQ-5. Only the two `a11y_trouble_logging_in_*` strings remain drafts, behind a `FIXME` marker.

### Validation

Commands come from `/speckit.review` Stage 1. Run them from `MyIsn.Android/`.

- [x] **T17 — Lint:** `./gradlew ktlintCheck detekt` passes.
- [x] **T18 — Unit tests:** `./gradlew test` passes, including T09 and T14.
- [x] **T19 — Build:** `./gradlew assembleInternalDebug` succeeds.
- [ ] **T20 — Manual smoke** on a device: the 8 checks in the plan's test plan (AC 1–4, dialer, B2C cancel/complete back stack, TalkBack, 6 locales). Record the real results and screenshots with `/speckit.validate`; never mark this done from memory.

### Before PR — not blocking implementation

- [ ] **T21 — Open Questions.** Get PO answers for OQ-1 to OQ-8. If an answer differs from the plan default, update the copy and translations (and reset `plan.md` to Pending if the change is material).
- [ ] **T22 — Translation review.** A native speaker reviews the T16 drafts; apply the fixes and remove the `FIXME` markers. *Since 2026-10-07 only the two `a11y_trouble_logging_in_expanded`/`_collapsed` strings per locale need this; every other string comes from the translation table.*

## Cross-cutting (this hub)

- [x] **T23 — `docs/cross-platform-flows.md`:** extend the "Login / Onboarding" row's divergence note — Android adds a native Trouble Logging In screen in front of the B2C recovery flow (PBI 403668); iOS gets the same under PBI 403861. Until iOS ships, note the temporary divergence.
- `docs/api-contracts.md`: no task — no third-party contract shape changes.
