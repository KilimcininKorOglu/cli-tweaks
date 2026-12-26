---
name: plugin-hook-wiring
description: >
  Adds hooks to a Claude Code plugin: picks the event and the handler type,
  writes and validates `hooks/hooks.json` and the command script, and proves
  the hook in a headless session.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: plugins
argument-hint: "[what the hook must do]"
disable-model-invocation: true
---

# Wiring a hook into a plugin

Adds one or more hooks to a Claude Code plugin and proves that they load and fire. The argument states what the hook must do. This skill covers hooks that a plugin ships. It does not edit the user's own `settings.json`.

## Process

1. Choose the event and the handler type.
2. Write `hooks/hooks.json` from a template.
3. Write the command script.
4. Validate the plugin.
5. Test the script with piped input.
6. Prove the hook in a headless session.
7. Report.

## 1. Choose the event and the handler type

Pick the earliest event that carries the data the hook needs. A hook that must stop a tool call runs on `PreToolUse`. A hook that reacts to a result runs on `PostToolUse`. Read [references/events-and-output.md](references/events-and-output.md) for the events that can block and the output each one reads.

| Handler `type` | Use it for                                                                                                       |
|----------------|------------------------------------------------------------------------------------------------------------------|
| `command`      | A deterministic check or an external tool. This is the default for blocking a tool call                          |
| `prompt`       | A judgement that a script cannot make, answered by a model as `{"ok": true}` or `{"ok": false, "reason": "..."}` |
| `agent`        | A judgement that needs file or tool access                                                                       |
| `http`         | A hook that an HTTP endpoint answers                                                                             |
| `mcp_tool`     | A hook that calls a tool of an MCP server                                                                        |

A rule that must hold every time belongs in a `command` hook. A prompt hook asks a model, so its answer can differ between runs. When the event or the type is not clear from the argument, ask the user with `AskUserQuestion`.

## 2. Write `hooks/hooks.json` from a template

| Template                           | Use it for                                                               |
|------------------------------------|--------------------------------------------------------------------------|
| `templates/hooks-command.json`     | A `PreToolUse` command hook on `Bash` that runs the script in `scripts/` |
| `templates/hooks-prompt-stop.json` | A `Stop` prompt hook                                                     |

The file has one top-level `hooks` key that holds the event map. A file without that key does not load, and the validator reports an error. Put the plugin path through `${CLAUDE_PLUGIN_ROOT}` and quote it, as in the template. Write state to `${CLAUDE_PLUGIN_DATA}`, because the plugin directory changes at every update.

A `matcher` is optional. A hook without one runs for every occurrence of the event. Narrow a hook on a tool event with `matcher` for the tool name or with `if` for a permission rule such as `Bash(git *)`.

Ask the user with `AskUserQuestion` before you change a `hooks/hooks.json` that already exists.

## 3. Write the command script

Copy `templates/guard-bash.sh` to `scripts/` and replace the check. The script contract:

- The hook input arrives as JSON on stdin. Read the fields with `jq`.
- Exit 0 means no objection. Exit 2 blocks, and stderr is the reason that Claude receives.
- A hook that prints JSON must exit 0. Exit 2 makes Claude Code use stderr as plain text.
- Every other exit code is a non-blocking error. A script that crashes does not block the tool call.

Make the script executable. Keep each hook short: a command hook has a default timeout of 600 seconds, so set `timeout` for any hook that should be faster.

## 4. Validate the plugin

```bash
claude plugin validate --strict <plugin directory>
```

These cases were measured:

| Input                                       | Result                                                    |
|---------------------------------------------|-----------------------------------------------------------|
| `hooks/hooks.json` with the `hooks` wrapper | Passes                                                    |
| Event map without the wrapper               | Error: the event is declared at the top level             |
| Unknown event name                          | Warning: entry ignored at runtime. `--strict` fails on it |
| Unknown handler `type`                      | Warning: entry ignored at runtime. `--strict` fails on it |
| Hook entry without `matcher`                | Passes                                                    |
| `prompt` hook with `$ARGUMENTS`             | Passes                                                    |

The validator reads the JSON. It does not run the script and does not read the script's exit codes. The command also prints plugin directory checks, such as a missing README or icon. Those do not change the exit code unless `--profile directory` is set.

## 5. Test the script with piped input

Pipe a sample input into the script and read the exit code and the stderr text:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"echo blocked-word"}}' | scripts/guard-bash.sh; echo "exit=$?"
```

Test the allowed case, the blocked case and an input that lacks the field. Read [references/testing.md](references/testing.md) for the sample inputs and the exit codes to expect.

## 6. Prove the hook in a headless session

A piped test shows what the script returns. It does not show that Claude Code ran it. Run one tool call that the hook must block:

```bash
printf '%s\n' 'Run this shell command with the Bash tool: echo blocked-word' | claude -p --model haiku --plugin-dir <plugin directory> --allowedTools Bash --output-format json
```

The tool result must show `PreToolUse:Bash hook error` followed by the stderr text of the script. A run that completes the command means the hook did not fire. This run costs one model call, so run it once for each blocking hook.

## 7. Report

After the hook is written, report:

1. The event, the handler type and the `matcher` or `if` that was chosen.
2. The exact `claude plugin validate --strict` result.
3. The piped test cases and their exit codes.
4. The headless result, with the tool result line.
5. What was not run. A prompt or agent hook is not run by the steps above, and a hook that was not fired in a live session must be named.
