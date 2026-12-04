---
name: speckit-pull-request
description: Open the draft pull request for one work item from its finish.md — checks the Ready for PR verdict (gate 3), shows the exact title, body and command, and creates the draft only after explicit confirmation (gh for the GitHub repos, az for Mockoon). Ends with the hand-off for committing the hub's work item files. Never pushes, merges or marks ready. User-invoked; run on the work item's branch after /speckit-finish.
argument-hint: ""
disable-model-invocation: true
---

# speckit-pull-request

Replaces the hub's former `/speckit.pull-request` command. Creating a PR is an outward-facing action: always show the draft and wait for explicit confirmation, even when the verdict is Ready.

## Step 1 — Check gate 3

1. Locate the work item, stack, repo and profile as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. Read `<refinementDir>/finish.md`. If it's missing, refuse and point to `/speckit-finish`.
3. If the verdict isn't `Ready for PR`, warn explicitly with the recorded reasons.
   - Continue only if the user says so in this conversation.
   - Then add the override to `finish.md` → Risk acceptances and overrides, and put a line at the top of the PR body: `⚠️ Opened without a Ready for PR verdict: <reason>`.
4. **Freshness:** compare `finish.md`'s **Head** with `git -C <repo> rev-parse --short HEAD`. If they differ, the verdict is stale: warn and recommend re-running `/speckit-finish`.

## Step 2 — Branch and remote

- The repo must be on the work item's branch. Never open a PR from a default or protected branch.
- **The branch must be pushed.** Check `git -C <repo> ls-remote --heads origin <branch>`. If it isn't there, tell the user to run `git -C <repo> push -u origin <branch>`. Never push yourself; the hub's settings deny it.
- **Base:** the profile's default branch.

## Step 3 — Draft

1. **Title and body:** take them from `finish.md` section B; add the section A checklist under the body when the template has no place for it.
2. **Work-item link:** make sure the body has `AB#<id>` on GitHub. On Azure Repos, use `--work-items <id>`.
3. **Show the user:**
   - repo, head → base;
   - title;
   - the full body;
   - the exact command you will run.

   Ask for explicit confirmation.

## Step 4 — Create (only after confirmation)

Pick the tool from the profile's `## Identity`:

**GitHub** (MyIsn.iOS, MyIsn.Android):
1. Check `gh auth status`.
2. Write the body to a scratchpad file.
3. From inside the repo, run:

```bash
gh pr create --draft --base <default> --head <branch> --title "<title>" --body-file <scratchpad>/pr-body.md
```

**Azure Repos** (Mockoon):

```bash
az repos pr create --org https://dev.azure.com/isnsoftware/ --project ISN --repository Mockoon \
  --source-branch <branch> --target-branch <default> --title "<title>" \
  --description "<line 1>" "<line 2>" --work-items <id> --draft true
```

**If it fails:** the tool may be missing or not logged in (`gh auth login`, or `az login` plus `az extension add --name azure-devops`). Say so and hand over the title and body to create the PR by hand.

## Step 5 — Summary

| Repo | Branch | PR URL | Work item linked |
|---|---|---|---|

Add the PR URL to `finish.md` under the verdict.

## Step 6 — Hub hand-off

The work item's hub files (`pbi.md`, `spec.md`, plan artifacts, `tasks.md`, `smoke-tests.md`, `finish.md`, and any `docs/engineering/` or `docs/product/` file a `[HUB]` task edited) live on the hub branch and are still uncommitted. Until they're committed, they follow the user to the next work item, and `/speckit-specify` refuses to start.

1. Run `git status --porcelain` in the hub and list what is uncommitted, grouped as the work item folder, `[HUB]` files and anything else. Never include "anything else" in the suggestion without asking.
2. Print a ready-to-paste block for the user, with the message written by `commit-message` for the hub:

   ```bash
   git add <work item folder> <[HUB] files>
   git commit -m "docs: Add ADO-<id> Spec Kit artifacts" -m "<one line: spec, plan, tasks, smoke tests, finish verdict, PR URL>"
   git push -u origin <hub branch>
   ```

3. Remind them to merge the hub branch into the hub's default branch, by their own PR or process, then switch back to it before the next `/speckit-specify`.

Never stage, commit or push the hub yourself.

## Rules

- Always a draft. Never mark it ready, merge, push or close.
- Never creates anything without the user's explicit confirmation in this conversation.
- One product repo per run: the work item's stack repo. In the hub it writes only `finish.md` (the PR URL and any override).
