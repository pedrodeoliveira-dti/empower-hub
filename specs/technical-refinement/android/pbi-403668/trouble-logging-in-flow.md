# [403668] Android: Implement "Trouble Logging In?" Flow

- **PBI:** 403668 — Android: Implement "Trouble Logging In?" Flow (Mobile Engineering PBI, Approved, `V3.10.0`, PI16 S2)
- **Parent Feature:** 403549 — Empower Front End: Trouble Logging In: FAQs
- **Related:** 403861 — iOS: Implement "Trouble Logging In?" Flow
- **Platform:** Android
- **ADO Link:** https://dev.azure.com/isnsoftware/ISN/_workitems/edit/403668
- **Child tasks:** 403850 Development, 403851 Code Review, 403852 Create Test Plan, 403853 QA Test, 403854 Design Review — all generic `Task`, no `Mobile Task`
- **Written to ADO:** No — kept in the hub only, per user request
- **Refined on:** 2026-10-07

## Code grounding
- `app/.../ui/onboarding/GetStartedViewModel.kt` — `onRecoverAccountClicked()` logs `TAPPED_TROUBLE_LOGGING` and navigates straight to `LoginFragment(isRecoverLogin = true)`.
- `app/.../ui/onboarding/GetStartedFragment.kt` + `OnboardingStateConverter.kt` — the live entry point renders `OnboardingScreen`, with `onTroubleLoggingInClicked` wired to `onRecoverAccountClicked()`. `GetStartedScreen`/`toGetStartedState()` are only referenced from previews.
- `compose/.../screens/onboarding/OnboardingScreenFooterSection.kt` — `TroubleLoggingInButton`, string `getstartedscreen_trouble_logging_in`.
- `app/.../ui/auth/LoginViewModel.kt` — `startFlowToRecoverAccount()` calls `b2cWrapper.recoverAccount`; `B2CAuthResult.Cancel` → `navigateToGetStartedFragment()`.
- `app/src/main/res/navigation/main_nav_graph.xml` — `action_getStartedFragment_to_loginFragment` pops `getStartedFragment` inclusive; `loginFragment` takes `isRecoverLogin`/`isLogin` args.
- `app/.../ui/troubleverifying/*` + `compose/.../screens/troubleverifying/*` — closest existing pattern (Fragment, ViewModel, StateConverter, Screen, State, footer buttons).
- `compose/.../composables/BasicAccordion.kt` — `BasicAccordion`/`BasicAccordionHeader`; `AccordionHeaderTitle` uppercases its text.
- `compose/.../composables/topappbar/LargeTopAppBar.kt` — matches the Figma "Header / XL" (blue header, back icon, large title).
- `app/.../ui/home/phasethree/HomePhaseThreeViewModel.kt` — `onContactHostPhoneClick` uses `Intent.ACTION_DIAL` + `BaseViewModelUiEvent.CallActionIntentEvent`.
- `app/.../di/AppModule.kt` — Koin `viewModel { ... }` registrations.
- `app/src/test/.../ui/onboarding/GetStartedViewModelTest.kt` — asserts the current recover navigation.
- `compose/src/main/res/values*/strings.xml` — locales: default, `de`, `es`, `fr`, `it`, `nb`, `nl`, `pt`.
- Not found: the ISN support phone number anywhere in the Android code; no `:data`/API change; Mockoon untouched.

## Refinement draft

# [Android Template]

**Task Description:**
Create a new native "Trouble Logging In?" screen, opened from the "Trouble logging in?" link on the Get Started screen, that lists the login issues as expandable options and sends the user either to the existing B2C account-recovery flow or to ISN Support.

---

## Acceptance Criteria
- [ ] The functionality must comply with the acceptance criteria defined in the corresponding US, based on this task.
- [ ] The code must comply with established coding standards (Clean Code).

---

## Subtasks

### 1. App Module (:app)
- [ ] **Fragment/ViewModel:** Create `ui/troubleloggingin/TroubleLoggingInFragment.kt`, `TroubleLoggingInViewModel.kt` and `TroubleLoggingInStateConverter.kt`, following the `ui/troubleverifying/` pattern; register the ViewModel in `di/AppModule.kt`.
- [ ] **ViewModel:** Update `GetStartedViewModel.onRecoverAccountClicked()` to open the new screen instead of `actionGetStartedFragmentToLoginFragment(isRecoverLogin = true)` (keep the `TAPPED_TROUBLE_LOGGING` event).
- [ ] **Navigation:** Add the new fragment to `res/navigation/main_nav_graph.xml`: an action from `getStartedFragment` that keeps Get Started on the back stack, and an action to `loginFragment` with `isRecoverLogin = true` for "Change My Number" / "Tap here to change."
- [ ] **Contact Support:** Open the dialer with the ISN support number through `Intent.ACTION_DIAL` + `BaseViewModelUiEvent.CallActionIntentEvent`, same as `HomePhaseThreeViewModel.onContactHostPhoneClick`.

### 2. Compose Module (:compose)
- [ ] **Composable:** Create `screens/troubleloggingin/TroubleLoggingInScreen.kt` and `TroubleLoggingInState.kt`: `LargeTopAppBar` with back, intro text, three `BasicAccordion` items with numbered-step content, a "Change My Number" button, and a fixed "Contact Support" `ISNButton` footer. Note: `AccordionHeaderTitle` uppercases its text, but the design uses sentence case.
- [ ] **Strings:** Add the new strings to `res/values/strings.xml`, with translations in `values-pt`, `values-es`, `values-de`, `values-it`, `values-nb` and `values-fr`.

---

## Mapped Risks
- The 3rd option differs: the PBI says "My email has changed", Figma shows "I don't have access to my phone number or email on file". Confirm with PO.
- The support number +1 (800) 976-1303 doesn't exist in the Android code today. Confirm whether it's a fixed string or comes from Remote Config.
- Cancelling the B2C recovery flow calls `LoginViewModel.navigateToGetStartedFragment()`, so the user lands on Get Started, not back on this screen. Confirm the expected behavior.
- The recovery screens after "Change My Number" in Figma are the B2C-hosted pages opened by `B2CWrapper.recoverAccount`. Any visual change there is B2C policy work, outside this task.
- Figma shows an iOS call alert; on Android `ACTION_DIAL` opens the dialer with the number already filled in. Confirm whether a confirmation dialog is needed first.
- The app also ships `values-nl` (Dutch), which the PBI doesn't list.
- No analytics events are defined for the new screen or its options.

---

## Unit Tests
- Update `GetStartedViewModelTest`: the `onRecoverAccountClicked` test asserts navigation to `LoginFragment(isRecoverLogin = true)`.
- Add `TroubleLoggingInViewModelTest` for back, "Change My Number" navigation and the Contact Support dial intent (see `TroubleVerifyingViewModelTest`).

---

## Additional Notes
- Figma: https://www.figma.com/design/gajiwHvkmAeukXoGx7dCrh/293391--Trouble-Logging-In-Revamp?node-id=4205-1183
- iOS counterpart: PBI 403861. Parent Feature: 403549.

---

## Code Examples for Implementation
