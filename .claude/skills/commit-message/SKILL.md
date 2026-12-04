---
name: commit-message
description: Print a ready-to-paste commit title and body for the current changes in one product repo (following its Spec Kit stack profile's convention) or in the hub itself (following the hub convention in this skill). Never stages or commits. Called by /speckit-implement after each approved phase and for /speckit-pull-request's hub hand-off; also usable directly ("commit message for the iOS changes", "/commit-message hub").
argument-hint: "[repo, stack or hub] [--type=<type>] [--context=\"<why>\"]"
---

# commit-message

Generalized from the `commit-description` skill in `MyIsn.iOS`. It only prints a message; the user always commits.

## Step 1 — Pick the repo and its convention

1. **Repo**, in order:
   - the argument: a repo name, a stack, or `hub`;
   - the current work item's stack, located as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills);
   - the only repo with uncommitted changes, checking the hub root and each product repo in `workspace.config.json`;
   - otherwise ask, listing the repos that have changes.

   Resolve a product repo's path from `workspace.config.json` and confirm it with `ls`. The hub's path is its root.
2. **Convention:**
   - **Product repo:** the profile's `## Commit messages`. When it says the convention isn't documented, use `<type>: <description>` and say so in the output.
   - **Hub:** `<type>: <Description>` — imperative, first word capitalized, no trailing period, subject ≤ 72 characters. Types: `feat` (new skill, agent, hook or capability), `fix` (something broken in the hub), `refactor` (reorganization, moves or renames with no behavior change), `docs` (governance, reference or work item documents), `chore` (tooling and config). Body wrapped at 72, saying what changed and why, grouped by area when the change spans several. A work item's hub files use `docs: Add ADO-<id> Spec Kit artifacts`. This matches the hub's history.

## Step 2 — Read the changes

- `git -C <repo> status --porcelain`, `git -C <repo> diff`, `git -C <repo> diff --cached`, and the untracked files.
- If nothing changed, say so and stop.
- **Intent:** take it from the conversation, e.g. the phase and tasks `/speckit-implement` just finished. Without context, do a quick review of the diff.

## Step 3 — Compose

- **Title:** the convention's format, types, length limits and casing. Infer the type from the change (new behavior → `feat`, fix → `fix`, tests only → `test`, a move or rename → `refactor`…); `--type` overrides it.
- **Body:** what changed and why, wrapped as the convention says. Leave it out for trivial changes.
- **Footer:** product repo only: the work-item reference, in the form the convention uses (e.g. `Closes #ADO-<id>`), and only if the convention has one. Take the ID from the branch name.
- **Product repo: never mention the hub** in the message: no `.claude`, `specs/pbis`, task IDs or skill names. Product history must stand on its own (constitution §4).
- **Hub:** hub paths, file and skill names are the subject matter; name them when they help the reader. Never include secrets or product source code.

## Step 4 — Output

- The message as one plain copy-paste block.
- The files it covers, with `+/-` line counts.
- Then stop: don't stage, don't commit, don't ask whether to commit.
