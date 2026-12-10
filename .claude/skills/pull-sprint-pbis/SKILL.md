---
name: pull-sprint-pbis
description: Query Azure DevOps for PBIs/Bugs/Tasks matching a keyword or tag within a given sprint. Archives each pull as research history under specs/pbis/_sprint-pulls/ and points the selected items to /speckit-specify.
---

# pull-sprint-pbis

Answers the recurring question: "what are the `<keyword>` work items in `<sprint>`?". Each execution of this command **automatically archives** its results and, over time, builds a search history.

## Step 0 — Confirm inputs

Ask the user (if not already given) for:
1. **Sprint / iteration** — e.g. `Sprint 24`, or "current sprint" (resolve to the actual iteration path — see Step 2).
2. **Filter** — a keyword matched against title/description and/or a tag (e.g. `Android`, `migration`, `iOS`, `Mockoon`).
3. **Work item type(s)** — default to `Product Backlog Item` unless the user also wants `Bug`/`Task`.
4. **Area Path** — optional, only if the user wants it. In ISN it names a team (e.g. `ISN\Ninja Storm`), not a platform; when given, add `AND [System.AreaPath] UNDER '<value>'` to the query. Never guess one.

## Step 1 — Check prerequisites

```bash
az account show
```

If this fails, tell the user to run `az login` first.

## Step 2 — Resolve the iteration path

Org is **isnsoftware**, project is **ISN**. If the user said "current sprint" rather than a specific name, resolve it first:

```bash
az boards iteration project list --project ISN --org https://dev.azure.com/isnsoftware
```

If more than one iteration matches "current," ask the user to confirm which one. Don't guess silently.

## Step 3 — Run the WIQL query

```bash
az boards query --org https://dev.azure.com/isnsoftware --wiql "
SELECT [System.Id], [System.Title], [System.State], [System.WorkItemType], [System.Tags]
FROM WorkItems
WHERE [System.TeamProject] = 'ISN'
  AND [System.WorkItemType] IN ('Product Backlog Item')
  AND [System.IterationPath] UNDER '<resolved iteration path>'
  AND ( [System.Title] CONTAINS 'Android' OR [System.Tags] CONTAINS 'Android' )
  AND ( [System.Title] CONTAINS 'migration' OR [System.Tags] CONTAINS 'migration' )
ORDER BY [System.Id]
"
```

Adjust the `WHERE` clause to the actual filter/work-item-type the user asked for. Quote values exactly as given — don't invent tag names that weren't confirmed.

If this returns nothing, don't assume the feature doesn't exist — loosen the filter (drop one `CONTAINS` clause) and tell the user you widened it, rather than silently reporting zero results as final.

## Step 4 — Present results

```
| ID | Title | Type | State | Tags |
|---|---|---|---|---|
| 123456 | ... | PBI | Active | Android, Migration |
```

## Step 5 — Archive the pull as research history

Run it for every query, right after presenting the table, before asking anything else (Step 6 asks which items to take forward). One file per pull, not one folder per work item: the work item's own folder and its verbatim `pbi.md` are created later by `/speckit-specify`, and a second per-item archive would drift from it.

1. **Detect each item's stack** (informational only):
   - title prefix `Android:` / `[Android]`, `iOS:` / `[iOS]`, `Mockoon:` / `[Mockoon]`;
   - otherwise a matching tag;
   - otherwise `—`.

   Area path names a team, not a platform; don't use it.
2. **Write** `<pbiRoot>/_sprint-pulls/<YYYY-MM-DD>-<filter-slug>.md`, with `<pbiRoot>` from `workspace.config.json` (today `specs/pbis`). The `_sprint-pulls` folder sits beside the sprint folders and doesn't match any work item folder pattern.

   ```markdown
   # Sprint pull: <filter> — <resolved iteration path>

   **Date**: <today> · **Query**: <the WIQL WHERE clause used>

   | ID | Title | Type | State | Tags | Stack | Work item folder |
   |---|---|---|---|---|---|---|
   | 123456 | ... | Product Backlog Item | Active | Android | android | — or the existing `ADO-<id>-*` folder |
   ```

   - Fill "Work item folder" by globbing `<pbiRoot>/*/*/ADO-<id>-*/` and `<bugRoot>/*/*/ADO-<id>-*/` (`<root>/<sprint>/<stack>/`, any sprint).
   - Pulling the same filter twice on one day appends a `## Pull <HH:MM>` section to that day's file; it never overwrites.
   - Use the current date from your session context.
3. **Tell the user** where it was saved, briefly. Don't dump the file.

## Step 6 — Optional: start the Spec Kit flow

Ask the user which of these (if any) they want to take into the Spec Kit flow. For each one selected, tell them to run `/orchestrate-pbi #<id>` (or `/speckit-specify #<id>` for manual control), once per work item (one stack each). That skill fetches the full item, creates the branches and writes `pbi.md` + `spec.md`. Don't scaffold stub specs here.

## Rules

- Read-only against Azure DevOps — this command never edits or closes a work item.
- Don't fabricate iteration names, tag names, or work item results. If the query fails or returns nothing, say so plainly.
- If `az` isn't authenticated and the user doesn't want to `az login` right now, give them the WIQL query to paste into Azure DevOps (Boards → Queries → New query → Edit WIQL) and archive the results they paste back.
- Step 5 (archiving) always runs, even if the user doesn't end up selecting anything for Step 6.
- Never overwrite an earlier pull — always append. The archive's value is in showing how items' states changed across pulls over time.
