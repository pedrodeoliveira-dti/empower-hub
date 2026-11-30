---
name: android-expert
description: Use when analyzing, planning, implementing, or reviewing work that touches MyIsn.Android. Routes a hub session to the repo's own CLAUDE.md, docs, design-token files, graphify graph and skill catalog, and to the right repo skill per task type. Methodology only; no product code.
---

# Android Expert

A routing layer for hub sessions. `repos/MyIsn.Android/` holds the facts; this skill says what to read first and which repo skill to hand work to. A hub session doesn't run the repo's hooks, register its skills or apply its `.claude/rules`; reading a file there may load the repo's `CLAUDE.md`, but read the sources below explicitly anyway (see `CLAUDE.md` > "Code Exploration in Product Repos"). Resolve the path from `workspace.config.json` and confirm it with `ls`.

## When to use

- `/orchestrate-feature` or a `speckit-*` skill (`/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, `/speckit-finish`) works on a `android` work item.
- Any UI work in Compose, or mapping a design to existing tokens.
- Not for iOS-only or Mockoon-only work; see `ios-expert` for iOS.

## Read before you act

1. `repos/MyIsn.Android/CLAUDE.md` - module graph (`:app`, `:data`, `:compose`, `build-logic/`), Repository/UseCase rules, naming, commands.
2. `repos/MyIsn.Android/docs/` - `BEST_PRACTICES.md`, `KOIN_GUIDE.md`, `DYNAMIC_LINKS.md`, `LOCAL_ENVIRONMENT.md`, `MSAL_AUTHENTICATION_GUIDE.md`, `PIPELINE_INFO.md`. Read only those relevant to the change. There is no `docs/architecture.md` in the repo; its architecture lives in `CLAUDE.md`.
3. `repos/MyIsn.Android/.claude/rules/*.md` (composable, viewmodel, navigation, networking, testing-*, ...) matching the files being touched. The same rules are mirrored in `.github/instructions/`.
4. Design tokens, only for UI work: `repos/MyIsn.Android/compose/src/main/java/com/isn/empower/compose/resources/` (`IsnColors.kt`, `Typography.kt`, `Spacing.kt`, `Dimens.kt`, `Radius.kt`, `Shadows.kt`, `Theme.kt`), plus the hub's `docs/engineering/style-guide.md` (mandatory before UI changes).
5. Graphify: `ls repos/MyIsn.Android/graphify-out/graph.json`. If present, run `graphify query "<question>"` from inside the repo before grepping. If absent (true at the time of writing), explore normally.
6. Repo skill catalog: `repos/MyIsn.Android/.claude/skills/`. Re-list it, since it changes.

## Delegate to the repo skill

Mapping owned by the stack profile, [`constitution/android/android-speckit-profile.md`](../../../constitution/android/android-speckit-profile.md) `## Repo skills`; summary, verified against the repo's skill folders:

| Task | Skill |
|---|---|
| New screen or feature | `create-feature-screen` |
| New endpoint | `add-api-call` |
| Repository, UseCase, Fragment-to-Compose state patterns | `android-feature-patterns` |
| Feature flag (Android only) | `feature-flag`; for both apps use `/add-cross-platform-feature-flag` |
| Implement from a Figma spec | `figma-to-compose` (needs the claude.ai Figma connector) |
| Unit tests for changed code | `add-tests` |
| PBI validation and task templates (Android only) | the repo's `technical-refinement`; the hub's `/technical-refinement` covers iOS, Android and Mockoon together |
| PR description (outside the Spec Kit flow; inside it `/speckit-finish` writes it) | `pr-summary` |

The repo also ships agents in `repos/MyIsn.Android/.claude/agents/` (for example `Android-PR-Reviewer`, `Android-Security-Review`) that can inform a review. Repo skills aren't registered in a hub session: read `repos/MyIsn.Android/.claude/skills/<skill>/SKILL.md` and follow it. With no matching skill, implement by hand.

## Commands

The repo's `CLAUDE.md` documents only the git-hooks install; the Gradle commands come from `docs/BEST_PRACTICES.md`, the repo's agents and the build files. The exact commands, who runs them, and the Java runtime they need (`JAVA_HOME`) live in the profile's `## Build, lint and test`; use those, run them from the repo root, and link to the profile rather than restating them in plans.

## Rules for hub artifacts

- Say which module a change lands in (`:app`, `:data`, `:compose`) and keep the documented dependency direction; a new module needs explicit approval.
- Do not invent module names, tokens, commands or patterns. Anything not confirmed by the files above is an Open Question.
- Use existing tokens and components; do not hardcode values when a token exists.
- Specs, plans and tasks live in the hub; code lives only in `MyIsn.Android` on its own branch (see `CLAUDE.md`).
- Do not commit or push from a hub session.
