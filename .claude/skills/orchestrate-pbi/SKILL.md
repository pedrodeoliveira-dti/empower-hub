---
name: orchestrate-pbi
description: Fast path for one Azure DevOps work item of one stack — runs the Spec Kit skills in order (specify → clarify → plan → tasks → analyze), stopping at every pause and formal gate, then hands off implementation only after explicit confirmation.
argument-hint: "#<work-item-id>"
disable-model-invocation: true
---

# orchestrate-pbi

Single entry point for "take this work item and get it ready to implement." It chains the `speckit-*` skills so the user doesn't have to type each one.

**Chaining never skips a pause or a gate.** Each skill's own confirmations still apply, and the two formal gates below stop the chain ([constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)).

**How each step runs.** The `speckit-*` skills are user-invoked only, so for each step read `.claude/skills/<skill>/SKILL.md` and follow it exactly, as if the user had typed the command. Before each step, tell the user which skill you're running.

## Step 1 — Work item

Take the ID from the argument (`#<id>`, a bare number, or a work-item URL). Ask if it's missing. Exactly one work item: for a change that needs both apps, run this once per stack's work item, one hub clone at a time (see README → Implementing Android and iOS in parallel).

## Step 2 — Specify

Follow [`speckit-specify`](../speckit-specify/SKILL.md) with `#<id>`. It:

- fetches the work item through the Azure DevOps MCP;
- classifies the type and the stack (asking when unsure);
- pauses for **Continue / Review / Cancel**;
- creates the branch in the hub and the stack repo, then writes `pbi.md`, `spec.md` and the quality checklist.

Stop if the user cancels or the skill refuses.

## Step 3 — Clarify (always)

Follow [`speckit-clarify`](../speckit-clarify/SKILL.md) on every work item. `speckit-specify` already asked about its own `[NEEDS CLARIFICATION]` markers; clarify's scan covers the risk areas it doesn't (offline and error states, parity, flags, contracts, sensitive flows). When nothing is worth asking, it ends in a few lines. A `/grill-me` session, when offered, is the user's choice.

## Step 4 — Plan, optional checklist → **Gate 1**

1. Follow [`speckit-plan`](../speckit-plan/SKILL.md).
2. Offer [`speckit-checklist`](../speckit-checklist/SKILL.md) (optional) **now, before approval**, so the plan is approved with it in hand; run it only if the user wants it.

**Stop.** `plan.md` is `Pending`. Ask the user to approve it or request changes. Continue only once it's `Approved`, or after an explicit override, which `speckit-tasks` records.

## Step 5 — Tasks and analysis → **Gate 2**

1. Follow [`speckit-tasks`](../speckit-tasks/SKILL.md).
2. Follow [`speckit-analyze`](../speckit-analyze/SKILL.md) (read-only). If it reports CRITICAL findings, show them and let the user decide which skill fixes them.

**Stop.** `tasks.md` is `Pending`. Ask the user to approve it.

## Step 6 — Hand-off to implementation

Ask for explicit confirmation before implementing. This is the first step that touches product code; don't skip the pause even if the original request sounded like "do it end to end".

On "yes", follow [`speckit-implement`](../speckit-implement/SKILL.md). It stops after every phase and the user commits. Afterwards the next steps are the user's, one at a time:

- `/speckit-converge` (recommended), then `/speckit-implement` on any Convergence phase it adds;
- `/speckit-smoke-tests`;
- `/speckit-addition` for fixes;
- `/speckit-finish` (gate 3);
- `/speckit-pull-request`, which ends with the hand-off for committing the hub's work item files.

## Rules

- Never commit, push, deploy or create a PR from this skill.
- Never skip a skill's own refusal, pause or gate; a refusal stops the chain and is reported as-is.
- Never fabricate a work item field, stack or repo path.
- One work item, one stack per run.
