---
name: orchestrate-feature
description: Cross-platform impact analysis before any spec work or implementation. Read-only.
---

# Orchestrate Feature

Invoke the `product-orchestrator` agent to analyze the feature, bug, or change described by the user, using its repo impact matrix, third-party contract impact, data/state impact, observability impact, testing strategy, implementation order, risks.

This is always the first step for any change that might span more than one repo. It is read-only: no files are modified, nothing is implemented, nothing is committed.

## Usage

```
/orchestrate-feature

Feature: <describe the feature, bug, or change here>
```

## After this command

Every spec starts from one real Azure DevOps work item per affected stack (`/speckit-specify` refuses free text). The next step depends on what exists:

| Situation | Next step |
|---|---|
| A work item exists for an affected stack | `/orchestrate-pbi #<id>` (or `/speckit-specify #<id>`), once per stack's work item |
| No work item yet | `/po-functional-documentation` to draft them, `po-work-item-publish` to create them, then `/orchestrate-pbi #<id>` |
| A narrow fix in one repo, no acceptance criteria needed | `/quick-fix` |

Carry the orchestration plan's impact matrix and risks into each work item's spec and plan.

## Method

The reusable method for classifying impact per repo (additive vs. breaking, older installed versions, Mockoon mirroring, sequencing) is the [`cross-platform-impact`](../cross-platform-impact/SKILL.md) skill.

## Related command

If the change is already a specific Azure DevOps work item (not just a free-text feature description), consider `/orchestrate-pbi #<id>` instead — it fetches the work item, archives it, and drives the Spec Kit flow (specify → clarify → plan → tasks → analyze, then implement after confirmation) from that ID directly.
