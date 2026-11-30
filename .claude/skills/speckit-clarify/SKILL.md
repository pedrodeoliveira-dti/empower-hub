---
name: speckit-clarify
description: Find the ambiguities in one work item's spec that are worth asking about, ask up to 5 targeted questions one at a time, and fold every answer back into description/spec.md. Offers a deeper /grill-me session at the end. User-invoked; run from the hub on the work item's branch, after /speckit-specify and before planning.
argument-hint: "[optional focus, e.g. offline behavior]"
disable-model-invocation: true
---

# speckit-clarify

Ported from the `speckit-clarify` skill in `MyIsn.iOS` (spec-kit 0.5.0; a local, untracked copy there that no longer exists). It replaces the hub's former `/speckit.clarify` command and the `pbi-clarification` method skill, so the steps and the method now live in one place. Differences are listed at the end.

Clarification adds no approval step. The formal gates stay those in [constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates). Unknowns are recorded, never guessed (constitution §5).

## Step 1 — Locate the work item

1. Locate the work item folder, `<stack>` and repo exactly as described in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills): `ADO-<id>` from the hub branch, one match across `<pbiRoot>` and `<bugRoot>`, then the stack's profile.
2. Resolve `descriptionDir` and `refinementDir` from `workspace.config.json`.
3. Require `<descriptionDir>/spec.md`. If it is missing, refuse and point to `/speckit-specify`. Also read `<descriptionDir>/pbi.md` and `<refinementDir>/checklists/requirements.md` when present.

The optional argument is a focus, e.g. "offline behavior". It shifts priority toward that area; it does not limit the scan.

If the user says they are skipping clarification (e.g. a spike), allow it, but warn that the risk of rework later goes up.

## Step 2 — Coverage scan

Mark each category **Clear**, **Partial** or **Missing**. Keep the map internal; the report shows it. Remaining `[NEEDS CLARIFICATION]` markers and existing Open Questions are candidates first.

| Category | Look for |
|---|---|
| Scope & behavior | Core goals, explicit out-of-scope, user roles (worker, supervisor, contractor…) |
| Domain & data | Entities, identity rules, lifecycle/state transitions, volume assumptions |
| UX flow & states | Critical journeys; loading, **empty, offline, unauthenticated, permission denied, server error**; values `docs/engineering/style-guide.md` doesn't document |
| Accessibility & localization | VoiceOver/TalkBack, Dynamic Type/font scale; new copy in the 8 app locales (pt is pt-BR) |
| Third-party contract | Before/after shape, additive vs. breaking, **app versions in the field still on the old shape**, Mockoon route that must mirror it (constitution §9) |
| Flags & rollout | Remote Config flag? default per environment? older-version behavior? |
| Sensitive flows & security | Login/Jumio, ISN ID wallet, geolocation, certificates, worker forms: what must never be shown, stored or logged (see `security-review`) |
| Observability | New analytics events, parity with the other platform's events, PII that needs masking (`docs/engineering/observability.md`) |
| Parity | Whether the other platform already has this behavior, and whether this one must match it or differ on purpose |
| Edge cases & failures | Negative paths, retries, timeouts, concurrent edits |
| Terminology | Canonical terms; synonyms used for the same thing |
| Completion signals | Testable acceptance criteria (see `bdd-specification`); vague adjectives ("fast", "intuitive") with no measure |

A category earns a question only if a different answer would change scope, an acceptance scenario, the contract impact, the test design or the implementation order. If you can't say "if A we do X, if B we do Y", drop the question. Defer plan-level execution details unless they block correctness.

## Step 3 — Look before asking

For every candidate, try to settle it without the user first:

1. `pbi.md`: description, acceptance criteria, **comments and history**.
2. Hub docs: `docs/product/features/<journey>.md`, `docs/engineering/<stack>-current-state.md`.
3. The stack repo's code. If `<repo>/graphify-out/graph.json` exists, run `graphify query` from inside the repo before grepping. Read-only, and never touch another stack's repo.

What you find becomes one of two things:
- An **Assumption** with its source, e.g. `[Source: ADO-<id> — comment by <name>, <date>]` or `[Source: <repo path>:<line>]`.
- A **confirmation question**: "The code shows X; is that the intended behavior?"

Never ask the user a fact the code or the work item already answers.

## Step 4 — Build the queue

- Hold at most **5** questions per run. The skill can be run again for more.
- Rank by impact × uncertainty, with the focus argument raising matching categories. Prefer one question on an unresolved high-impact area (e.g. security) over two low-impact ones.
- Each question must be answerable with either 2–5 mutually exclusive options, or a short answer of at most 5 words.
- Never show the queue in advance.
- **Empty queue:** nothing is worth asking. Skip Steps 5–7 and 9, write nothing, and report in a few lines: "No critical ambiguities worth asking: ready for `/speckit-plan`", the coverage counts (Clear / Partial / Missing), and any low-impact Partial or Missing category by name.

## Step 5 — Ask, one question at a time

- **Write a real question.** It's a full sentence ending in `?` that makes sense on its own, in plain words; an FR id may follow in parentheses. Never use a topic label, a section heading or a requirement id as the question: "Offline behavior (FR-007)" is invalid. Follow it with one plain sentence on **why it matters** for acceptance or shipping.
- Use `AskUserQuestion`. Put your recommended option first with "(Recommended)", plus a one-line reason grounded in the spec, the code or the work item. For a short-answer question, give a suggested answer the user can accept.
- "Yes" or "recommended" accepts the recommendation. That counts as the user's decision; never accept one on their behalf.
- If an answer is ambiguous, ask a follow-up. The follow-up doesn't count as a new question.
- Stop when everything critical is resolved, when the user says "stop", "done" or "proceed", or after 5 questions.

## Step 6 — Fold each answer into the spec right away

After **each** accepted answer, edit `spec.md` and save it, so nothing is lost if the session drops.

1. **Log it.**
   - Ensure a `## Clarifications` section exists right after the header block, and a `### Session <YYYY-MM-DD>` heading for today.
   - Append `- Q: <question> → A: <answer>`, in English even if the conversation isn't.
2. **Apply it** where it belongs:

| Answer is about | Update |
|---|---|
| Functional behavior | Functional Requirements (`FR-###`) |
| Actor or interaction | The user story; rewrite affected acceptance scenarios as Given/When/Then |
| Data shape | Key Entities |
| Non-functional target | Success Criteria: replace a vague adjective with a measurable outcome |
| Edge case / failure | Edge Cases |
| API or Mockoon route | Third-Party Contract Impact (consumers, additive vs. breaking, Mockoon) |
| Security or privacy | Security & Privacy Considerations, in behavior terms (create the section if the spec lacks it) |
| Something excluded | Out of Scope |
| A fact the user confirmed | Assumptions, sourced as `[Source: Clarification <date>]` |
| Terminology | Normalize the term across the spec. Note `(formerly "X")` once |

3. **Clean up.**
   - Remove the resolved item from Open Questions and replace any `[NEEDS CLARIFICATION]` marker it answers.
   - Replace any statement the answer invalidates, so no contradiction remains.
   - Don't reorder unrelated sections. The only new headings allowed are `## Clarifications`, `### Session …`, and a template section the answer needs (e.g. Security & Privacy Considerations), placed in template order.

Never edit `pbi.md` and never write to Azure DevOps. If an answer contradicts the work item, note it for the report.

## Step 7 — Validate after each write, and at the end

- Exactly one log line per accepted answer, and no more than 5 in this session.
- No leftover placeholder or contradiction that an answer was meant to resolve.
- The same canonical term is used throughout.
- Re-check `<refinementDir>/checklists/requirements.md` against the spec as it now stands:
  - Snapshot every box first.
  - Flip only the boxes whose state changed: `[ ]` → `[x]` when an item now passes, `[x]` → `[ ]` when it now fails.
  - Leave everything else in the file byte for byte, including the case of unchanged markers.

## Step 8 — Report

- Number of questions asked and answered, the spec path, and the sections touched.
- **Requirements checklist:** before/after counts (e.g. "12/16 → 15/16 passing"), the items newly passing, any **regressions** (checked → unchecked), and the items still unchecked.
- **Coverage table**, one row per category:
  - **Resolved**: was Partial or Missing, now answered.
  - **Clear**: was already sufficient.
  - **Deferred**: over the quota, or better left to the plan.
  - **Outstanding**: still Partial or Missing, but low impact.

  Every Deferred or Outstanding item that matters is also an Open Question in the spec. Open Questions carry into the plan's Risks.
- **Out of sync with Azure DevOps**: list every answer that contradicts `pbi.md`. Suggest updating the work item through `po-pbi-sync`, but don't run it.
- **Scope widened to another stack**: recommend `/speckit-specify` on that stack's work item. Don't add it to this spec.
- **Next step**:
  - `/speckit-plan` when nothing high-impact remains.
  - Otherwise, run this skill again.

## Step 9 — Offer a deeper session

- **Something high-impact is Deferred or Outstanding:** end with `AskUserQuestion`: "Go deeper with a /grill-me session on this spec?", with **Yes (Recommended)** and the reason, or **No**.
- **Otherwise:** don't ask. End the report with one line: "For a deeper review, run `/grill-me` on the spec."

On **Yes**:
- Invoke the `grill-me` skill and hand it the spec path, plus the Deferred and Outstanding categories and the Open Questions as starting points.
- If the skill doesn't load, read [`../grill-me/SKILL.md`](../grill-me/SKILL.md) and follow it.
- `grill-me` runs its own rounds, with no 5-question cap, and writes back to the same spec under `### Session <date> (grill-me)`.

## Rules

- Writes only `description/spec.md` and the checklist. It never creates files, touches product code, commits or pushes.
- Never invent an answer. An unanswered question stays in Open Questions.
- One work item, one stack.

## Differences from the iOS skill

| iOS `speckit-clarify` | Here | Why |
|---|---|---|
| `check-prerequisites.sh` + `.specify/feature.json` | Branch `ADO-<id>` + glob, paths from `workspace.config.json` | Same contract as `speckit-specify`; no `.specify/` in the hub |
| Generic 10-category taxonomy | Same core plus Empower risk areas: states, contract and older app versions, flags, sensitive flows, observability, parity, localization | Merged from the former `pbi-clarification` skill |
| Asks directly | Looks in `pbi.md`, the hub docs and the stack code first; turns findings into sourced assumptions or confirmations | Never ask a fact the environment answers |
| Markdown option table in chat | `AskUserQuestion`, recommended option first | Hub convention |
| Answer → generic sections | Also Third-Party Contract Impact, Out of Scope, sourced Assumptions; checklist re-ticked | Hub spec template |
| No link back to the source | Reports contradictions with the Azure DevOps work item | `pbi.md` is a verbatim copy and must not drift silently |
| Ends at the report | Offers `/grill-me` for depth, asking only when something high-impact is left; ends in a few lines when nothing is worth asking | Requested workflow; `/orchestrate-pbi` runs clarify on every work item |
| 0.5.0 question and checklist rules | Full-sentence questions with "why it matters"; checklist flips only changed boxes and reports regressions | Adopted from upstream Spec Kit 1.4.5 |
