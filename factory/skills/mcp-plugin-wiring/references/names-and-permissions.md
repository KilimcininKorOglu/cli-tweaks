# Names, permissions and hooks

How a plugin server appears to the user, to permission rules and to hooks.

## Names

For plugin `wiretest` with server `echo-srv` and tool `ping`:

| Thing | Name | Source |
|-------|------|--------|
| Server in `/mcp` and `claude mcp list` | `plugin:wiretest:echo-srv` | measured |
| Tool | `mcp__plugin_wiretest_echo-srv__ping` | measured in a headless session |

Any character outside `A-Z`, `a-z`, `0-9`, `_` and `-` becomes `_` in the tool name. Claude Code leaves out a tool whose full name is longer than 128 characters, so keep plugin, server and tool names short.

Read the real name from `/mcp` or from a headless run before you copy it anywhere:

```bash
claude --plugin-dir <plugin directory> mcp list
```

## Permission rules

Write an MCP rule without a specifier:

| Rule | Matches |
|------|---------|
| `mcp__plugin_acme-tools_reports__*` | Every tool of the server |
| `mcp__plugin_acme-tools_reports__list_reports` | One tool |

A rule with parentheses on an `mcp__` name is skipped when the settings file loads. For an allow rule, a wildcard is valid only after the literal `mcp__<server>__` prefix, and the server segment must have no wildcard. A deny or ask rule also accepts `mcp__*`.

Prefer one allow rule per tool that the plugin needs. Use the server wildcard only when the plugin uses most of the server.

## allowed-tools in a skill

The `allowed-tools` field of a skill grants permission for the turn that invokes the skill. The grant ends when the user sends the next message. The field does not restrict the other tools. It takes a space or comma separated string, or a YAML list:

```yaml
allowed-tools: mcp__plugin_acme-tools_reports__list_reports mcp__plugin_acme-tools_reports__get_report
```

Claude Code ignores `allowed-tools` in a skill that an MCP server provides.

## Hook matchers

A `PreToolUse` or `PostToolUse` matcher for a tool of the same plugin uses the full tool name:

```json
{ "matcher": "mcp__plugin_acme-tools_reports__get_report" }
```

A matcher on the bare server key, such as `mcp__reports__.*`, never matches a plugin server.

## Reloads

`/reload-plugins` applies a change in a running session. A server whose config is unchanged keeps its connection. A changed server reconnects, and a removed server disconnects.
