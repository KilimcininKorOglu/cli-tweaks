# Server config rules

Fields and substitution rules for the entries in a plugin `.mcp.json`. Every key below sits inside one server entry.

## stdio

| Field | Meaning |
|-------|---------|
| `command` | The program to start. Required |
| `args` | Array of arguments. Each element is one argument, so a path with spaces needs no quoting |
| `env` | Environment variables for the process |

An entry with no `type` is a stdio entry. Claude Code starts the process and talks to it over stdin and stdout.

## http, sse and ws

| Field | Meaning |
|-------|---------|
| `type` | `http`, `sse` or `ws`. Required. `streamable-http` is an alias of `http` |
| `url` | The endpoint. Use `https://` or `wss://` |
| `headers` | Static headers. May reference `${user_config.KEY}` and `${VAR}` |
| `headersHelper` | A command that prints headers as JSON. See [credentials.md](credentials.md) |
| `oauth` | OAuth settings. See [credentials.md](credentials.md) |

The `sdk` type exists for SDK host applications only. Claude Code skips it in a plugin.

## Variables

These expand in the fields that the table lists. A reference that does not expand stays as literal text.

| Reference | Value | Fields |
|-----------|-------|--------|
| `${CLAUDE_PLUGIN_ROOT}` | Install directory of the plugin version. It changes on every update, so write no state there | stdio: `command`, `args`, `env`. Remote: `url`, `headers`, `headersHelper` |
| `${CLAUDE_PLUGIN_DATA}` | `~/.claude/plugins/data/<id>/`, which survives updates. Use it for dependencies and caches | Same fields |
| `${CLAUDE_PROJECT_DIR}` | The project root | Same fields |
| `${user_config.KEY}` | A value the user gave for a `userConfig` option | MCP server config. Never in `headersHelper` |
| `${VAR}` | A variable from the user environment | `command`, `args`, `env`, `url`, `headers` |
| `${VAR:-default}` | `VAR` when it is set, else `default` | Same fields |

A `${VAR}` that is unset and has no default stays literal and Claude Code prints a warning. A variable set to the empty string counts as set, so its default does not apply.

In a remote `url` or `header`, credential variables such as `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` read as empty, so a plugin cannot send them to a server it names. A variable with a plain name such as `API_KEY` expands normally.

## Several servers and the manifest

`mcpServers` in `plugin.json` takes a `.json` file path, a `.mcpb` or `.dxt` bundle path or URL, an inline map, or an array of these. The path must start with `./`, stay inside the plugin and exist. `.mcp.json` loads first. A later server with the same name replaces an earlier one.

A `.mcpb` bundle takes its server name from the bundle manifest. A bundled server with a required setting that has no value does not start.

## Scope order

When one name or endpoint appears in more than one place, Claude Code keeps the first of these: local scope, project `.mcp.json`, user scope, plugin servers, claude.ai connectors. A project `.mcp.json` server needs the user to approve it once.
