---
name: ios-expert
description: Use when analyzing, planning, implementing, or reviewing work that touches MyIsn.iOS. Routes a hub session to the repo's own CLAUDE.md/AGENTS.md, StyleKit design system, graphify graph and skill catalog, and to the right repo skill per task type. Methodology only; no product code.
---

# iOS Expert

A routing layer for hub sessions. `repos/MyIsn.iOS/` holds the facts; this skill says what to read first and which repo skill to hand work to. A hub session doesn't run the repo's hooks, register its skills or load its MCP servers (e.g. its `figma` server); reading a file there may load the repo's `CLAUDE.md`, but read `CLAUDE.md` and `AGENTS.md` explicitly anyway (see `CLAUDE.md` > "Code Exploration in Product Repos"). Resolve the path from `workspace.config.json` and confirm it with `ls`.

## When to use

- `/orchestrate-feature` or a `speckit-*` skill (`/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, `/speckit-finish`) works on a `ios` work item.
- Any SwiftUI work, or mapping a design to StyleKit.
- Not for Android-only or Mockoon-only work; see `android-expert` for Android.

## Read before you act

1. `repos/MyIsn.iOS/CLAUDE.md` - it imports `AGENTS.md` and adds Claude-specific rules (invoke `figma-implement-ios` before writing view code for a Figma spec; ask before generating tests after ViewModel changes).
2. `repos/MyIsn.iOS/AGENTS.md` - the single source of truth: pre-work protocol (branch hygiene, `.ai-logs/`, default branch `master`), MVVM screen file layout, navigation registration (`AppRoute` + `AppRouteViewBuilder`), Swift Testing rules, SwiftLint, secrets handling.
   - Alongside it, the hub's [`constitution/ios/ios-constitution.md`](../../../constitution/ios/ios-constitution.md) - the iOS team's constitution: principles I–X and the Hard Constraints that the `speckit-*` skills check. **When building iOS code it has the higher priority**: where it disagrees with `AGENTS.md`, the constitution wins (hub constitution §4). The one known exception is SSL pinning (principle VIII), which follows `AGENTS.md` (no pinning, MOB-I-01) until the iOS tech lead amends VIII (the profile's `## Open questions`).
3. `repos/MyIsn.iOS/README.md` - onboarding and build prerequisites. The repo has no `docs/` folder.
4. Design system, only for UI work: `repos/MyIsn.iOS/StyleKit/StyleKit/` (`Components`, `Resources/Colors.xcassets`, `Resources/Fonts`, `ShadowStyles`, `ButtonStyles`, `StyleKit.docc/StyleKit.md`; the Xcode subproject is `StyleKit/StyleKit.xcodeproj`), plus the hub's `docs/engineering/style-guide.md` (mandatory before UI changes).
5. Graphify: `ls repos/MyIsn.iOS/graphify-out/graph.json`. If present, run `graphify query "<question>"` from inside the repo before grepping. If absent (true at the time of writing), explore normally.
6. Repo skill catalog: `repos/MyIsn.iOS/.claude/skills/` (mirrored in `.github/skills/`). Re-list it, since it changes.

## Delegate to the repo skill

Mapping owned by the stack profile, [`constitution/ios/ios-speckit-profile.md`](../../../constitution/ios/ios-speckit-profile.md) `## Repo skills`; summary, verified against the repo's skill folders:

| Task | Skill |
|---|---|
| New screen (ViewModel, +Requests, +Alerts, View, navigation) | `screen` |
| Service from an OpenAPI/Swagger YAML | `service` |
| Feature flag (iOS only) | `feature-flag`; for both apps use `/add-cross-platform-feature-flag` |
| Implement from a Figma spec | `figma-implement-ios` (needs the claude.ai Figma connector in a hub session; a new StyleKit component's `xcodebuild build` check is run by the user) |
| ViewModel unit tests | `unit-test` |
| Test fixtures | `fixture` |
| Roll a StyleKit component out over legacy call-sites | `ds-migration` |
| Audit UI pattern implementations | `component-audit` |
| Localized strings from a spreadsheet | `add-translation` |
| Stress-test a plan or design | the hub's `grill-me` (newer; the repo's copy asks one question at a time) |
| PR description (outside the Spec Kit flow; inside it `/speckit-finish` writes it) | `pr-summary-creator` |

Repo skills aren't registered in a hub session: read `repos/MyIsn.iOS/.claude/skills/<skill>/SKILL.md` (a link to `.github/skills/`) and follow it. With no matching skill, implement by hand.

## Commands

Use only commands documented in `repos/MyIsn.iOS/AGENTS.md` and `README.md`. The exact commands, and who runs them (the user builds and tests on iOS), live in the profile's `## Build, lint and test`; link to it rather than restating them in plans. Tests depend on the English (US) simulator language, per `AGENTS.md`.

## Rules for hub artifacts

- Name the affected area (`Empower/Screens/<Feature>`, `Networking`, `StyleKit`) and respect the MVVM and centralized-navigation conventions.
- Do not invent targets, schemes, tokens, components or commands. Anything not confirmed by the files above is an Open Question.
- Never touch `secrets.txt` or `Empower/Keys.swift`; use existing StyleKit components rather than new ad-hoc UI.
- Specs, plans and tasks live in the hub; code lives only in `MyIsn.iOS` on its own branch (see `CLAUDE.md`).
- Do not commit or push from a hub session.
