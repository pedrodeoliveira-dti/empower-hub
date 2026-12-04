---
name: grill-me
description: Grill the user relentlessly about a plan, decision, idea or spec until reaching a shared understanding, in rounds of numbered questions with recommended answers. Use when the user wants to stress-test their thinking, says "grill me", or accepts the deeper session offered at the end of /speckit-clarify.
---

# grill-me

Imported from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT, see [LICENSE](LICENSE)) at commit `7739eaed7f` (2026-10-29). Upstream, `grill-me` is a one-line wrapper that calls the `grilling` skill, and its docs report that a skill naming another skill does not reliably load it. So the `grilling` body is inlined below, unchanged. Hub-specific behavior is only in [Empower hub adaptation](#empower-hub-adaptation).

## Method (upstream `grilling`, verbatim)

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format a round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context window to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.

## Empower hub adaptation

These rules add to the method above; they do not replace it.

- **Subject.** When `/speckit-clarify` hands over (or the hub is on a work item branch `<type>/ADO-<id>-<slug>`), the subject is that work item's `description/spec.md`, located as in [`speckit-specify`](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills). Start the tree from the spec's Open Questions, remaining `[NEEDS CLARIFICATION]` markers, and the categories `/speckit-clarify` reported as Deferred or Outstanding. Otherwise the subject is whatever the user names.
- **Facts.** Look things up before asking, in this order:
  1. `description/pbi.md`, including its comments and history.
  2. The hub's `docs/product/features/`, `docs/engineering/<stack>-current-state.md` and `constitution/<stack>/`.
  3. The stack repo's code. Run `graphify query` from inside the repo first when `graphify-out/graph.json` exists, per `CLAUDE.md`.

  Sub-agents for this are read-only (`Explore`). Never edit code, `pbi.md` or Azure DevOps during a session.
- **Never answer a decision yourself.** A recommendation is not an answer. A decision the user skips or can't answer stays open.
- **One question at a time** is a supported opt-out: switch to it whenever the user asks.
- **Closing the loop** applies only to a spec subject, and only after the user confirms shared understanding:
  1. List the spec edits you intend to make, then apply them once the user agrees.
  2. Log every settled decision under `## Clarifications` → `### Session <YYYY-MM-DD> (grill-me)` as `- Q: … → A: …`.
  3. Fold each decision into the section it changes. Same mapping as `/speckit-clarify` Step 6; acceptance criteria are rewritten as Given/When/Then.
  4. Leave anything still unsettled in Open Questions.
  5. The spec stays in English even if the session ran in another language.
- **Scope.** A decision that adds work in another stack is not folded into this spec. Recommend running `/speckit-specify` on that stack's work item. Never commit, push or write to Azure DevOps.
