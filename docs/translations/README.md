# Translations — Android vs iOS

One spreadsheet per feature comparing every user-facing string of `MyIsn.Android` and `MyIsn.iOS` across the 8 supported languages: English (source), Portuguese (pt-BR), Spanish, French, Dutch, German, Italian, and Norwegian (Bokmål).

Generated on 2026-12-14 from the local working trees: `MyIsn.Android` on `feature/428508-replace-isn-id-error-dialogs-with-bottom-sheet-alert` (not yet merged into `master`) and `MyIsn.iOS` on `master` by [`build_translation_matrix.py`](../../.claude/skills/cross-platform-translation/scripts/build_translation_matrix.py). Don't edit the `.xlsx` files by hand; regenerate them. Rules and workflow: [`cross-platform-translation` skill](../../.claude/skills/cross-platform-translation/SKILL.md).

## How to read a sheet

- **Android** and **iOS** tabs: every string of the feature on that platform, in the same layout as the translation team's sheet (`Strings_For_Translations_*.xlsx`): `Module | Key | English | Portuguese (pt-BR) | Spanish (es) | French (fr) | Dutch (nl-NL) | German (de-DE) | Italian (it-IT) | Norwegian (nb-NO)`. `Module` is the Android module (`compose`/`app`) or the iOS catalog (`General`, `QuickCheck`, …, `InfoPlist`). Plurals get one row per category (`key[one]`, `key[other]`). A `[many]` row with an empty English cell is a category English doesn't use but fr/es/it/pt need (Android only; iOS has no `many` forms). An empty cell means the translation is missing.
- **Summary** tab: row counts per status, the number of rows that differ per language, and issue counts.
- **Android vs iOS** tab: one row per string, filterable. Columns: `Status`, `Differs in` (languages), `Issues`, Android/iOS key and source (module/region or catalog), then an Android and an iOS column for each language. Cells that differ are red.
  - `Same on both`: same English and the same translations (placeholders and quote style normalized).
  - `Differs`: same English, and at least one language translated differently.
  - `Android only` / `iOS only`: present on one platform. `(same text: key)` means the other platform has the same English under that key in another feature.
  - `Issues`: `missing`, `not translated` (value equals English), `placeholder mismatch` (vs. that platform's English), `protected term altered`, `pt-PT wording`.

Strings are paired by normalized English, so a string reworded on one platform shows up as two one-sided rows.

## Files

| File | Feature | Same | Differs | Android only | iOS only | Issues |
|---|---|---|---|---|---|---|
| [01-login-onboarding.xlsx](01-login-onboarding.xlsx) | Login & Onboarding | 26 | 48 | 46 | 16 | 11 |
| [02-trouble-logging-in.xlsx](02-trouble-logging-in.xlsx) | Trouble Logging In | 15 | 0 | 12 | 7 | 0 |
| [03-home.xlsx](03-home.xlsx) | Home | 29 | 43 | 34 | 7 | 13 |
| [04-connections-companies.xlsx](04-connections-companies.xlsx) | Connections & Companies | 34 | 45 | 25 | 15 | 2 |
| [05-isn-id-wallet.xlsx](05-isn-id-wallet.xlsx) | ISN ID & Wallet | 3 | 9 | 8 | 10 | 4 |
| [06-documents.xlsx](06-documents.xlsx) | Documents | 49 | 75 | 68 | 24 | 11 |
| [07-quick-check.xlsx](07-quick-check.xlsx) | QuickCheck | 38 | 93 | 38 | 17 | 13 |
| [08-training.xlsx](08-training.xlsx) | Training & LMS | 55 | 96 | 60 | 23 | 2 |
| [09-worker-forms.xlsx](09-worker-forms.xlsx) | Worker Forms | 36 | 30 | 11 | 21 | 16 |
| [10-hazard-assistant.xlsx](10-hazard-assistant.xlsx) | Hazard Assistant | 25 | 26 | 4 | 13 | 14 |
| [11-toolbox-talks.xlsx](11-toolbox-talks.xlsx) | Toolbox Talks | 17 | 54 | 12 | 8 | 102 |
| [12-acknowledgements-written-programs.xlsx](12-acknowledgements-written-programs.xlsx) | Acknowledgements & Written Programs | 12 | 34 | 11 | 9 | 0 |
| [13-bulletin-board.xlsx](13-bulletin-board.xlsx) | Bulletin Board | 9 | 15 | 2 | 1 | 0 |
| [14-visitor-management.xlsx](14-visitor-management.xlsx) | Visitor Management (VMS) | 40 | 24 | 25 | 3 | 1 |
| [15-profile-account.xlsx](15-profile-account.xlsx) | Profile & Account | 33 | 75 | 38 | 27 | 1 |
| [16-settings-security-permissions.xlsx](16-settings-security-permissions.xlsx) | Settings, Security & Permissions | 9 | 22 | 21 | 28 | 9 |
| [17-notifications.xlsx](17-notifications.xlsx) | Notifications | 12 | 19 | 15 | 11 | 2 |
| [18-common.xlsx](18-common.xlsx) | Common, Dialogs & Errors | 27 | 25 | 105 | 46 | 0 |
| [19-developer-options.xlsx](19-developer-options.xlsx) | Developer Options (Android debug menu, mostly not translatable) | 0 | 0 | 124 | 0 | 0 |

## Main findings (2026-11-13)

- **Divergence is the norm.** 1,195 strings share the same English on both apps (matched case-insensitively). Only 453 are identical everywhere; 742 (62%) differ in at least one language. Portuguese diverges most, then es, fr, and nl. 113 rows also differ in English casing or punctuation (e.g. "DESCRIPTION" vs "Description"), but most differences are different wording for the same UI.
- **Wrong language or meaning (examples):**
  - iOS `nl-NL` "Details" is Portuguese ("Detalhes"), in `add.detailsButton`.
  - Android `nl` `worker_form_survey_text_field_text_multiple_errors` is Portuguese.
  - iOS `pt` "Contractor Company" became "Empresa Contratante" (hiring client), which inverts the meaning.
  - Android `pt` `terms_and_conditions_description_approval_required_part1` doesn't match its English.
- **Placeholder drift:** Android Worker Forms character-limit errors use `%s` in English and `%d` in pt/es/fr/nl. That's a crash risk if a String is passed.
- **"Toolbox Talk" is translated on both apps** (de/es/fr/nl/nb), which contradicts the protected-term rule. This needs a product decision. See the skill's *Known conflict*.
- **Untranslated values:** a few strings in some languages still equal the English text (e.g. "Discard Changes" in es, Hazard Assistant/home cards in nl).

## Validation (2026-11-13)

Checked independently of the generator, by re-reading the resource files and comparing them with the `Android`/`iOS` tabs of all 19 files:

| | Android | iOS |
|---|---|---|
| Strings in the app's resource files (plural categories expanded) | 1,841 | 1,478 |
| In the sheets / missing / duplicated / wrong value | 1,841 / 0 / 0 / 0 | 1,478 / 0 / 0 / 0 |
| Not translatable (excluded from the translation check) | 156 (`translatable="false"`) | 3 (`shouldTranslate: false`) |
| Translation cells checked / empty | 11,795 / 0 | 10,325 / 6 |

Out of scope, on purpose: Android `environment.xml` (auth config) and `font_certs.xml`, and one stale iOS key (`User Photo`).

**iOS empty translations:**
- `Documents.favoritesType` has an empty value in **es** and **fr**. The "couldn't retrieve favorites" alert (`FavoritesViewModel+Alerts.swift`) shows a blank word there. Real bug.
- `General.wAck_list.items[zero]` is missing in pt and nl-NL. It falls back to `other`, which is correct, so there's no visible effect.

**Text that never reaches these sheets (hardcoded in code, always English).** Found by a pattern scan of production code (previews, design-system samples and dev menus excluded). The scan is not exhaustive:
- Android `contentDescription` read by TalkBack:
  - `SortFilterDialog.kt` ("Sorting by …", "Filtering by …")
  - `SettingsScreen.kt` ("Chevron Icon")
  - `NotificationSettingsScreen.kt`
  - `Buttons.kt`, `Pill.kt`, `OfflineState.kt`, `IsnDocument.kt`, `Acknowledgement.kt`, `TrainingCertificate.kt` ("… Icon")
- iOS `ProfileHeaderView.swift`: `accessibilityLabel(Text("User Photo"))` and `Text("Account Details")`. They point at a `Localizable` table that doesn't exist, so they're never translated.
