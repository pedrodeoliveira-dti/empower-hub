---
name: cross-platform-translation
description: Translate, add, review, or audit user-facing strings for MyIsn.Android and MyIsn.iOS so both apps say the same thing, correctly, in every supported language (en, pt-BR, es, fr, nl, de, it, nb). Reuses existing strings and translations across platforms, applies shared language rules (pt-BR, protected terms, register, placeholders, plurals), delegates iOS writes to MyIsn.iOS's own add-translation skill, and regenerates the Android-vs-iOS matrix in docs/translations/. Use for "translate these strings", "add strings on both apps", "check translations", "compare Android and iOS translations", "update the translation sheets". Not for date/number formatting, RTL, or pluralization logic.
---

# cross-platform-translation

Both apps ship the same 8 languages but keep strings in different formats, written separately. The result today (see [docs/translations/](../../../docs/translations/README.md)) is the same English translated differently per platform, wrong-language values, and placeholder drift. This skill keeps **one meaning, one translation, both platforms**.

Methodology only. Edits happen in the product repo, one repo per session ([Constitution §11](../../../constitution/hub/hub-constitution.md#11-platform-autonomy)), never with a commit as a side effect.

## Where strings live

| | MyIsn.Android | MyIsn.iOS |
|---|---|---|
| Files | `compose/src/main/res/values[-xx]/strings.xml` (~1.7k strings, most of the app), `app/src/main/res/values[-xx]/strings.xml` (~50, legacy/app shell) | `Empower/Localized/<Module>.xcstrings` (General, Connection, Documents, HazardAssistant, QuickCheck, Training, TroubleLoggingIn, WorkerForms), `Empower/<locale>.lproj/InfoPlist.strings` (permission prompts, app name) |
| Grouping | `<!--region Screen Name -->` … `<!--endregion-->`, keys `snake_case` prefixed by screen | One catalog per module; keys `screenPrefix.camelCase` with a `comment` |
| Plurals | `<plurals>` with `<item quantity>` | `variations.plural`, or `substitutions` (`%#@arg@`) |
| Placeholders | `%s`, `%d`, `%1$s` | `%@`, `%lld`, `%1$@` |
| Not translatable | `translatable="false"` (dev options, format-only strings) | `shouldTranslate: false` |
| Repo skill | none, follow [Android write rules](#android-write-rules) below | **`add-translation`** in `MyIsn.iOS/.claude/skills/`, delegate to it |

### Languages

| Language | Android folder | iOS locale | Notes |
|---|---|---|---|
| English (source) | `values` | `en` | |
| Portuguese | `values-pt` | `pt` | **Always pt-BR** content |
| Spanish | `values-es` | `es` | |
| French | `values-fr` | `fr` | |
| Dutch | `values-nl` | `nl-NL` | |
| German | `values-de` | `de-DE` | |
| Italian | `values-it` | `it-IT` | |
| Norwegian Bokmål | `values-nb` | `nb-NO` | |

The source of truth for the iOS list is `knownRegions` in `Empower.xcodeproj/project.pbxproj`; for Android, the `values-*` folders (there is no `locales_config.xml`). If a folder or locale is added on one side only, stop and raise it as an Open Question. A new language is a cross-platform decision.

## Language rules

These are the rules in `MyIsn.iOS/.claude/skills/add-translation/SKILL.md` § Language rules, applied to both platforms. Read that section once per session. In short:

1. **pt is pt-BR**: *você*, *tela*, *arquivo*, *celular*, *baixar*, *usuário*, gerund (*carregando*).
2. **Protected terms stay in English**: Hazard Assistant, Toolbox Talk(s), QuickCheck, Empower, ISNetworld, ISN. Inflect the words around them, never the term. *VisitPass* is also kept in English on both apps today; treat it as protected.
3. **Register and glossary**: match the formality already used per language and reuse the existing translation of recurring terms ("Submit", "Retry", "Something went wrong"…). Consistency beats a nicer synonym.
4. **Context decides form**: button vs. title vs. message vs. accessibility label (verb form, sentence vs. Title Case, length; de/nl run ~30% longer).
5. **Placeholders**: same kind and count as the English source (Android `%s`↔iOS `%@`, `%d`↔`%lld`); positional reordering allowed. A `%s` source with a `%d` translation can crash Android (`IllegalFormatConversionException`).
6. **Plurals**: cover every CLDR category the *target* language needs, not just English's `one`/`other`.
7. **New text only.** Never rewrite existing translations to fit these rules as a side effect. Legacy problems go to the report as follow-ups.

**Known conflict (Open Question, don't resolve on your own):** existing strings on *both* apps translate "Toolbox Talk" (de *Toolbox-Talk*, es *Charla de seguridad*, fr *Réunion de chantier*, nl *toolboxgesprek*, nb *verktøykasse-samtale*), which contradicts rule 2. For new text, follow rule 2 unless the user says otherwise, and say so in the review table.

## Workflow

### 1. Scope
Ask (in one message) for whatever is missing: the English strings (or the feature to audit), the target platform(s), the screen/feature, and the work item. Confirm which repo this session edits. Write to one repo per session; read both.

### 2. Reuse before translating
Search the English source of **both** platforms (Android `values/strings.xml` in both modules; every iOS `.xcstrings` `en` value, plurals included, plus `Info.plist`). Classify each string:

| Match | Action |
|---|---|
| Exact on the platform being edited | Reuse the existing key. Don't translate |
| Exact on the **other** platform only | Copy that platform's translations (convert placeholders) and say so. This is what keeps the apps aligned |
| Exact on both, but translations differ | Use the better one per the rules above, and list the divergence as a follow-up. Check `docs/translations/<feature>.xlsx` (status `Differs`) |
| Near (case, punctuation, quotes) | Ask: reuse or new |
| New | Translate (step 3) |

### 3. Draft and review
Draft every new string in **all 8 languages**. Show one review table before writing anything:

| Key (Android) | Key (iOS) | Context | en | pt (pt-BR) | es | fr | nl | de | it | nb |
|---|---|---|---|---|---|---|---|---|---|---|

Add a note under the table for every non-obvious choice (glossary reuse, protected term, copied from the other platform). Write only after explicit approval. When both apps are in scope, the second session reuses this approved table **verbatim** (placeholders converted). It does not re-translate.

### 4. Write
- **iOS**: run `MyIsn.iOS`'s `add-translation` skill (Mode B for new strings, Mode A for a returned sheet) and pass it the approved table. A hub session doesn't register repo skills: read `repos/MyIsn.iOS/.claude/skills/add-translation/SKILL.md` and follow it (use the Skill tool only if it's listed as available). It owns `.xcstrings` round-trip safety, key ordering, `plutil -lint`, and its PBI report.
- **Android**: follow the rules below.

#### Android write rules
- Pick the module the calling code lives in (`compose` for Compose screens, the default; `app` only for strings already used there). Add the key to `values/strings.xml` **and** every `values-xx/strings.xml` in that module, inside the matching `<!--region-->` (create a region named after the screen if none fits). Keep the key order identical across language files.
- Key: `screen_prefix_meaning` in `snake_case`, following the region's existing prefix, unique in the module.
- Escape for Android resources: `\'`, `\"`, `\n`, `&amp;`, `&lt;`, and a leading `@`/`?`. Use `%1$s`/`%1$d` when there is more than one placeholder.
- Plurals → `<plurals>` with every quantity the language needs (e.g. `many` for fr/es/it/pt).
- Non-translatable (format-only, debug) → `translatable="false"` in `values/` only.
- Never hardcode user-facing text or `contentDescription` in Kotlin (see `MyIsn.Android/.claude/rules/accessibility.md`).
- Validate with a text check only (well-formed XML, same key set in every `values-xx` file of the module, placeholder parity). **Ask before** running Gradle, lint, or tests.

### 5. Refresh the matrix and report
After strings change on a platform, ask whether to regenerate the comparison sheets:

```bash
python3 -m venv <scratchpad>/venv && <scratchpad>/venv/bin/pip install openpyxl
<scratchpad>/venv/bin/python .claude/skills/cross-platform-translation/scripts/build_translation_matrix.py
```

It reads both repos (paths from `workspace.config.json`), pairs strings by normalized English, groups them into features, and rewrites `docs/translations/NN-<feature>.xlsx`. Each file has an `Android` tab and an `iOS` tab in the translation team's sheet layout (`Module | Key | English | Portuguese (pt-BR) | … | Norwegian (nb-NO)`), plus `Summary` and `Android vs iOS` tabs. The script also prints per-feature counts. Paste the counts into the table in `docs/translations/README.md`. A new screen region (Android) or key prefix/catalog (iOS) that lands in `common` should be mapped to its feature in the script's `ANDROID_REGIONS` / `IOS_PREFIXES` / `IOS_CATALOG_TO_FEATURE`.

End with a short summary: strings reused / copied from the other platform / newly translated, files changed, divergences and legacy issues left as follow-ups, and the open questions.

## Audit mode ("check the translations of X")
Read-only. Regenerate (or open) the feature's sheet, then report from its `Summary` tab and the `Issues` column: missing values, values equal to English, placeholder mismatches, protected-term changes, pt-PT wording, and `Differs` rows where one platform is clearly wrong (wrong language, wrong meaning). Suggest fixes as a table. Apply them only on request, one repo per session.

## Checklist
- [ ] Both platforms searched before translating; cross-platform matches reused
- [ ] All 8 languages drafted; review table approved before any write
- [ ] pt-BR, protected terms, register/glossary, placeholders, plural categories respected
- [ ] iOS delegated to `add-translation`; Android files edited in every `values-xx` of the right module and region
- [ ] No existing translation rewritten as a side effect; legacy issues listed as follow-ups
- [ ] Gradle/lint/tests only with the user's OK; no commit
- [ ] Matrix regenerated (if strings changed and the user agreed)
