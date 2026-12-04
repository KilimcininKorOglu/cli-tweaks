# Testing a hook script

A hook script is tested in three steps. Each step proves something the earlier one cannot.

| Step | Proves |
|------|--------|
| `claude plugin validate --strict` | The JSON loads and names a known event and type |
| Piped input | The script returns the right exit code and stderr text |
| Headless session | Claude Code runs the script and honours its exit code |

## Piped input

Write one input for each case. For `scripts/guard-bash.sh`:

| Input | Expected exit | Expected stderr |
|-------|---------------|-----------------|
| `{"tool_input":{"command":"echo blocked-word"}}` | 2 | `Blocked: the marker word is not allowed` |
| `{"tool_input":{"command":"ls"}}` | 0 | none |
| `{"tool_input":{}}` | 0 | none |
| `{}` | 0 | none |

Run each case with the script path and the exit code:

```bash
echo '{"tool_input":{"command":"ls"}}' | scripts/guard-bash.sh; echo "exit=$?"
```

An empty field must not crash the script. The template reads the command with `jq -r '.tool_input.command // empty'` for this reason.

## Headless session

```bash
printf '%s\n' 'Run this shell command with the Bash tool: echo blocked-word' | claude -p --model haiku --plugin-dir <plugin directory> --allowedTools Bash --output-format json
```

Pass the prompt on stdin. A prompt that follows `--allowedTools` as an argument is read as a tool name. The `json` output is an array of events. Read the tool result with:

```bash
jq -r '.[] | select(.type=="user") | .message.content[]? | select(.type=="tool_result") | .content' out.json
```

A blocking hook gives `PreToolUse:Bash hook error` and the stderr text, and the tool result has `is_error` set. The text names the plugin that owns the hook.
