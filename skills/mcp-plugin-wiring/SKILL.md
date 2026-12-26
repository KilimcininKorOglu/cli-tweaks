---
name: mcp-plugin-wiring
description: >
  Connects an MCP server to a Claude Code plugin: picks the transport, the
  config location and the credential method, writes and validates the config,
  and confirms the server and tool names in a loaded session.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: plugins
argument-hint: "[server or service to connect]"
disable-model-invocation: true
---

# Wiring an MCP server into a plugin

Adds one or more MCP servers to a Claude Code plugin and proves that the plugin loads them. The argument names the service or server to connect. This skill covers the plugin side only. It does not write the MCP server itself.

## Process

1. Choose the transport.
2. Choose where the config lives.
3. Choose how credentials reach the server.
4. Write the config from a template.
5. Validate the plugin.
6. Load the plugin and read the real names.
7. Allow the tools and match them in hooks.
8. Report.

## 1. Choose the transport

| Transport          | `type` value           | Use it for                                                                 |
|--------------------|------------------------|----------------------------------------------------------------------------|
| Local process      | `stdio` (or no `type`) | A server the plugin ships or starts with a command                         |
| Streamable HTTP    | `http`                 | A hosted server                                                            |
| Server-Sent Events | `sse`                  | Only a hosted server that offers nothing else. The docs mark it deprecated |
| WebSocket          | `ws`                   | A hosted server that pushes events                                         |

Every entry with a `url` must set `type`. Without it `claude plugin validate` reports an error, because the entry is read as stdio, has no `command` and is dropped at load time.

A stdio server runs on the user machine, so claude.ai users do not get it. Read [references/config-rules.md](references/config-rules.md) for the fields of each transport. When the transport is not clear from the argument, ask the user with `AskUserQuestion`.

## 2. Choose where the config lives

| Location                                     | Form                                                                           |
|----------------------------------------------|--------------------------------------------------------------------------------|
| `.mcp.json` at the plugin root               | A `mcpServers` map. Use this by default                                        |
| `mcpServers` in `.claude-plugin/plugin.json` | An inline map, a path to a `.json` file, a `.mcpb` bundle or an array of these |

Both locations load together, and a server name declared later replaces an earlier one with the same name. A `.mcp.json` file may also omit the `mcpServers` wrapper. Write the wrapper anyway.

Keep only server entries in the file. A key such as `_comment` is read as a server, and the validator reports `server config must be an object`.

## 3. Choose how credentials reach the server

| Situation                         | Use                                                                                                      |
|-----------------------------------|----------------------------------------------------------------------------------------------------------|
| The user types a secret once      | A `userConfig` option with `"sensitive": true`, referenced as `${user_config.KEY}` in `env` or `headers` |
| The server supports OAuth         | No `Authorization` header. The user signs in with `claude mcp login <server>`                            |
| The token changes or expires      | `headersHelper`, a command that prints headers as JSON                                                   |
| A non-secret value from the shell | `${VAR}` or `${VAR:-default}`                                                                            |

Never write a literal token into the plugin. Everything in a plugin is readable by everyone who installs it. Read [references/credentials.md](references/credentials.md) before you write any header.

## 4. Write the config from a template

Copy the closest file from `templates/` and replace the example names and URLs:

| Template                                                                | Server kind                                      |
|-------------------------------------------------------------------------|--------------------------------------------------|
| `templates/stdio.mcp.json`                                              | A local server started from the plugin directory |
| `templates/http-token.mcp.json` with `templates/http-token.plugin.json` | A hosted server with a token the user enters     |
| `templates/http-oauth.mcp.json`                                         | A hosted server with OAuth                       |
| `templates/http-helper.mcp.json`                                        | A hosted server with headers from a script       |

Use `example.com` hosts in anything that is not a real, confirmed server. Ask the user with `AskUserQuestion` before you change a `.mcp.json` or `plugin.json` that already exists.

## 5. Validate the plugin

```bash
claude plugin validate --strict <plugin directory>
```

The validator reads `.mcp.json`, the files that `mcpServers` names and the inline entries. These cases were measured:

| Input                                                     | Result                                    |
|-----------------------------------------------------------|-------------------------------------------|
| `.mcp.json` with the `mcpServers` wrapper                 | Passes                                    |
| `.mcp.json` without the wrapper                           | Passes                                    |
| `_comment` key beside the servers                         | Error: `server config must be an object`  |
| Entry with `url` and no `type`                            | Error: `server has a "url" but no "type"` |
| `${user_config.KEY}` with no matching `userConfig` option | Error                                     |
| `${user_config.KEY}` inside `headersHelper`               | Error                                     |
| Header value that looks like a token                      | Warning                                   |
| `http://` URL to a host that is not loopback              | Warning                                   |
| `sse`, `ws`, `oauth` object, `headersHelper`              | Pass                                      |

The command also prints plugin directory checks, such as a missing README or LICENSE. They do not change the exit code unless `--profile directory` is set.

## 6. Load the plugin and read the real names

```bash
claude --plugin-dir <plugin directory> mcp list
```

A healthy plugin server appears as `plugin:<plugin>:<server>` with `Connected`. A remote server that needs sign-in shows `Needs authentication`, which is not a config error. In a running session, `/reload-plugins` applies a change. A server whose config did not change keeps its connection.

The tool names follow `mcp__plugin_<plugin>_<server>__<tool>`. Read the real name from a loaded session before you write it into a permission rule or a hook matcher. [references/names-and-permissions.md](references/names-and-permissions.md) has the rules.

## 7. Allow the tools and match them in hooks

Use the full tool name or the wildcard `mcp__plugin_<plugin>_<server>__*` in permission rules. A hook matcher on the bare server name never fires for a plugin server. The same reference file covers the `allowed-tools` field of a skill.

## 8. Report

After the config is written, report:

1. The transport, the config location and the credential path that was chosen.
2. The exact `claude plugin validate` result.
3. Whether the plugin was loaded, and the `plugin:<plugin>:<server>` status that `claude mcp list` showed.
4. What was not run. A remote server that was not reachable, an OAuth sign-in that no one completed and a tool call that was not made must each be named.
