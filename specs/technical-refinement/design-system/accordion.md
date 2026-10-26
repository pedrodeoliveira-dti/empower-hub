# ISNAccordion — Cross-Platform Parameter Mapping

| | |
|---|---|
| Date | 2026-10-08 |
| Status | Analysis and proposal. Read-only; no product code changed. |
| Scope | Every accordion or expandable section in MyIsn.Android (12 usages) and MyIsn.iOS (13 usages), both on `master` |
| Design source | Figma component properties panel (screenshot shared in chat). The Accordion is not published in the *Empower Design System* library yet: a component search for "Accordion" returned nothing. |

## 1. Summary

- **Neither platform has an accordion in its design system.** Android uses `BasicAccordion` + `BasicAccordionHeader` in `compose/.../composables/`, not in `designsystem/components/`. iOS uses `CustomDisclosureStyle` in the app target, not in StyleKit. Each screen builds its own header on top, and 4 screens per platform skip the shared base entirely.
- **The Figma property set is sound.** Every property maps to something that at least one screen already does on both platforms. The exception is **Disabled**, which has no shared implementation on either side.
- **Most drift comes from unspecified details, not missing properties:** label case, label size, where the bottom divider sits, divider color, chevron asset, padding and accessibility.
- **Proposal:** one `ISNAccordion` per platform with the same parameters in the same order and Figma's defaults as code defaults. It goes next to the existing `ISN*` components (`ISNBadge`, `ISNBanner`, `ISNTile`… exist on both).

## 2. Figma properties vs. today's code

| Figma property | Android today | iOS today |
|---|---|---|
| **State** (Default, Disabled) | Not supported. The header `clickable` never receives `enabled`, and colors are hardcoded. Worker Forms offline greys only the rows. | Not supported by `CustomDisclosureStyle`. Hand-rolled once: Toolbox Location when offline greys text and chevron (`neutral15`/`neutral30`) and ignores taps. |
| **Expanded** | `isExpanded: Boolean` plus a click callback. State lives in `remember`, `rememberSaveable` or a ViewModel. | `DisclosureGroup(isExpanded: Binding<Bool>)`. State lives in `@State` or ViewModel dictionaries. |
| **Highlighted** | Only in two custom headers (Training Dashboard, Bulletins), which turn the title `blue100`. `AccordionHeaderTitle` hardcodes `neutral100`, so `BasicAccordionHeader` users can't highlight. | Only in Training Dashboard and Bulletin Board, which turn the title `blue100`. |
| **Background** | `backgroundColor: Color`, header only. Default `neutral0`; `grey25` and transparent also in use. | Not part of the style. Callers wrap header **and** content in `.background(.white)`. |
| **Label** | `title` slot. `AccordionHeaderTitle` is `subHeader3`, `neutral100` and **always uppercased**. 5 screens write their own title (sentence case, `subHeader2`, `neutral70`/`neutral80`). | Free `label` view. Mostly `subheader3` uppercased. Written Programs uses `bodySmall` bold, Hazard and Sort/Filter use 16pt bold, QuickCheck is not uppercased. |
| **Item Count** | `count` slot. Bare `N` in `neutral60`, in three text styles (`bodySmall`, `bodySmall.normal()`, `subHeader3.medium()`). | Bare `N` built as `"  N"` with leading spaces, in `subheader3` or `bodySmall`, colored `neutral60` or system `.gray`. |
| **Status Indicator** | 8dp `blue100` circle after the count, in 2 custom headers. | 8pt `blue100` circle after the count, in 2 screens. |
| **Additional Info** | `subtitle` slot. `AccordionHeaderSubtitle` is `bodySmall`, `neutral60`, 8dp below. Four variants in use. | Per screen: `bodySmall neutral60`, `bodyLarge` (Sort/Filter), `neutral70` with a 4pt gap (QuickCheck). Certificates puts it in the content instead. |
| **Top Divider** | `hasTopDivider`, default **false**. 1dp `neutral15`. | `displayTopDivider`, default **true**. 1pt, default color **`neutral10`**. |
| **Bottom Divider** | `hasBottomDivider`, no default. Drawn **under the header, above the content**. | `displayBottomDivider`, default **true**. Drawn **under the label, above the content**. Turns `neutral15` when `isLastItem`. |

Figma's defaults (from the panel) are Background on, Item Count off, Status Indicator off, Additional Info off, Top Divider on and Bottom Divider off. Neither platform's current defaults match them.

Source files: Android `compose/src/main/java/com/isn/empower/compose/composables/BasicAccordion.kt`, `LazyAccordionSection.kt`, `Dividers.kt:50-64`. iOS `Empower/Shared/Views/SwiftUI/Custom Disclosure Style/CustomDisclosureStyle.swift`, `Empower/Shared/Extensions/View+Additions.swift:291-302`.

## 3. Proposed unified API

The parameters have the same names, order and defaults on both platforms. Each Figma boolean + text pair becomes **one optional parameter**, where null/nil means hidden, so a toggle that is on with empty text can't happen.

| Figma property | Parameter | Kotlin | Swift | Default |
|---|---|---|---|---|
| Label | `label` | `String` | `String` | required |
| Expanded | `isExpanded` | `Boolean`, plus `onExpandedChange: (Boolean) -> Unit` | `Binding<Bool>` | required |
| State | `isEnabled` | `Boolean` | `Bool` | `true` |
| Highlighted | `isHighlighted` | `Boolean` | `Bool` | `false` |
| Background | `hasBackground` | `Boolean` | `Bool` | `true` |
| Item Count + Item Count (text) | `itemCount` | `Int?` | `Int?` | `null` / `nil` |
| Status Indicator | `hasStatusIndicator` | `Boolean` | `Bool` | `false` |
| Additional Info + Info | `additionalInfo` | `String?` | `String?` | `null` / `nil` |
| Top Divider | `hasTopDivider` | `Boolean` | `Bool` | `true` |
| Bottom Divider | `hasBottomDivider` | `Boolean` | `Bool` | `false` |
| *(code only)* | `testIdPrefix` | `String` | `String` | required |
| *(code only)* | `content` | `@Composable () -> Unit` | `@ViewBuilder () -> Content` | required |
| *(Android idiom)* | `modifier` | `Modifier` | n/a (view modifiers) | `Modifier` |

`itemCount` is an `Int` so the component owns the formatting and the spoken "N items". Callers stop building count strings.

```kotlin
@Composable
fun ISNAccordion(
    label: String,
    isExpanded: Boolean,
    onExpandedChange: (Boolean) -> Unit,
    testIdPrefix: String,
    modifier: Modifier = Modifier,
    isEnabled: Boolean = true,
    isHighlighted: Boolean = false,
    hasBackground: Boolean = true,
    itemCount: Int? = null,
    hasStatusIndicator: Boolean = false,
    additionalInfo: String? = null,
    hasTopDivider: Boolean = true,
    hasBottomDivider: Boolean = false,
    content: @Composable () -> Unit,
)
```

```swift
public struct ISNAccordion<Content: View>: View {
    public init(
        label: String,
        isExpanded: Binding<Bool>,
        testIdPrefix: String,
        isEnabled: Bool = true,
        isHighlighted: Bool = false,
        hasBackground: Bool = true,
        itemCount: Int? = nil,
        hasStatusIndicator: Bool = false,
        additionalInfo: String? = nil,
        hasTopDivider: Bool = true,
        hasBottomDivider: Bool = false,
        @ViewBuilder content: @escaping () -> Content
    )
}
```

Platform notes:

- **Android:** also expose the header as `ISNAccordionHeader` (same parameters minus `content`). Training Dashboard renders large lists through `lazyAccordionSection`, which needs a header item separate from the rows.
- **iOS:** `CustomDisclosureStyle` replaces the label with a plain `Button`, which likely drops the expanded/collapsed state for VoiceOver (inferred; check with VoiceOver). The new view must set the button trait and the expanded/collapsed value itself.

## 4. Feedback on the Figma model

The model makes sense and covers the real usages. Suggestions, most important first:

1. **Define where Bottom Divider sits.** In code it sits under the header, above the content. That is why Certificates and Worker Forms (both platforms) show it only when collapsed, iOS Document Search only when expanded, and several screens draw their own line after the content. Recommendation: Bottom Divider is the bottom edge of the whole component, after the content when expanded. That removes every `!isExpanded` workaround.
2. **Decide label case.** Figma shows `LABEL` in caps and Android's `AccordionHeaderTitle` forces uppercase. But Trouble Logging In, Written Programs, Hazard Assistant and Sort/Filter use sentence case. Labels often come from the API (company names), so case has to be applied in code, not typed in caps. Recommendation: either add a boolean **Uppercase** property (default on) or rule that the sentence-case screens move to caps.
3. **Decide label size.** Hazard Assistant and LMS Sort/Filter use a 16pt bold title on both platforms; everything else uses 14pt (`subHeader3`). Either add a **Size** variant (Default 14 / Large 16) or move those two screens to 14.
4. **Specify Disabled fully.** Give colors for label, count, info, dot and chevron (`neutral30` is already the disabled text color on both platforms). Say whether Highlighted and Status Indicator are hidden when disabled, and what an expanded accordion does when it becomes disabled (Toolbox Location keeps it as is and ignores taps).
5. **Rename the duplicated "Item Count" text property**, for example to "Count", the way "Additional Info" pairs with "Info". Two properties with the same name are confusing in Dev Mode and in Code Connect.
6. **Highlighted and Status Indicator are always used together today.** On both platforms one flag (`hasUnread` / `isNew`) drives both. Keeping them separate matches Figma 1:1 and is fine, but document the pairing. If design never uses them apart, merging them into one property would prevent mismatches.
7. **Status Indicator needs spoken text.** The blue title and dot are color-only information, and neither platform announces them today. Spec the text ("New" for Training, "Unread" for Bulletins, or one generic string).
8. **Specify what isn't a property but drifts today:**
   - chevron: one asset, 24, `blue100`, vertically centered, down when collapsed and up when expanded. Android has 3 chevron variants (one grey), iOS has 5 implementations.
   - header padding: 4 variants per platform.
   - divider color: `neutral15`, versus iOS's `neutral10` default.
   - label lines: 1 line with ellipsis, wrap, or 1 line collapsed and full when expanded (Hazard, both platforms).
   - whether Background covers the header only or header and content.
9. **Make the content area a slot.** Written Programs uses a `blue5` content background on both platforms. Decide whether that is a component option or a screen choice.
10. **Treat list-level behaviors as usage guidelines, not properties:** single vs multi-open, default expanded state, Expand all / Collapse all (Hazard), auto-expand on search (Bulletins, Documents, Written Programs), and cards with gaps vs a continuous list. The component must stay controlled (state hoisted to the caller) to support all of them.

## 5. Behavior the component owns

These are fixed by the component, not exposed as parameters. Values are pending the §9 answers.

| Aspect | Proposal |
|---|---|
| Label | `subHeader3` / `subheader3` (Manrope Bold 14), `neutral100`; `blue100` when highlighted; `neutral30` when disabled |
| Item count | `bodySmall` (Medium 14), `neutral60`, 8 after the label |
| Status indicator | 8×8 `blue100` circle, 8 after the count |
| Additional info | `bodySmall`, `neutral60`, 8 below the label |
| Chevron | one asset (`ic_chevron` / `icChevron`), 24, `blue100`, centered, animated rotation (Android rotates instantly today) |
| Dividers | 1dp / 1pt, `neutral15` |
| Background | `neutral0` when on, transparent when off |
| Touch target | min 48dp / 44pt; the whole header is tappable |
| Accessibility | the header is one element with role Button and state Expanded/Collapsed; disabled is announced; the chevron is decorative; the count reads "N items"; the status indicator is announced |
| Animation | platform-native: Android fade + expandVertically, iOS spring |

Today only Android's Trouble Logging In sets role, state description and minimum height. No iOS accordion has accessibility modifiers, and Android's chevron description is a hardcoded, untranslated "Chevron Icon".

## 6. Screen inventory (Android ↔ iOS)

BA = `BasicAccordion`, BAH = `BasicAccordionHeader`, DG = `DisclosureGroup`, style = `customDisclosureStyle`.

| Screen | Android | iOS | Figma properties used | Cross-platform drift |
|---|---|---|---|---|
| Training Dashboard | `TrainingSectionHeader` (custom) + `lazyAccordionSection` | DG + style | Label, Count, Highlighted, Status, Background, dividers | count style (`bodySmall` vs `subheader3` `.gray` `"  N"`) |
| Bulletin Board | `HiringClientAccordion` (fully custom) | DG + style | same as above | count style (`subHeader3.medium` vs `bodySmall`) |
| Favorites / Document Search | `DocumentsSection` (BA + BAH) | DG + style (2 screens) | Label, Count, dividers | iOS Search shows the bottom divider only when expanded |
| Training Certificates | BA + BAH | DG + style | Label, Additional Info (ISN ID), dividers | ISN ID in the header when expanded (Android) vs first content line (iOS) |
| Worker Forms | `WorkerFormOwnerGroupAccordion` (BA + BAH) | DG + style | Label, Background, dividers; Disabled when offline? | haptic on Android only |
| Written Programs | BA + custom header | DG + style | Label (not uppercase), Bottom Divider | title `subHeader3` vs `bodySmall` bold; both use a `blue5` content background |
| Hazard Assistant | BA + custom header, inside a card | DG + style (trailing chevron), inside a card | Label (16pt, wraps when expanded), Top Divider | aligned; both have Expand all |
| LMS Sort/Filter | BA + BAH | DG + style | Label (16pt, not uppercase), Additional Info | aligned |
| Training Groups | BA + BAH, `grey25` background | DG with the system style and negative padding | Label, Additional Info | chevron and background differ |
| QuickCheck multilevel group | BA + custom header | DG with the system style | Label, Additional Info | near-copy of Training Groups, with different colors on both platforms |
| QuickCheck requirements | BA + custom header, grey chevron | DG with the system chevron, grey tint | Label, Additional Info | grey chevron on both (`neutral70` vs `neutral60`) |
| Trouble Logging In | BA + custom header (PBI 403668) | no accordion found | Label (sentence case), Bottom Divider | n/a |
| Toolbox Location | no accordion found | DG with the system style, in a `List` | Label, Disabled | n/a |

## 7. Other findings to handle during migration

- **Test IDs.** Bulletins uses the same IDs on both platforms (`BulletinBoardSectionTitle{i}`, `BulletinBoardSectionCount{i}`), which suggests shared UI automation. Other screens use unrelated schemes (`{origin}SectionHeader{i}`, `WorkerFormsListDisclosureSection{i}`…), and iOS QuickCheck and Training Multilevel repeat one ID on two elements. Confirm with QA before the component standardizes ID suffixes.
- **Index-keyed expansion state** (Android Documents and Training Groups; iOS Bulletins, Document Search and QuickCheck) can attach the state to the wrong section after a sort or filter (inferred). Prefer stable keys when migrating.
- **iOS Written Programs** computes `isLastItem` from the filtered list while iterating the sorted one (`WrittenProgramsView.swift:98-134`).
- **Haptics on toggle:** Android Worker Forms and Written Programs; iOS Written Programs only. Pick one rule.
- **Pressed feedback:** Android shows a ripple on most headers but none on Written Programs, Hazard and QuickCheck; iOS shows none. Pick one rule.
- **No expand/collapse analytics** on either platform, and **no UI tests** for accordions. The only tests are ViewModel tests: Android's Trouble Logging In toggle, and iOS's Bulletins expand-all.

## 8. Suggested path

1. Answer §9 with design, update the Figma component, and publish it to the Empower Design System library.
2. Build `ISNAccordion` on both platforms with the §3 API as one cross-platform PBI (`/orchestrate-feature`, then the `/speckit.*` flow). Android: `compose/.../designsystem/components/accordion/`, plus `ISNAccordionHeader` for lazy lists. iOS: `StyleKit/StyleKit/Components/ISNAccordion/`.
3. Map the Figma component to both implementations with Code Connect, so Dev Mode shows the real API.
4. Migrate screen pairs (same screen, both platforms, one PBI each). Start with Bulletins and Training Dashboard: they use the most properties and are fully custom on Android. Each migration is a visible change (spacing, colors, case), so it needs design sign-off and before/after screenshots. It is not a behavior-preserving refactor.
5. After the last caller moves, delete `BasicAccordionHeader`, the `AccordionHeader*` composables, `CustomDisclosureStyle` and `customDisclosureStyle`. Keep `BasicAccordion` and `lazyAccordionSection` only if `ISNAccordion` uses them internally.

Trouble Logging In (PBI 403668, in progress) builds its header locally without touching `BasicAccordion`, so it can move to `ISNAccordion` later without conflict.

## 9. Open questions for design

1. Bottom Divider: under the header, or at the bottom of the whole component? (§4.1)
2. Uppercase: a property, or always caps? (§4.2)
3. Size: one label size, or Default/Large? (§4.3)
4. Label lines: 1 line with ellipsis, wrap, or wrap only when expanded?
5. Disabled: colors, interaction with Highlighted and Status Indicator, and behavior when expanded. (§4.4)
6. Background: header only, or header and content? Is the token `neutral0`? Is the `blue5` content background part of the component?
7. Divider color: `neutral15` or `neutral10`?
8. Header padding value(s).
9. Are Highlighted and Status Indicator ever used independently?
10. Spoken text for the Status Indicator: "New", "Unread", or one generic string?
11. Pressed feedback (ripple/highlight) and haptics: yes or no?
12. Chevron when disabled: `neutral30`, `neutral20`, or hidden?

## Appendix: tokens

Both platforms define these tokens with identical values (`IsnColors.kt`, `Color+Additions.swift`, `Typography.kt`, `UIFont+Additions.swift`). No new tokens are needed; standardization is about which ones each part uses.

| Token | Value | Accordion role |
|---|---|---|
| `blue100` | #3B74D4 | chevron, highlighted label, status dot |
| `blue5` | #F5F8FD | Written Programs content background |
| `neutral0` | #FFFFFF | background (iOS sometimes uses the `.white` literal) |
| `neutral10` | #ECECEC | iOS default divider |
| `neutral15` | #E0E0E0 | Android default divider |
| `neutral20` | #CCCCCC | disabled chevron candidate |
| `neutral30` | #B3B3B3 | disabled text |
| `neutral60` | #757575 | count, additional info |
| `neutral70` | #5A5A5A | QuickCheck titles and chevron |
| `neutral100` | #000000 | label (iOS sometimes uses the `.black` literal) |
| `subHeader3` / `subheader3` | Manrope Bold 14 | label |
| `subHeader2` / `subheader2` | Manrope Bold 16 | 16pt labels (Hazard, Sort/Filter) |
| `bodySmall` | Manrope Medium 14 | count, additional info |
