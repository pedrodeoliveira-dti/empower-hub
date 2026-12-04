#!/usr/bin/env bash
# PreToolUse hook (Edit|Write|MultiEdit) — mechanically enforces this hub's
# "one product repo per session" rule (constitution/hub/hub-constitution.md
# Section 11; .claude/skills/speckit-implement/SKILL.md) instead of relying only on
# prompt instructions.
#
# State is keyed by session_id under .claude/.hook-state/ so two Claude Code
# sessions running in parallel against this same hub checkout (e.g. one on
# MyIsn.Android, one on MyIsn.iOS, both working off the same approved
# tasks.md) never see each other's lock — each session gets its own.
#
# A hub-level file (docs/, constitution/, .claude/, etc.) is never gated — this only
# fires once a write targets something inside the MyIsn.Android or MyIsn.iOS
# path from workspace.config.json. Mockoon is not gated.
#
# Everything is resolved from $CLAUDE_PROJECT_DIR (the hub root), so the hook
# works and keeps its state in the hub even when the session's working
# directory has moved into a child repo.
set -euo pipefail

hub_root="${CLAUDE_PROJECT_DIR:-$(pwd)}"
config="$hub_root/workspace.config.json"

input="$(cat)"
session_id="$(jq -r '.session_id // "unknown"' <<<"$input")"
file_path="$(jq -r '.tool_input.file_path // empty' <<<"$input")"

if [ -z "$file_path" ]; then
  exit 0
fi

# Repo paths come from workspace.config.json (CLAUDE.md: never hardcode them);
# fall back to the documented defaults if the config can't be read.
android_path="$(jq -r '.repos["MyIsn.Android"].path // empty' "$config" 2>/dev/null || true)"
ios_path="$(jq -r '.repos["MyIsn.iOS"].path // empty' "$config" 2>/dev/null || true)"
android_path="${android_path:-repos/MyIsn.Android}"
ios_path="${ios_path:-repos/MyIsn.iOS}"

repo=""
case "$file_path" in
  "$hub_root/$android_path"/*|"$android_path"/*|*/"$android_path"/*) repo="MyIsn.Android" ;;
  "$hub_root/$ios_path"/*|"$ios_path"/*|*/"$ios_path"/*) repo="MyIsn.iOS" ;;
  *) exit 0 ;;
esac

state_dir="$hub_root/.claude/.hook-state"
mkdir -p "$state_dir"
lock_file="$state_dir/${session_id}.repo-lock"
switch_file="$state_dir/${session_id}.repo-switch-ok"

if [ ! -f "$lock_file" ]; then
  echo "$repo" > "$lock_file"
  exit 0
fi

locked_repo="$(cat "$lock_file")"

if [ "$locked_repo" = "$repo" ]; then
  exit 0
fi

# Repo switch requested — allow once if the one-time override marker is present.
if [ -f "$switch_file" ]; then
  rm -f "$switch_file"
  echo "$repo" > "$lock_file"
  exit 0
fi

reason="Hub rule (constitution/hub/hub-constitution.md Section 11, .claude/skills/speckit-implement/SKILL.md): one product repo per session. This session already wrote inside ${locked_repo}; blocking this write inside ${repo}. If the user has explicitly confirmed switching repos for this task, run this exact command, then retry the edit: mkdir -p ${state_dir} && touch ${switch_file}"

jq -n --arg reason "$reason" '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $reason}}'
