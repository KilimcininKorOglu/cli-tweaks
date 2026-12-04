#!/bin/bash
# PreToolUse hook for Bash: block a command that contains a marker word.
# Exit 2 with a stderr line blocks the tool call. Exit 0 raises no objection.
set -euo pipefail

input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input")

if [[ "$command" == *blocked-word* ]]; then
  echo "Blocked: the marker word is not allowed" >&2
  exit 2
fi

exit 0
