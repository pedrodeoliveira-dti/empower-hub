# Plan: 403668 Android: Implement "Trouble Logging In?" Flow

**Approval Status**: Approved
**Approved By**: pedrodeoliveira-dti
**Approved At**: 2026-10-07
**Approval Notes**: Approved in session, with the formal path to `/speckit.tasks` chosen over a direct-implementation override. Decision on OQ-9: Claude drafts the pt/es/de/it/nb/fr translations during implementation; every draft string stays flagged as pending native-speaker review before the PR. The user creates the feature branch in MyIsn.Android. **2026-10-07 — copy source changed:** the user supplied the translation table `Strings_For_Translations_TroubleLoggingIn_2026-10-07 2(Translations).csv` (cp1252, 22 rows × EN/pt-BR/es/fr/nl-NL/de-DE/it-IT/nb-NO) as the source of truth. All copy and translations are now generated from it and verified as an exact match; this supersedes the Step 1 string table and the Claude drafts. Consequences:
- String keys mirror the table keys (e.g. `noCode.optInTip` → `trouble_logging_in_no_code_opt_in_tip`).
- The table holds full sentences with no bold markup. The Figma bold spans are restored through per-locale `*_bold_part` substrings (OQ-10); the sentences themselves stay identical to the table. Links are kept: "tap here to change." is appended after the tip, and the phone number goes into `%1$s`.
- `noAccess.call` is not added because Android has no call dialog (OQ-5).

**Sources**: [ADO PBI 403668](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/403668) (description + 4 AC scenarios) · [Figma flow](https://www.figma.com/design/gajiwHvkmAeukXoGx7dCrh/293391--Trouble-Logging-In-Revamp?node-id=4205-1183) · technical refinement [`ADO-403668-trouble-logging-in-flow.md`](../../technical-refinement/ADO-403668-trouble-logging-in-flow.md). No `spec.md` exists yet — this plan was built straight from the PBI's acceptance criteria at the user's request; run `/speckit.specify` if a formal spec is needed before `/speckit.tasks`.

## Cross-Platform Summary

Today the "Trouble logging in?" link on the Get Started screen jumps straight into the Azure AD B2C account-recovery flow. This PBI inserts a new native **Trouble Logging In** screen in between: a large blue header, a short prompt, three expandable help topics ("I didn't receive a code", "My phone number has changed", "I don't have access to my phone number or email on file"), a "Change My Number" action that opens the existing B2C recovery flow, and a sticky "Contact Support" button that opens the phone dialer. It is UI, navigation and strings only — no API, no `:data` change, no Mockoon change, and the B2C recovery policy itself is untouched. iOS ships the same screen under its own PBI (403861); copy, option list and support number must stay aligned with it.

## Per-Repo Plan

### MyIsn.Android Plan

Branch: `feature/403668-trouble-logging-in-flow`, cut from an up-to-date `master` (local `master` was 5 commits behind `origin/master` on 2026-10-07 — pull first).

**Affected code areas:**

| Module | File | Change |
|---|---|---|
| `:compose` | `screens/troubleloggingin/TroubleLoggingInScreen.kt` | **New** — screen, private sub-composables, previews |
| `:compose` | `screens/troubleloggingin/TroubleLoggingInState.kt` | **New** — State data class |
| `:compose` | `screens/troubleloggingin/model/TroubleLoggingInIssue.kt` | **New** — enum of the 3 help topics |
| `:compose` | `screens/troubleloggingin/composables/NumberedStepsCard.kt` | **New** — bordered card with numbered steps |
| `:compose` | `res/values*/strings.xml` (default + `pt`, `es`, `de`, `it`, `nb`, `fr`) | **Update** — new strings |
| `:app` | `ui/troubleloggingin/TroubleLoggingInViewModel.kt` | **New** |
| `:app` | `ui/troubleloggingin/TroubleLoggingInStateConverter.kt` | **New** |
| `:app` | `ui/troubleloggingin/TroubleLoggingInFragment.kt` | **New** |
| `:app` | `ui/onboarding/GetStartedViewModel.kt` | **Update** — `onRecoverAccountClicked()` destination |
| `:app` | `res/navigation/main_nav_graph.xml` | **Update** — new destination + 2 actions |
| `:app` | `di/AppModule.kt` | **Update** — ViewModel registration |
| `:app` | `ui/util/FirebaseHelper.kt` (`AnalyticsScreenTagName`) | **Update** — new screen entry |
| `:app` test | `ui/troubleloggingin/TroubleLoggingInViewModelTest.kt` | **New** |
| `:app` test | `ui/onboarding/GetStartedViewModelTest.kt` | **Update** |

Package name `troubleloggingin` mirrors its sibling `troubleverifying`.

**Deliberate deviations from the repo's `create-feature-screen` scaffold** (read `MyIsn.Android/.claude/skills/create-feature-screen/SKILL.md` for the full pattern):

- **No `ScreenWrapper`, `ScreenEvent`, `ScreenRoute` or Compose `NavigationScreen` entry.** Those exist only for features hosted in a Compose NavHost behind `ComposeNavigationFlag`. Every pre-login screen (`getStartedFragment`, `loginFragment`) and the closest sibling (`TroubleVerifyingFragment`) is XML-nav only, and there is no pre-login NavHost to register into. Navigation therefore uses `BaseViewModel.navigationEvent` — the documented channel for Fragment/SafeArgs navigation in `.claude/rules/viewmodel.md`.
- **No `DialogType` / `GenericDialog`** — the screen shows no dialogs (unless OQ-5 says otherwise).
- **No `AnimatedFullScreenLoading`** — nothing loads; all content is static strings.

**Data & API layer:**

- None. No endpoint, DTO, Repository or UseCase change; `:data` is untouched.
- DI: one line in `AppModule.kt`, next to `viewModel { TroubleVerifyingViewModel() }` (alphabetical): `viewModel { TroubleLoggingInViewModel() }` — no constructor args.

**Presentation & UI — build walkthrough (in coding order):**

**Step 1 — Strings (`:compose/src/main/res/values/strings.xml`).** Add the English strings first so previews render real copy. Bold and link segments are separate strings injected through `%1$s`, so translators can move them inside the sentence. The English below fixes obvious Figma typos ("If don't have", "acccess", "bellow", "in not working") — confirm final copy (OQ-6).

| Key | English |
|---|---|
| *(reuse)* `getstartedscreen_trouble_logging_in` | Trouble logging in? — screen title, already translated in every locale |
| `trouble_logging_in_subtitle` | Help us understand your current situation: |
| `trouble_logging_in_no_code_title` | I didn't receive a code |
| `trouble_logging_in_no_code_description` | If you haven't received a code, check whether any of the topics below may be affecting delivery: |
| `trouble_logging_in_no_code_step_1` | Ensure you're using the right number you signed up with initially. If you don't have access to your old number, %1$s |
| `trouble_logging_in_no_code_step_1_link` | Tap here to change. |
| `trouble_logging_in_no_code_step_2` | Ensure you are opted in to text messages from us. Search your text messages for the word Empower and %1$s |
| `trouble_logging_in_no_code_step_2_bold` | reply "Start" to receive messages again. |
| `trouble_logging_in_no_code_step_3` | When logging in, you can select to receive the code by text message or email. If it's not working through text, %1$s. This will come to the recovery email you entered when signing up initially. |
| `trouble_logging_in_no_code_step_3_bold` | please attempt the email option |
| `trouble_logging_in_no_code_step_4` | Check the spam folder in your messages. |
| `trouble_logging_in_no_code_step_5` | Check your Wi-Fi or mobile data connection. |
| `trouble_logging_in_no_code_step_6` | If still having issues, close the app, wait 5 minutes, and attempt again. |
| `trouble_logging_in_phone_changed_title` | My phone number has changed |
| `trouble_logging_in_phone_changed_description` | In order to access your account you will need to update your phone number using the button below: |
| `trouble_logging_in_change_my_number` | Change My Number |
| `trouble_logging_in_phone_changed_steps_title` | These are the steps you will need to follow there: |
| `trouble_logging_in_phone_changed_step_1` / `_step_1_bold` | %1$s that was previously associated with your Empower account. / Enter your old mobile number |
| `trouble_logging_in_phone_changed_step_2` / `_step_2_bold` | %1$s that you used to sign up for your Empower account. / Enter the email address |
| `trouble_logging_in_phone_changed_step_3` / `_step_3_bold` | %1$s to link it to your Empower account. / Enter your new mobile number |
| `trouble_logging_in_no_access_title` | I don't have access to my phone number or email on file (OQ-1) |
| `trouble_logging_in_no_access_description` | If you are unable to receive a code due to no longer having access to your email and phone number: |
| `trouble_logging_in_no_access_support` | Please contact ISN's support team at %1$s to assist with updating your account. |
| `trouble_logging_in_support_phone_number` | +1 (800) 976-1303 — `translatable="false"` (OQ-2) |
| `trouble_logging_in_contact_support` | Contact Support |
| `a11y_trouble_logging_in_expanded` / `a11y_trouble_logging_in_collapsed` | Expanded / Collapsed — accordion `stateDescription` |

Translations for `values-pt`, `values-es`, `values-de`, `values-it`, `values-nb`, `values-fr` are added in Step 11, once the English copy is final.

**Step 2 — UI model (`model/TroubleLoggingInIssue.kt`, `:compose`).** `enum class TroubleLoggingInIssue { DID_NOT_RECEIVE_CODE, PHONE_NUMBER_CHANGED, NO_ACCESS_TO_PHONE_OR_EMAIL }`. It lives in `:compose` because the State may not import `:app`/`:data` (`.claude/rules/compose-state.md`). The enum only identifies a topic; the Screen picks the strings and body for each entry.

**Step 3 — State (`TroubleLoggingInState.kt`, `:compose`).** No default values (rule):

| Group | Field | Type |
|---|---|---|
| UI Data | `expandedIssue` | `State<TroubleLoggingInIssue?>` |
| Call to action | `onBackClick` | `() -> Unit` |
| | `onIssueClick` | `(issue: TroubleLoggingInIssue) -> Unit` |
| | `onChangeMyNumberClick` | `() -> Unit` — "Change My Number" button **and** the "Tap here to change." link |
| | `onContactSupportClick` | `() -> Unit` — footer button **and** the phone number link in the 3rd topic |

**Step 4 — `NumberedStepsCard` (`composables/NumberedStepsCard.kt`, `:compose`).** No reusable numbered-list component exists in `:compose`. The only precedent is a private step row in `screens/quickcheck/bottomsheets/ViewSiteRequirementsBottomSheet.kt` (different size and colors — reference only). Build `NumberedStepsCard(steps: List<AnnotatedString>, testTagState: TestTagState, modifier: Modifier = Modifier)`:
- Rounded card with a 1dp neutral border (`Radius.*` token, not a raw shape), steps separated by dividers.
- Each row: a filled blue circle with the white step number, then the step text in body style.
- Colors, typography and spacing come from `IsnColors` / `EmpowerTypography` / `Spacing` — map them from Figma nodes `4439:4181` and `4264:5091` using the repo's `figma-to-compose` skill. Don't use legacy `Dimens.kt`.
- Test tag per row: `"${testTagState.origin}Step$index"`.

**Step 5 — Screen (`TroubleLoggingInScreen.kt`, `:compose`).** Follow `.claude/rules/compose-screen.md`; `TroubleVerifyingScreen.kt` is the closest working example.
- `val testTagState = TestTagState(origin = "TroubleLoggingInScreen")`.
- `Scaffold(modifier = Modifier.semantics { testTagsAsResourceId = true }, containerColor = IsnColors.neutral0)`:
  - `topBar` → `LargeTopAppBar(data = TopAppBarUIData(title = stringResource(R.string.getstartedscreen_trouble_logging_in)), callbacks = TopAppBarUICallbacks(onNavigationIconClick = state.onBackClick))` — matches Figma "Header / XL".
  - `bottomBar` → private `Footer`, same shape as `TroubleVerifyingScreen`'s footer (`customShadow()`, `neutral0` background, 16dp padding, `safeBottomNavigationBarPadding()`) with one full-width `ISNButton(style = ISNButtonStyle.PRIMARY, iconResId = R.drawable.ic_phone_20px, text = trouble_logging_in_contact_support)`.
  - Content → `Column` with `.padding(innerPadding).consumeWindowInsets(innerPadding).verticalScroll(...)`: the subtitle `Text`, then one private `IssueAccordion` per `TroubleLoggingInIssue.entries`.
- `IssueAccordion(issue, isExpanded, onClick)` uses the shared `BasicAccordion(isExpanded, header = {...}, content = {...})`. Build the header yourself — **do not modify `BasicAccordion.kt`/`BasicAccordionHeader`** (shared by notifications, written programs, worker forms…), and don't use `AccordionHeaderTitle`, because it uppercases the text while the design is sentence case. Header = `Row` with the title `Text` + the public `ChevronIcon(isExpanded, isCenteredAligned = true)`. Add `clickable` + `semantics { role = Role.Button; stateDescription = expanded/collapsed string }` and a 48dp minimum height (`.claude/rules/accessibility.md`). Put `DefaultDivider()` between topics.
- Topic bodies (private composables):
  - **DID_NOT_RECEIVE_CODE** → description text + `NumberedStepsCard` with 6 steps. Step 1 appends a clickable "Tap here to change." → `onChangeMyNumberClick`; steps 2–3 make the `_bold` argument `FontWeight.Bold`.
  - **PHONE_NUMBER_CHANGED** → description text, a wrap-content `ISNButton(style = ISNButtonStyle.SECONDARY, iconResId = R.drawable.ic_phone_20px, text = trouble_logging_in_change_my_number)` → `onChangeMyNumberClick`, the "steps" title, then `NumberedStepsCard` with 3 steps (bold argument first).
  - **NO_ACCESS_TO_PHONE_OR_EMAIL** → description text + a bordered text card where the phone number is a clickable link → `onContactSupportClick`.
- Inline links and bold: build each step with `buildAnnotatedString` + `withLink(LinkAnnotation.Clickable(tag) { ... })` and `withStyle(SpanStyle(fontWeight = FontWeight.Bold))`, link color `IsnColors.blue100`. `TermsAndConditionsScreen.kt` shows the older `ClickableText` + `pushStringAnnotation` pattern — `ClickableText` is deprecated; `LinkAnnotation` is available on the project's Compose BOM (`2026.02.01`). Keep these helpers as private `@Composable` functions at the bottom of the Screen file.
- Previews: one private `PreviewParameterProvider` with 4 scenarios — all collapsed, then each topic expanded. Use `rememberedMutableState(...)` for `expandedIssue`.

**Step 6 — ViewModel (`TroubleLoggingInViewModel.kt`, `:app`).** Extends `BaseViewModel`; standard regions (`.claude/rules/viewmodel.md`):
- *Dependency Injection*: `private val dispatcherProvider: DispatcherProvider by inject()` (needed for the dial event).
- *Properties*: `private val _expandedIssue = MutableStateFlow<TroubleLoggingInIssue?>(null)` + `val expandedIssue: StateFlow<TroubleLoggingInIssue?> get() = _expandedIssue.asStateFlow()`.
- *Call to Actions*:
  - `onIssueClick(issue)` → `_expandedIssue.update { if (it == issue) null else issue }` — one topic open at a time, re-tapping closes it (OQ-4).
  - `onChangeMyNumberClick()` → `navigationEvent.postValue(NavigationEvent.Directions(TroubleLoggingInFragmentDirections.actionTroubleLoggingInFragmentToLoginFragment(isRecoverLogin = true)))`.
  - `onContactSupportClick()` → `viewModelScope.launch(dispatcherProvider.Main) { uiEventFlow.emitValue(BaseViewModelUiEvent.CallActionIntentEvent(Intent(Intent.ACTION_DIAL).apply { data = "tel:$SUPPORT_PHONE_NUMBER".toUri() })) }` — same as `HomePhaseThreeViewModel.onContactHostPhoneClick`. `BaseFragmentCompose` already collects `uiEventFlow` and calls `startActivity`, so the Fragment needs nothing extra. `ACTION_DIAL` needs no `CALL_PHONE` permission.
  - `onBackClick()` → `navigationEvent.postValue(NavigationEvent.Back())`.
- *Miscellaneous*: `override fun getAnalyticsScreenName() = AnalyticsScreenTagName.TROUBLE_LOGGING_IN`; `companion object { const val SUPPORT_PHONE_NUMBER = "+18009761303" }` (OQ-2).

**Step 7 — StateConverter (`TroubleLoggingInStateConverter.kt`, `:app`).** `@Composable fun TroubleLoggingInViewModel.toState(): TroubleLoggingInState` — `expandedIssue = expandedIssue.collectAsStateWithLifecycle()`, and method references for the four callbacks (`::onBackClick`, `::onIssueClick`, `::onChangeMyNumberClick`, `::onContactSupportClick`). Use `collectAsStateWithLifecycle()`, not `collectAsState()` (`.claude/rules/state-converter.md`).

**Step 8 — Fragment (`TroubleLoggingInFragment.kt`, `:app`).** `class TroubleLoggingInFragment : BaseFragmentCompose<TroubleLoggingInViewModel>()`, `override val fragmentViewModel: TroubleLoggingInViewModel by viewModel()`, `@Composable override fun GetContent() = TroubleLoggingInScreen(state = fragmentViewModel.toState())`. No `navArgs`. System back pops to Get Started by default. No bottom nav: the destination has no `ShowBottomNav` argument, so `MainActivity` keeps it hidden.

**Step 9 — Navigation (`main_nav_graph.xml`).**
- New `<fragment android:id="@+id/troubleLoggingInFragment" android:name="com.isn.empower.ui.troubleloggingin.TroubleLoggingInFragment">` in the `<!--region (T) -->` block, next to `troubleVerifyingEmailAddressFragment`.
- Inside it, `action_troubleLoggingInFragment_to_loginFragment` → `@id/loginFragment`, the 4 standard animations, **`app:popUpTo="@id/getStartedFragment"` + `app:popUpToInclusive="true"`**. This keeps today's back-stack shape: `loginFragment` sits alone, so after a successful recovery Back from Home never returns to Get Started or this screen, and B2C *Cancel* still lands on a fresh Get Started (`LoginViewModel.navigateToGetStartedFragment()`) — see OQ-3.
- Inside `getStartedFragment`, add `action_getStartedFragment_to_troubleLoggingInFragment` → `@id/troubleLoggingInFragment` with the 4 animations and **no** `popUpTo`, so Get Started stays on the stack and Back returns to it (AC Scenario 4).

**Step 10 — Wire the entry point.**
- `GetStartedViewModel.onRecoverAccountClicked()`: keep `firebaseHelper.logEvent(FirebaseEventImp.TAPPED_TROUBLE_LOGGING)`, and post `NavigationEvent.Directions(GetStartedFragmentDirections.actionGetStartedFragmentToTroubleLoggingInFragment())` instead of `actionGetStartedFragmentToLoginFragment(isRecoverLogin = true)`. Keep the method name — it's wired from both `OnboardingStateConverter` (live path) and `GetStartedStateConverter` (preview-only).
- `AppModule.kt`: add the `viewModel { }` line.
- `FirebaseHelper.kt` → `AnalyticsScreenTagName`: add `TROUBLE_LOGGING_IN("Trouble Logging In")` alphabetically, just before `TROUBLE_VERIFYING_EMAIL` (name and value pending OQ-7).

**Step 11 — Translations.** Add every new key to `values-pt`, `values-es`, `values-de`, `values-it`, `values-nb`, `values-fr` (PBI requirement). Keep `%1$s` placeholders intact and don't translate `trouble_logging_in_support_phone_number`. `values-nl` also exists — see OQ-8 (lint `MissingTranslation` is only a warning, so a missing `nl` entry falls back to English).

**Test plan:**

- **New `TroubleLoggingInViewModelTest`** (`app/src/test/java/com/isn/empower/ui/troubleloggingin/`), set up per `.claude/rules/testing-viewmodel.md`: `BaseTest`, `InstantTaskExecutorRule`, `SetDispatcherOnMain`, and a `KoinTestRule` with only `CustomCoroutineScope`, `NetworkHandler`, `TokenRefresher` and `DispatcherProvider` (`TestDispatcherProvider`). Cases:
  - `onIssueClick` with nothing expanded → `expandedIssue` is that issue.
  - `onIssueClick` on the expanded issue → `null`.
  - `onIssueClick` on a different issue → switches to it.
  - `onChangeMyNumberClick` → `navigationEvent` captures `Directions(actionTroubleLoggingInFragmentToLoginFragment(isRecoverLogin = true))` (use the `navigationEvent.mock()` / `verifyWithCapture()` helpers, as in `GetStartedViewModelTest`).
  - `onBackClick` → `NavigationEvent.Back()`.
  - `onContactSupportClick` → `uiEventFlow` emits `CallActionIntentEvent` with `ACTION_DIAL` and `tel:+18009761303` (copy the pattern from `HomePhaseThreeViewModelTest.kt:5029`).
  - `getAnalyticsScreenName()` → `TROUBLE_LOGGING_IN`.
- **Update `GetStartedViewModelTest`** — the `onRecoverAccountClicked` test asserts the new Directions and still verifies `TAPPED_TROUBLE_LOGGING`.
- **Manual smoke on a device (`internalRelease`/debug)** — screenshots go into `pr-evidence.md` via `/speckit.validate`:
  1. Get Started → "Trouble logging in?" opens the new screen (AC 1).
  2. All 3 topics render and match Figma; expand/collapse works (AC 2).
  3. "Change My Number" and "Tap here to change." open the B2C recovery flow (AC 3).
  4. App-bar back and system back return to Get Started (AC 4).
  5. "Contact Support" and the phone link open the dialer pre-filled with +1 (800) 976-1303.
  6. Cancelling B2C recovery lands on Get Started; completing it reaches Home with no way back to this screen.
  7. TalkBack announces each topic as a button with its expanded/collapsed state.
  8. Switch the device language to each of pt/es/de/it/nb/fr and check there's no clipped or English text.
- Mechanical gate (ktlint, detekt, unit tests, build): run `/speckit.review` Stage 1 — not restated here.

## Third-Party Contract Changes

None. No backend endpoint is called. Azure AD B2C is only *reached* through the existing `B2CWrapper.recoverAccount` call inside `LoginViewModel.startFlowToRecoverAccount()`, which this PBI does not change. No Mockoon route is needed.

## Observability Plan

- Existing event kept: `TAPPED_TROUBLE_LOGGING` (`"tapped_trouble_logging"`) still fires when the Get Started link is tapped.
- New screen-view name via `getAnalyticsScreenName()` → `AnalyticsScreenTagName.TROUBLE_LOGGING_IN` (OQ-7).
- No new tap events (topic expanded, Change My Number, Contact Support) — none are specified (OQ-7). If added, keep the names identical on iOS (403861).
- No logs, no PII: the screen shows no user data, and the support number is public.

## Implementation Order

Android only — no contract or Mockoon dependency blocks it. Inside the repo, follow Steps 1→11 above: strings and `:compose` pieces first (they render in previews with no navigation), then the `:app` ViewModel, converter and Fragment, then navigation and the entry-point switch (the only point where existing behavior changes), then tests and translations. Useful repo skills: `create-feature-screen` (minus the deviations above), `figma-to-compose` for Steps 4–5, `add-tests` for the test plan. Compare final copy and behavior with the iOS PBI 403861 before the PR.

## Risks

- **Back-stack shape** — getting `popUpTo` wrong on the new `→ loginFragment` action leaves Get Started or this screen under Home after a successful recovery. Covered by smoke step 6.
- **Shared accordion** — editing `BasicAccordion.kt` to add sentence case or semantics would change notifications, written programs and worker forms. Build the header locally instead.
- **Copy not final** — the Figma text has typos and the 3rd topic disagrees with the PBI; translations done before the copy settles will need redoing. Hold Step 11 until OQ-1 and OQ-6 are answered.
- **B2C screens look different from Figma** — the "Please provide the following details" screens are B2C-hosted pages; any restyle is B2C policy work, not this PBI.
- **Cross-platform drift** — iOS implements the same screen separately (403861); option list, copy, support number and analytics names can diverge.

## Open Questions

1. ~~**3rd topic** — PBI says "My email has changed"; Figma says "I don't have access to my phone number or email on file". Which is final?~~ **Resolved 2026-10-07 by the translation table:** "I don’t have access to my phone number or email".
2. **Support number** — +1 (800) 976-1303 is new to the Android code. Fixed string/constant (planned default) or Remote Config?
3. **Cancel from B2C recovery** — today it lands on Get Started. Should it return to the Trouble Logging In screen instead? (Changing that touches `LoginViewModel` and the `loginFragment` actions.)
4. **Accordion behavior** — one topic open at a time (planned default, matches every Figma frame) or several open together? Does any topic start expanded?
5. **Call confirmation** — Figma shows an iOS call alert. On Android `ACTION_DIAL` opens the dialer pre-filled, which is already a confirmation step. Is a dialog wanted first? The translation table includes `noAccess.call` ("Call"), which suggests a dialog is expected.
6. ~~**Final English copy** — confirm the typo fixes in Step 1.~~ **Resolved 2026-10-07:** the English copy comes from the translation table.
7. **Analytics** — confirm the `AnalyticsScreenTagName` entry name/value, and whether tap events are wanted per topic or button.
8. ~~**Dutch** — `values-nl` exists in the app but isn't in the PBI's language list. Translate it too?~~ **Resolved 2026-10-07:** the translation table includes nl-NL, and `values-nl` now has it.
9. ~~**Translation source** — who provides the pt/es/de/it/nb/fr text (translation team or the developer)?~~ **Resolved 2026-10-07:** the translation table. Only the two accordion accessibility strings (`a11y_trouble_logging_in_expanded`/`_collapsed`) are not in it; their translations remain drafts.
10. ~~**Bold emphasis** — Figma bolds parts of the steps (e.g. "reply "Start" to receive messages again.", "Enter your old mobile number"), but the translation table has no bold markup. Bold is dropped for now. Restoring it needs the bold segment defined per language.~~ **Resolved 2026-10-07:** at the user's request, bold is back on 5 steps (opt-in, email option, and the 3 "Change My Number" steps). Each locale gets a `*_bold_part` string that must be an exact substring of the unchanged table sentence; the generator script enforces this (40 parts checked). Claude chose the per-language segments from the table text, so they need review by the translation owner.
