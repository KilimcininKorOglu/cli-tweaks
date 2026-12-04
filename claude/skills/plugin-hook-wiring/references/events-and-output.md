# Events and output

What each event reads from a hook. Source: the Claude Code hooks reference, checked with Context7. The rows marked measured were run in a headless session.

## Exit codes and stdout

| Stdout | Exit 0 | Exit 2 | Other exit code |
|--------|--------|--------|-----------------|
| JSON object that passes the schema | Success. The fields apply | Blocking error. A `PreToolUse` call stays blocked even if the JSON says `allow` | Success. The exit code is ignored and the fields decide |
| JSON that cannot be parsed | Non-blocking error | Blocking error. Stderr is the reason | Non-blocking error |
| Plain text or nothing | Success | Blocking error. Stderr is the reason | Non-blocking error |

Exit 2 with a stderr line blocks a `PreToolUse` call. Measured: the tool result read `PreToolUse:Bash hook error: [<script path>]: <stderr text>`.

## Decision output by event

| Events | Output |
|--------|--------|
| `PreToolUse` | `hookSpecificOutput` with `permissionDecision` (`allow`, `deny`, `ask`, `defer`), `permissionDecisionReason` and optional `updatedInput`. Return `{}` for no decision. When hooks disagree, `deny` wins over `defer`, `ask` and `allow` |
| `UserPromptSubmit`, `PostToolUse`, `PostToolUseFailure`, `Stop`, `SubagentStop`, `PreCompact` | Top-level `"decision": "block"` with `"reason"` |
| `SessionStart`, `SubagentStart` | `hookSpecificOutput.additionalContext` adds context. No blocking |
| `Notification`, `SessionEnd`, `StopFailure`, `PostCompact` | None. Use them for side effects such as logging |

An old example writes `{"decision": "approve"}` for `Stop`. The documented value is `block`. Do not write `approve`.

## Prompt hook

`prompt` and `agent` hooks reply with:

```json
{ "ok": true }
{ "ok": false, "reason": "Explanation" }
```

`reason` is required when `ok` is `false`. The input JSON is inserted where `$ARGUMENTS` stands in the prompt. Without `$ARGUMENTS` the input JSON is appended to the prompt.

## Fields on every handler

| Field | Meaning |
|-------|---------|
| `type` | `command`, `http`, `mcp_tool`, `prompt` or `agent` |
| `if` | One permission rule, such as `Bash(git *)`. It is evaluated only on tool events. On other events a hook with `if` never runs |
| `timeout` | Seconds. Defaults: 600 for `command`, `http` and `mcp_tool`; 30 for `prompt`; 60 for `agent`. `UserPromptSubmit` has 30 |
| `statusMessage` | Spinner text while the hook runs |

## Input

Every hook receives JSON on stdin with `session_id`, `transcript_path`, `cwd` and `permission_mode`. Tool events add `tool_name` and `tool_input`. Read the exact fields of the other events in the hooks reference before you use them.

## Plugin file shape

`hooks/hooks.json` wraps the event map in a top-level `hooks` key. The plugin manifest field `hooks` takes a path to such a file, an inline event map without the wrapper, or an array that mixes both. Claude Code merges the manifest hooks with `hooks/hooks.json`.
