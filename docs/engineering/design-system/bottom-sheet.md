# ISNBottomSheet — Cross-Platform Analysis and Proposed API

| | |
|---|---|
| Date | 2026-11-16 |
| Status | Analysis and proposal. Read-only; no product code changed. |
| Scope | Every bottom sheet in MyIsn.Android (34 sheet composables; 12 fragment hosts, 10 Compose-nav routes, 1 persistent `BottomSheetScaffold`) and MyIsn.iOS (74 call sites: 44 `customSheet`, ~29 `.sheet`, 1 `uiKitSheet`, 1 fake sheet), both on `master` |
| Design source | Figma [Design System Panels](https://www.figma.com/design/Do6QDiBp6IRxQXXOMWC0wo/Empower-Design-System?node-id=10478-7169) (`ISNBottomSheet`, `ISNBottomSheetHeader`, `ISNButtonFooter`). It is not published to the library, so the library search used during this analysis missed it. The API below came from the code before the Figma file was found; the spec for [ADO-425981](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/425981) (not in the hub yet) reconciles the two and supersedes §3, §5 and §7. |
| Precedent | [accordion.md](accordion.md) → `ISNAccordion`, now in both design systems |

## 1. Summary

- **Neither platform has a bottom sheet in its design system.** Android builds every sheet from `BasicBottomSheet` + `BasicBottomSheetContent` + `BottomSheetTopAppBar` in `composables/` (mandated by `.claude/rules/bottom-sheet.md`). iOS uses app-level helpers (`customSheet`, `uiKitSheet`, `SheetHeaderView`, `SheetCustomHeader`, `UIScreen.customBottomSheetHeight`) that StyleKit cannot see.
- **The same decisions are made per call site, differently each time:** height, corner radius, drag handle, header style, whether and how dismissal is blocked, sticky footer, background color. Design tokens (`Spacing`, `Radius`) are used by **zero** sheets on Android and zero on iOS.
- **Most edge cases are about dismissal and height**, not visuals: conditional dismissal with a validation step, swipe vs X vs back going to different handlers, timers to chain one sheet after another, and four different ways to size a sheet.
- **Proposal:** one `ISNBottomSheet` per platform, same parameters in the same order, that owns presentation **and** chrome (header, scrolling body, sticky footer, loading). Dismissal and height become small enums instead of booleans and detent lists. Section 4 maps every observed edge case to a parameter, an owned behavior, or "stays with the caller".

## 2. Presentation mechanisms today

| | Android | iOS |
|---|---|---|
| Base modal | M3 `ModalBottomSheet` inside `BasicBottomSheet` (the only call site) | SwiftUI `.sheet(isPresented:)`; `customSheet` wraps it and adds a **second** 0.35 black overlay on the presenter |
| Layout helper | `BasicBottomSheetContent` (topBar / body / footer / additionalContent), used by 30 of 34 | None. Each view stacks `SheetHeaderView` + `ScrollView` + footer by hand |
| Hosts | Inline (`State<Boolean>` from parent VM); `BottomSheetDialogFragment` (12, XML nav `<dialog>`); Compose-nav `bottomSheet()` (10, M2 `ModalBottomSheetLayout`). Photo, Toolbox and Select Folder flows switch host by `ComposeNavigationFlag` | Inline `@State`/VM Bool. No `.sheet(item:)` anywhere |
| Special | `BottomSheetScaffold` with 78/98dp peek (Training requirement tombstone) | `uiKitSheet`: `UIHostingController` from the top VC, because SwiftUI re-presents a sheet with a `UIViewControllerRepresentable` (camera) after background/foreground. `ShareModalView`: fake sheet as a `fullScreenCover` with a 525/600 card |
| Dead code | `BaseBottomSheetDialogFragment` (0 subclasses), `BaseClosableDialogBottomViewModel` (0 users), XML sheet styles, `bottom_sheet_default_corner_radius` 28dp | — |
| Constraints | Portrait-locked, no tablet handling, `windowSoftInputMode="adjustNothing"`, edge-to-edge on. Compose BOM 2026.02.01, all `SheetState` APIs `@ExperimentalMaterial3Api` | iPhone only, portrait only, **iOS 17 minimum**: all `presentation*` modifiers except `presentationSizing` (18) are available without `#available` |

## 3. Proposed unified API

Same names, order and defaults on both platforms. Each group of booleans that today combine into illegal states becomes one enum.

| Parameter | Kotlin | Swift | Default | Replaces |
|---|---|---|---|---|
| `isPresented` | `Boolean` + `onDismissRequest: () -> Unit` | `Binding<Bool>` | required | `isBottomSheetOpen`/`onBottomSheetClose`; `isPresented` |
| `testTag` / `testIdPrefix` | `String` | `String` | required | `TestTagState` children; `<id>Title`/`CloseButton` |
| `title` | `String?` | `String?` | `null` / `nil` | `BottomSheetTopAppBar`, `SheetHeaderView`, `SheetCustomHeader`, custom headers |
| `headerAction` | `ISNBottomSheetHeaderAction` | `ISNBottomSheet.HeaderAction` | `CLOSE` / `.close` | `isCloseIconButton`; X vs back arrow vs none |
| `height` | `ISNBottomSheetHeight` | `ISNBottomSheet.Height` | `FIT_CONTENT` / `.fitContent` | `skipPartiallyExpanded`, `fillMaxSize`, `isFullScreen`, `presentationDetents`, `customBottomSheetHeight`, per-screen `.fraction` |
| `allowsHalfHeight` | `Boolean` | `Bool` | `false` | `skipPartiallyExpanded = false`; `[.medium, X]` detent pairs |
| `dismissBehavior` | `ISNBottomSheetDismissBehavior` | `ISNBottomSheet.DismissBehavior` | `ENABLED` / `.enabled` | `isCancelable`, `interactiveDismissDisabled`, back-press overrides, #257868 workarounds |
| `onDismissAttempt` | `(() -> Unit)?` | `(() -> Void)?` | `null` / `nil` | X-turns-into-validation, discard dialogs |
| `onDismissed` | `(() -> Unit)?` | `(() -> Void)?` | `null` / `nil` | `onDismiss`/`onDisappear`, `delay(...)` / `asyncAfter` chaining |
| `isLoading` | `Boolean` | `Bool` | `false` | `DefaultScreenLoading`/`LoadingIndicator` in `additionalContent`; `loadingView` overlays |
| `background` | `ISNBottomSheetBackground` | `ISNBottomSheet.Background` | `DEFAULT` / `.default` | `containerColor` per call; `presentationBackground`, `.white`/`neutral5` |
| `hasDragIndicator` | `Boolean` | `Bool` | `true` | `showDragHandle` + `invisibleDragHandle`; `presentationDragIndicator` |
| `isContentScrollable` | `Boolean` | `Bool` | `true` | each sheet wrapping its body in `verticalScroll`/`ScrollView` |
| `modifier` | `Modifier` | n/a | `Modifier` | |
| `overlays` | `@Composable () -> Unit` | n/a (attach `.alert` normally) | `{}` | `additionalOverlays` |
| `footer` | `(@Composable () -> Unit)?` | `@ViewBuilder () -> Footer` (`EmptyView` default) | `null` / empty | `footer` slot + `isFullScreen`; `safeAreaInset(.bottom)` |
| `content` | `@Composable () -> Unit` | `@ViewBuilder () -> Content` | required | |

Enums:

| Enum | Cases | Meaning |
|---|---|---|
| Height | `FIT_CONTENT` | wraps content, capped at `TALL` (Android: natural `ModalBottomSheet` wrap; iOS: measured height via `onGeometryChange` → `.height(h)` detent) |
| | `TALL` | 0.9 × screen on small screens (≤667pt / `isSmallScreen()`), else 0.85. Today's `customBottomSheetHeight`, moved into the DS |
| | `FULL` | full height under the status bar (`.large` / `fillMaxSize`) — full-page flows, camera, image viewer |
| DismissBehavior | `ENABLED` | swipe, scrim tap, back and X all call `onDismissRequest` / set the binding to false |
| | `CONFIRM` | swipe and scrim are blocked; back and X call `onDismissAttempt`; the caller shows its dialog/error and closes when it decides to |
| | `DISABLED` | nothing but the caller closes the sheet (no X rendered unless `headerAction` says so) |
| Background | `DEFAULT` `neutral0` · `SUBTLE` `neutral5` · `DARK` `neutral100` | the three values used today |
| HeaderAction | `CLOSE` (X, trailing) · `BACK` (arrow, leading) · `NONE` | |

```kotlin
@OptIn(ExperimentalMaterial3Api::class)
@Suppress("LongParameterList")
@Composable
fun ISNBottomSheet(
    isPresented: Boolean,
    onDismissRequest: () -> Unit,
    testTag: String,
    modifier: Modifier = Modifier,
    title: String? = null,
    headerAction: ISNBottomSheetHeaderAction = ISNBottomSheetHeaderAction.CLOSE,
    height: ISNBottomSheetHeight = ISNBottomSheetHeight.FIT_CONTENT,
    allowsHalfHeight: Boolean = false,
    dismissBehavior: ISNBottomSheetDismissBehavior = ISNBottomSheetDismissBehavior.ENABLED,
    onDismissAttempt: (() -> Unit)? = null,
    onDismissed: (() -> Unit)? = null,
    isLoading: Boolean = false,
    background: ISNBottomSheetBackground = ISNBottomSheetBackground.DEFAULT,
    hasDragIndicator: Boolean = true,
    isContentScrollable: Boolean = true,
    overlays: @Composable () -> Unit = {},
    footer: (@Composable () -> Unit)? = null,
    content: @Composable () -> Unit,
)
```

```swift
// StyleKit/StyleKit/Components/ISNBottomSheet/
public extension View {
    func isnBottomSheet<Content: View, Footer: View>(
        isPresented: Binding<Bool>,
        testIdPrefix: String,
        title: String? = nil,
        headerAction: ISNBottomSheet.HeaderAction = .close,
        height: ISNBottomSheet.Height = .fitContent,
        allowsHalfHeight: Bool = false,
        dismissBehavior: ISNBottomSheet.DismissBehavior = .enabled,
        onDismissAttempt: (() -> Void)? = nil,
        onDismissed: (() -> Void)? = nil,
        isLoading: Bool = false,
        background: ISNBottomSheet.Background = .default,
        hasDragIndicator: Bool = true,
        isContentScrollable: Bool = true,
        @ViewBuilder footer: @escaping () -> Footer = { EmptyView() },
        @ViewBuilder content: @escaping () -> Content
    ) -> some View
}
```

Platform notes:

- **iOS is a modifier, not a view**, because presentation is a modifier in SwiftUI. Internally it applies `.sheet` + `presentationDetents` + `presentationDragIndicator` + `presentationCornerRadius` + `presentationBackground` + `interactiveDismissDisabled`, and wraps `content` in a `public struct ISNBottomSheet<Content, Footer>: View` that draws the chrome. That struct stays public so the `uiKitSheet` host (camera bug) can reuse the chrome.
- **Android keeps hosts out of the component.** Fragment and Compose-nav hosts keep working: they render `ISNBottomSheet(isPresented = true, …)` exactly as they render `BasicBottomSheet` today. Removing the double layer (M3 sheet inside a dialog/M2 sheet) is a migration topic, not an API one.
- **`onDismissed` fires after the hide animation completes** (Android: `sheetState.hide()` then callback; iOS: `.sheet(onDismiss:)`). This is what replaces the 0.5s / 0.6s / 1s timers and `delay(SHOW_BOTTOM_SHEET_DELAY)` used to chain presentations.
- **Detent ownership moves to the caller only.** On iOS, content views stop setting their own detents (today `InstructionsView` and `ContactHostView` set detents that their callers set again with different values).

## 4. Edge cases → how the component handles them

Owned = fixed behavior inside the component. Param = covered by a parameter in §3. Caller = stays outside, documented as a usage guideline. Ex = example screens (A = Android, i = iOS).

| # | Edge case | Ex | Handling |
|---|---|---|---|
| 1 | Wrap-content small sheet | A ContactHost, VisitConfirmation, QuickCheckQR, Referrals | Param `FIT_CONTENT` |
| 2 | Tall fixed sheet (0.85/0.9) | i SelectRegion, ToolboxLocation, LibrarySortFilter, LaunchCourseConsent | Param `TALL` |
| 3 | Full-page flow, camera, image viewer | A TakePhoto, AdjustPhoto, ImagePreview · i QRCodeReader, AddConnections, ImageViewer | Param `FULL` |
| 4 | Two heights, half + tall | A Disclaimer, ArrivalInstructions (`skipPartiallyExpanded=false`) · i Instructions, References, WrittenProgramInfo | Param `allowsHalfHeight` |
| 5 | Height depends on screen size / Dynamic Type / list size | A `isSmallScreen()`, `size > 2` · i ContactHost, CheckInOutConfirm `.fraction` 0.6–0.85 | Owned: `FIT_CONTENT` measures real content, so screen-type buckets go away |
| 6 | Detent forced to large on appear | i RecentList (`selection:` binding) | Param `TALL`/`FULL` without half height |
| 7 | Content grows after it appears | i DatePicker on iOS 18 · A SelectFolder new item | Owned: `FIT_CONTENT` re-measures; body scrolls past the cap |
| 8 | Can't dismiss at all | A Disclaimer, VisitConfirmation, prompts, SelectACompany · i UploadPhoto, Biometrics, ISNIDCard | Param `DISABLED` |
| 9 | Dismissal blocked until a condition, X becomes validation | A ToolboxLocation, AttendeeCompanySelector · i SelectCompany (`requiresSelection`), ToolboxLocation | Param `CONFIRM` + `onDismissAttempt`; caller switches back to `ENABLED` when the condition is met |
| 10 | Discard confirmation on close | A ConfirmPhoto · i AccountUpdate | Param `CONFIRM` + `onDismissAttempt` |
| 11 | Swipe/scrim vs X vs back go to different handlers | A ConfirmPhoto `onBackPress(true/false)`, ToolboxLocation · #257868 | Owned: one path. `ENABLED` → `onDismissRequest`; `CONFIRM` → `onDismissAttempt`. Android registers its own `BackHandler` inside the sheet, so fragment `overrideOnBackPressed` workarounds can go |
| 12 | Dismissing without saving resets the selection | A ChooseCompany, ChooseRegion | Caller: reset in `onDismissed` |
| 13 | Content gestures must win (pinch/pan, camera) | A AdjustPhoto, TakePhoto (`sheetGesturesEnabled=false`) | Owned: `DISABLED` also turns sheet drag off. If design wants a draggable sheet with gesture content, add `isDragEnabled` later |
| 14 | Loading over the sheet | A UploadPhoto, ConfirmPhoto, SelectFolder · i UploadPhoto, UploadPhotoToISN, QRCodeReader | Param `isLoading`: overlay spinner, blocks dismissal and footer while true |
| 15 | Full-screen animated loading that hides the handle | A ScannableIsnID | Caller (screen-specific animation) inside `content`, with `hasDragIndicator = !isAnimating` |
| 16 | Sticky footer over scrolling body | A every `isFullScreen = true`, RecentAttendees (hand-built) · i LibrarySortFilter, SelectCompany | Owned: `footer` is always pinned, with divider, extending its background behind the nav bar / home indicator |
| 17 | Footer disabled until selection changes / until scrolled to end | i SelectCompany, SelectRegion · A TrainingConsent (scroll-to-bottom) | Caller: button state. For scroll-to-end the caller needs the scroll state, so `isContentScrollable = false` + its own scroll |
| 18 | Inline error above the footer | i SelectCompany | Caller: part of `content` or `footer` |
| 19 | Lazy lists, pager, tabs | A 11 LazyColumn sheets, ReferencesAndRegulations pager · i RecentList `List` | Param `isContentScrollable = false` (avoids nested scroll) |
| 20 | Auto-scroll to the selected / new row | i SelectCompany (`ScrollViewReader`) · A SelectFolder | Caller, with `isContentScrollable = false` |
| 21 | Header that scrolls away | i ContactHost, CertificateHistory | Not supported: header is always pinned (design to confirm) |
| 22 | No header, centered title | i CheckInOutConfirm, UploadPhotoToISN · A EnableBiometrics | `title = null` + `headerAction = NONE`; title moves into content |
| 23 | Keyboard inside the sheet | A RecentAttendees search, Radar · i RecentList search | Owned: IME insets on the body and footer (Android passes `WindowInsets.ime` since `adjustNothing` gives nothing for free; iOS relies on native sheet keyboard avoidance, no `.ignoresSafeArea(.keyboard)`) |
| 24 | Dialogs/alerts over the sheet | A 8 sheets via `additionalOverlays`; Radar, ScannableIsnID, EnableNotifications put them inside content · i ContactHost, ToolboxLocation | Param `overlays` (Android). iOS: `.alert` on content |
| 25 | Snackbar / undo toast inside the sheet | A RecentAttendees, ScannableIsnID, SelectFolder · i RecentList | Caller, in `overlays` / content. Owned: footer height is exposed so the toast sits above it (removes the hardcoded 102 / 99 paddings) |
| 26 | Sheet presented from a sheet / from a full-screen cover | A QuickCheckQR → ViewSiteRequirements, photo chain · i UploadPhoto → camera, ToolboxShare → share, ToolboxTalks FSC → Location | Caller. Guideline: present the child from the sheet's content; never set two sibling sheets visible at once (A QuickCheckQR today) |
| 27 | Chain one sheet after another closes | A AddCompanyConnection delay, photo chain · i ISNIDCard 0.5s, ToolboxTalks 0.6s, CourseDetails 1s | Param `onDismissed` (fires after the animation), no timers |
| 28 | Result back to the caller | A `savedStateHandle`, `navigationViewModel.setResult`, lambdas · i closures, bindings, VM `shouldDismiss` | Caller. Guideline: call the result closure **in `onDismissed`**, not before `dismiss()` (i SelectCompany calls it after `dismiss()`, inconsistent) |
| 29 | Dark / tinted container | A TakePhoto, ImagePreview (`neutral100`), ContactHost (`neutral5`) · i ContactHost (`neutral5`) | Param `background` |
| 30 | State-driven container color | A ScannableIsnID blue100 / neutral40 | Open question (§7.6) |
| 31 | Persistent sheet with a peek | A RequirementNodeLayout (`BottomSheetScaffold`) | **Out of scope**: it is not modal. Keep as is |
| 32 | Fake sheet over a full-screen cover | i ShareModalView (525/600, not swipeable) | Migrate to `isnBottomSheet(height: .fitContent, dismissBehavior: .disabled)` |
| 33 | Camera re-presented after background | i `uiKitSheet` (FacialRecognitionCamera) | iOS-only: keep `uiKitSheet` as a host, reuse the public `ISNBottomSheet` view for chrome |
| 34 | Permission flows inside the sheet | A TakePhoto camera, EnableNotifications · photo picker base | Caller |
| 35 | Heavy work on open | A Referrals, QuickCheckQR QR bitmap in `LaunchedEffect` | Caller; `isLoading` covers the gap |
| 36 | Analytics screen view on open | A 12 fragment sheets (`onResume`) · i LaunchCourseConsent `trackScreenName` | Caller (keep current events). Inline and nav-route sheets have no screen view today; decide separately, not in the component |
| 37 | Scrim / dim | A M3 scrim 30%, fragment dim 0 to avoid double · i system dim **plus** `customSheet` 0.35 overlay, VisitPassCard/ToolboxShare push dim to ancestors | Owned: one platform-native scrim, no presenter overlay |
| 38 | Edge-to-edge insets | A `statusBarsPadding()` on the sheet **and** `safeDrawing` top in content (double); 4 sheets handle insets ad hoc | Owned: insets applied once, inside the component |
| 39 | Rotation, process death, tablet | Both portrait-only, phone-only | Not needed now. Android: visibility stays in the VM (`State<Boolean>`), never `remember` |

## 5. Behavior the component owns

Values pending §7.

| Aspect | Proposal |
|---|---|
| Corner radius | 16, top corners only: `Radius.medium` on both platforms. iOS realigned its scale to Android's in `1cc8c7f77` (ADO-404159); both now differ from Figma, where Small = 16. [style-guide.md](../style-guide.md) Radius is out of date |
| Drag indicator | `neutral15`, platform-native size; when off, the header keeps the same top padding (no invisible spacer) |
| Header | Title `subHeader2`/`subheader2` (Manrope Bold 16), `neutral100`, leading-aligned, marked as a heading. Close X trailing, 48dp/44pt target, localized spoken label ("Close"). One style: replaces `SheetCustomHeader` (blue bar, centered, X on the left) |
| Body padding | `Spacing.medium` (16) horizontal on both |
| Footer | 1dp/1pt divider `neutral10` + `Spacing.medium` padding; background extends behind the nav bar / home indicator |
| Scrim | Android `IsnColors.modalScrimColor` (30%); iOS system dim only |
| Loading | Centered spinner over content, dims content, blocks dismissal and footer |
| Test IDs | Root `testTag`; children `${testTag}Title`, `${testTag}CloseButton`, `${testTag}Footer`, `${testTag}Loading`. Matches the `ISNAccordion` scheme and iOS `SheetHeaderView` |
| Accessibility | Title is a heading; close has a spoken label (neither header has one today); loading is announced |

## 6. Inconsistencies to resolve during migration

| Area | Android | iOS |
|---|---|---|
| Corner radius | 16dp hardcoded in 22 sheets, 0dp in 12, unused 28dp legacy dimen | System default (never set), 16 on the fake sheet |
| Tokens | `Spacing`/`Radius` used 0 times in 34 sheet files; one-off dp values (18, 19, 25, 51, 118, 210, 380…) | Not used in any sheet; 57/58 top paddings, 99/102 bottom paddings, 350 detent |
| Header | `BottomSheetTopAppBar` (`subHeader2`) in 21; 13 hand-built with `header2`/`subHeader1`/`subHeader3` | `SheetHeaderView` (left, X right), `SheetCustomHeader` (blue bar, centered, X left), ShareModal (bold 15), no header |
| Drag handle | visible / invisible spacer / none, no rule; rule says rounded ⇒ handle, broken by Referrals and QuickCheckQR | visible / hidden / default, no rule |
| Footer buttons | `ISNButton` almost everywhere; raw M3 `TextButton`/`OutlinedButton` in SelectFolder and QuickCheckQR | legacy `filledButton` in most, `primaryButton` in RecentList; heights 48 vs 50 |
| Dismissal | `isCancelable` blocks only `Hidden` drag; back press handled by activity dispatcher, dialog dispatcher, or `BackHandler` | `interactiveDismissDisabled` always / conditional / never; X sometimes validates |
| Where detents live | — | content view, caller, or both with different values |
| Accessibility | no `heading()` on any sheet title; no root test tag | `SheetCustomHeader` reuses fixed IDs `CloseButton`/`HeaderTitleText`; image-only close buttons without a spoken label |

Bugs found on the way (not part of this component, track separately):

- **Android `ClassCastException` risk.** `BaseViewModel.observeBottomSheetUiEvents` casts the fragment to `BaseBottomSheetDialogFragment<*, *>` for `ShowLoadingEvent`, `ShowErrorDialogEvent` and `DismissBottomSheetDialog` (`app/.../ui/BaseViewModel.kt:265-267`), but its only live caller is `BaseBottomSheetDialogFragmentCompose:71`, which is not that type. Any of those events from a Compose sheet VM would crash.
- **Android stacked sheets.** QuickCheckQR → "View site requirements" sets the second sheet visible without hiding the first (`QuickCheckBottomSheetStateConverter.kt:27`, `HomePhaseThreeScreen.kt:657-670`).
- **Android double top inset.** `statusBarsPadding()` on the sheet plus `safeDrawing` top in `BasicBottomSheetContent` (inferred; needs a device check).
- **Android untranslated string** in `ArrivalInstructionsBottomSheet.kt:109`.
- **iOS double dim.** `customSheet` (44 call sites) adds its own 0.35 overlay on top of the system sheet dim.

## 7. Open questions for design

1. Corner radius: 16 (today's Android) or the iOS system default? (§5)
2. One header style? The proposal drops the blue centered `SheetCustomHeader` bar and the scrolling header (§4.21).
3. Drag indicator: always on by default, or off for `FULL` / `DISABLED` sheets?
4. `TALL` height: keep 0.85/0.9 of the screen, or a fixed top gap?
5. Should `isLoading` block dismissal? Today neither platform blocks it while loading.
6. ScannableIsnID: is the state-driven blue100 / neutral40 container part of the component (`background = BRAND`), or a screen exception?
7. Footer divider color: `neutral10` (both platforms today) or `neutral15` (the accordion decision)?
8. Should the Figma file get a Bottom Sheet component so Code Connect can map it, like `ISNAccordion`?

## 8. Suggested path

1. Answer §7 with design.
2. Build `ISNBottomSheet` on both platforms as one cross-platform PBI (`/orchestrate-feature`, then the `/speckit.*` flow). Android: `compose/.../designsystem/components/bottomsheet/` (`ISNBottomSheet.kt`, `ISNBottomSheetHeight.kt`, `ISNBottomSheetDismissBehavior.kt`, `ISNBottomSheetBackground.kt`), private previews with a `PreviewParameterProvider`. iOS: `StyleKit/StyleKit/Components/ISNBottomSheet/` (view + `View.isnBottomSheet` extension, `#if !APPSTORE` previews with an `accessibility2` variant), Swift Testing tests for the enum → token mappings. Move `customBottomSheetHeight` logic into StyleKit.
3. Update the Android rule `.claude/rules/bottom-sheet.md` **and** its twin `.github/instructions/bottom-sheet.instructions.md` in the same PR, so new sheets use `ISNBottomSheet`. The Android `copilot-instructions.md` says design-system components change only in DS-focused PRs, so the component lands alone, before any migration.
4. Migrate in batches by risk, same screen on both platforms per PBI:
   - **Low:** info sheets (Instructions/ArrivalInstructions, ContactHost, CantChangeOption, Disclaimer, WrittenProgramInfo).
   - **Medium:** list-select + save (SelectCompany, SelectRegion/ChooseRegion, ToolboxLanguage, SortFilter).
   - **High:** conditional dismissal and chains (ToolboxLocation, AttendeeCompanySelector, the photo chain, ScannableIsnID, ConfirmPhoto). Each needs before/after screenshots and a dismissal test matrix (swipe, scrim, X, back).
   - Each migration is a visible change (radius, header, paddings), not a behavior-preserving refactor.
5. After the last caller moves, delete `BasicBottomSheet`, `BasicBottomSheetContent`, `BaseBottomSheetDialogFragment`, `BaseClosableDialogBottomViewModel` and the XML sheet styles on Android, and `customSheet`, `SheetHeaderView`, `SheetCustomHeader` on iOS. Keep `uiKitSheet` (camera bug) and `BottomSheetScaffold` (persistent sheet).

## Appendix: source files

Android (`MyIsn.Android/`): `compose/.../composables/bottomsheets/BasicBottomSheet.kt:39-82`, `BasicBottomSheetContent.kt:50-91`, `compose/.../composables/topappbar/BottomSheetTopAppBar.kt`, `app/.../ui/BaseBottomSheetDialogFragmentCompose.kt:31-106`, `app/.../ui/BaseViewModel.kt:260-275`, `.claude/rules/bottom-sheet.md`, `compose/.../designsystem/components/accordion/ISNAccordion.kt` (API model).

iOS (`MyIsn.iOS/`): `Empower/Shared/Extensions/View+Additions.swift:245-267`, `Empower/Shared/Views/SwiftUI/ViewModifiers/UIKitSheetModifier.swift`, `OverlayBackgroundModifier.swift`, `Empower/Shared/Extensions/UIScreen+Additions.swift:11-33`, `Empower/Shared/Views/SwiftUI/Views/SheetHeaderView.swift`, `SheetCustomHeader.swift`, `StyleKit/StyleKit/Components/ISNAccordion/ISNAccordion.swift` (API model).
