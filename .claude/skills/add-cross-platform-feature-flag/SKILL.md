---
name: add-cross-platform-feature-flag
description: Add the same feature flag to both MyIsn.Android and MyIsn.iOS by invoking each platform's own feature-flag skill, keeping the Remote Config key and description identical across both. One platform per session — the second platform runs in its own session with the agreed key. Use whenever a flag is needed on both apps for the same feature — not for a single-platform flag.
argument-hint: "[--platform android|ios] [--key <remote_config_key>] [--purpose \"<what the flag gates>\"]"
disable-model-invocation: true
---

# add-cross-platform-feature-flag

Both `MyIsn.Android` and `MyIsn.iOS` already have their own `feature-flag` skill (`MyIsn.Android:feature-flag`, `MyIsn.iOS:feature-flag`) — each wires a flag through that repo's own Firebase Remote Config plumbing correctly on its own. This skill exists for exactly one gap: **nothing today keeps the two platforms' flag key naming in sync.** A real example already found in this codebase: the Courses/LMS v2→v3 split is the same conceptual flag on both platforms, but is named `key_learning_management_system` on Android and `lms_library` on iOS (see `docs/product/features/courses-lms.md`) — this skill exists to stop that pattern from happening again, not to fix that specific one (don't rename an existing shipped flag as a side effect of running this skill).

This is a thin orchestration wrapper — it does not reimplement flag wiring itself. It always delegates the actual file changes to each platform's own skill.

**One app per session.** A session never edits both apps ([constitution §11](../../../constitution/hub/hub-constitution.md#11-platform-autonomy)). So the key is agreed once, the first platform is done in this session, and the second platform is done in a second session that receives the same key. Writing product code here is one of the two narrow exceptions outside the Spec Kit flow ([constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)), with the same boundary rules as `/speckit-implement`.

## Step 1 — Define the flag once, for both platforms

If the arguments already give `--key` and `--platform` (a second-session run), skip to Step 2: the key is settled and must not be renegotiated.

Otherwise ask (if not already given):

- **Purpose** — one sentence, what this flag gates.
- **Scope** — both platforms (default), or explicitly one-sided (if only one platform needs it, tell the user to just invoke that platform's own `feature-flag` skill directly instead — this skill isn't needed for a single-platform flag).
- **Remote Config key** — propose one if the user hasn't given one (short, `snake_case` or the repo's existing convention — check a couple of existing keys in each repo's own feature-flag model first, read-only, e.g. Android's `FeatureFlag.kt` / iOS's `FeatureFlags.swift`, and match whichever convention each already uses for its *own* key strings — the key can still be identical in value across both even if each repo's surrounding Kotlin/Swift identifier naming differs).
- **Which platform this session does first** — Android or iOS. The other one goes to the second session.

**The Remote Config key value itself must be identical on both platforms unless the user explicitly says otherwise.** If the user gives two different key names without stating a reason, stop and ask them to confirm that's intentional before proceeding — don't silently accept drift.

## Step 2 — Resolve workspace paths and confirm scope

Read `workspace.config.json`, confirm the repo for this session's platform is present with `ls`. If it isn't present, say so and stop rather than fabricating what its skill would have done.

## Step 3 — This session's platform

1. Check `git -C <repo path> branch --show-current` — the hub's convention (`feature/ADO-<task-id>-<slug>` or `bugfix/ADO-<task-id>-<slug>`); confirm with the user if it doesn't match, and refuse on a protected branch (constitution §4).
2. Run that repo's `feature-flag` skill, giving it the flag's purpose and the agreed Remote Config key. A hub session doesn't register a product repo's skills, so read `<repo path>/.claude/skills/feature-flag/SKILL.md` and follow it (use the Skill tool only if `feature-flag` is listed as available). Hub rules still apply: skip any commit/stage step, and leave builds and tests to whoever the stack profile says runs them.
3. Report what it changed (files touched).
4. **Second-session run only:** read the other app's flag file (read-only) and confirm the same key is there. A mismatch is reported, never fixed here.

## Step 4 — Hand off the other platform

Print a ready-to-paste block for a second Claude Code session (a separate session, so this one never edits the other app):

```text
/add-cross-platform-feature-flag --platform <other platform> --key <key> --purpose "<purpose>"
```

Skip this step on a second-session run.

## Step 5 — Summarize

```markdown
## Cross-Platform Feature Flag: <key>

| Platform | Remote Config key | Files changed | Status |
|---|---|---|---|
| MyIsn.Android | <key> | ... | Done here / Pending (second session) / Verified |
| MyIsn.iOS | <key> | ... | Done here / Pending (second session) / Verified |

Key matches across both platforms: Yes | Pending second session | No — <reason if intentionally different>
```

Next step for the repo just changed: `/commit-message` for that repo (the user commits). If the flag belongs to a work item, continue that work item's own flow instead (`/speckit-implement` uses the stack's own `feature-flag` skill). Remind the user of the out-of-band step: the key must also be created in the Firebase Remote Config console (each profile's `## Out-of-code checklist`).

## Rules

- Never invent a Remote Config key without asking — see Step 1.
- Never silently give each platform a different key name for what's meant to be the same flag.
- Edit only one app per session; the other app is read only to verify the key. Never use the one-repo hook's override for this skill.
- Always check the branch before invoking a platform skill (Step 3.1) — this writes product code, same boundary rules as `/speckit-implement`.
- If only one platform is actually in scope for this flag, don't use this skill — tell the user to use that platform's own `feature-flag` skill directly.
- This skill does not touch `/speckit-plan`/`/speckit-tasks`. Inside the Spec Kit flow each work item has one stack, so `/speckit-implement` uses that stack's own `feature-flag` skill (the `feature-flag` row of the profile's `## Repo skills`).
- Never commit or push.
