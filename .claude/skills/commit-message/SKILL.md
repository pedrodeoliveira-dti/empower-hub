---
name: commit-message
description: Print a ready-to-paste commit title and body for the current changes in one product repo, following that repo's commit convention from its Spec Kit stack profile. Never stages or commits. Called by /speckit-implement after each approved phase; also usable directly ("commit message for the iOS changes").
argument-hint: "[repo or stack] [--type=<type>] [--context=\"<why>\"]"
---

# commit-message

Generalized from the `commit-description` skill in `MyIsn.iOS`. It only prints a message; the user always commits.

## Step 1 — Pick the repo and its convention

1. **Repo**, in order:
   - the argument (repo name or stack);
   - the current work item's stack, located as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills);
   - otherwise ask.

   Resolve the path from `workspace.config.json` and confirm it with `ls`.
2. Read the profile's `## Commit messages`. When it says the convention isn't documented, use `<type>: <description>` and say so in the output.

## Step 2 — Read the changes

- `git -C <repo> status --porcelain`, `git -C <repo> diff`, `git -C <repo> diff --cached`, and the untracked files.
- If nothing changed, say so and stop.
- **Intent:** take it from the conversation, e.g. the phase and tasks `/speckit-implement` just finished. Without context, do a quick review of the diff.

## Step 3 — Compose

- **Title:** the profile's format, types, length limits and casing. Infer the type from the change (new behavior → `feat`, fix → `fix`, tests only → `test`…); `--type` overrides it.
- **Body:** what changed and why, wrapped as the convention says. Leave it out for trivial changes.
- **Footer:** the work-item reference, in the form the convention uses (e.g. `Closes #ADO-<id>`), and only if the convention has one. Take the ID from the branch name.
- **Never mention the hub** in the message: no `.claude`, `docs/pbis`, task IDs or skill names. Product history must stand on its own (constitution §4).

## Step 4 — Output

- The message as one plain copy-paste block.
- The files it covers, with `+/-` line counts.
- Then stop: don't stage, don't commit, don't ask whether to commit.
