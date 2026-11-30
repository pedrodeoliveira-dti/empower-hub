# Spec Kit profile — Mockoon

Read by every `speckit-*` skill for work items whose stack is `mockoon`. Format: [`speckit-specify` → Stack profile](../../.claude/skills/speckit-specify/SKILL.md#stack-profile-shared-with-the-later-spec-kit-skills).
Facts read from `repos/Mockoon` at `master` on 2026-11-27. The repo's own documentation wins on conflict (hub constitution §4).

## Identity

| Item | Value |
|---|---|
| Repo path | `repos/Mockoon` (`workspace.config.json`) |
| Default branch | `master`; the pipeline deploys to the dev App Service **from `master` only** |
| Hosting / PR tool | Azure Repos `isnsoftware/ISN/_git/Mockoon` → `az repos pr create --draft --work-items <id>` |
| PR template | None |
| Source roots | `mockoon-configs/`, `docs/`, `specs/` |

## Rule sources

1. `README.md` — environments, URL prefixes, how to serve an environment locally.
2. `.github/copilot-instructions.md` — build and deployment context.
3. `docs/mobile-login-levers.md`, `docs/kiosk-levers.md` — request-driven scenario levers.
4. `specs/VMS-Kiosk/VmsKiosk_v1.yaml` — kiosk contract.
5. `scripts/merge-configs.js` — the merge the pipeline runs.
6. Hub: [`constitution/mockoon/mockoon-current-state.md`](mockoon-current-state.md) (route counts are stale, see Open questions) and [`misc/api-contracts.md`](../../misc/api-contracts.md).

## Quality gates

1. Every changed environment file is valid JSON.
2. `merge-configs.js` exits 0 (no duplicate UUID across files, URL-safe folder names) and introduces no new duplicate `METHOD endpoint` warning.
3. The changed environment starts with the Mockoon CLI.
4. The changed route returns the shape stated in the spec's Third-Party Contract Impact, for every scenario the spec names; the mock mirrors the real contract (hub constitution §9).
5. A new lever is documented in the matching `docs/*-levers.md`.
6. No change to `azure-pipelines.yml` or `Dockerfile` (hub constitution §5).

## Architecture and layer order

- One environment per app folder: `empower/empower.json` (port 3000), `mobile/isn-mobile.json` (3001), `kiosk/vms-kiosk.json` (3002); `_base.json` holds shared server settings; `default.json` serves `/health`. The folder name is the deployed URL prefix.
- A route is `{uuid, method, endpoint, responses[]}`; each response has `statusCode`, `body` or `filePath`, `rules[]` and one `default`. Folders group route UUIDs.
- Task order: route/response JSON → assets (if FILE bodies) → lever docs → verification.

## Build, lint and test

| Item | Value |
|---|---|
| **Who runs them** | **The agent** |
| JSON check | `python3 -m json.tool <env file> > /dev/null` |
| Merge check | `node scripts/merge-configs.js --input ./mockoon-configs --output <scratchpad>/merged.json` (never write `merged.json` into the repo) |
| Serve locally | `npx --yes @mockoon/cli start --data mockoon-configs/<app>/<env>.json --port <port>` |
| Route check | `curl` the changed route with each lever the spec names; record status and body |

## Test policy

No test suite. The commands above are the evidence; record their real output.

## Repo skills

None. All work is hand-written.

## Localization

Not applicable.

## Feature flags

Not applicable.

## Commit messages

Not documented in the repo. Use `<type>: <description>` (same types as the apps) unless the team says otherwise (see Open questions).

## Agent protocol

Nothing documented. Hub rules apply.

## Smoke-test recipes

- **No-code levers (Batch A):** request-driven — `X-ISN-App-Version` suffix `+mock-<scenario>` (e.g. `+mock-server-error`), `X-ISN-Account`, query, path or body values, as listed in the lever docs. The apps set the header from their Dev Menu/Dev Options.
- **No lever available** (e.g. most of `empower.json`): temporarily flip a response's `default` or edit its body. JSON can't hold the `// SMOKE-TEST-SETUP` marker, so record each temporary edit in `smoke-tests.md`, keep a copy of the original in the scratchpad, and restore with `git -C repos/Mockoon restore <file>`; confirm with `git status`.
- A branch can only be smoke-tested against a local CLI instance; the deployed mock follows `master`.

## Out-of-code checklist

| Changed path | Action outside the code |
|---|---|
| Any merged change to `master` | Deploys to the dev App Service; tell the app teams which routes changed |
| `azure-pipelines.yml`, `Dockerfile` | Out of scope for the hub; flag for the repo owners |

## Open questions

- `empower.json` (the main mobile mock) has no lever document; scenarios there need temporary edits.
- The hub's `mockoon-current-state.md` route counts are stale (it says 133 routes in `empower.json`; there are 140).
- No commit-message convention is documented.
- No app consumer of `isn-mobile.json` has been confirmed.
- There is an uncommitted change on `master` in `mockoon-configs/empower/empower.json` (profile `isEmailVerified`); smoke tests must not mistake it for a baseline.
