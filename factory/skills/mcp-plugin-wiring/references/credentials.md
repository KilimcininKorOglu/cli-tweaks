# Credentials

How a secret or a token reaches a plugin MCP server without being stored in the plugin.

## A secret the user types: userConfig

Declare the option in `.claude-plugin/plugin.json`. A `sensitive` option is masked in the dialog and stored in the system credential store, not in `settings.json`:

```json
{
  "userConfig": {
    "api_token": {
      "type": "string",
      "title": "API token",
      "description": "Token for the example API",
      "sensitive": true
    }
  }
}
```

Reference it in the server entry as `${user_config.api_token}`, in `env` for a stdio server or in `headers` and `url` for a remote one. `templates/http-token.mcp.json` and `templates/http-token.plugin.json` are a working pair.

Rules measured with `claude plugin validate`:

- A reference to an option that `plugin.json` does not declare is an error. On a fresh install it cannot resolve.
- A reference inside `headersHelper` is an error, because the helper runs through a shell and the value would be spliced into the command. Read the value inside the helper script instead.

The user enters the values when the plugin is enabled in `/plugin`, or later with `/plugin configure <plugin>@<marketplace>`. `claude plugin install` never prompts. From a shell, pass `--config KEY=VALUE` at install, or pipe a JSON object to `claude plugin configure --values-stdin`.

## OAuth

For a server that supports OAuth, put no `Authorization` header in the entry. The user signs in from a session with `/mcp`, or from a shell:

```bash
claude mcp login <server>
claude mcp logout <server>
```

A configured `Authorization` header, static or from a helper, becomes the credential of that server. Claude Code does not fall back to OAuth for it. If the server rejects the header, the connection fails.

An optional `oauth` object tunes the sign-in:

| Key | Meaning |
|-----|---------|
| `clientId` | A pre-registered client ID, for a server without dynamic client registration |
| `callbackPort` | A fixed port. Register `http://localhost:PORT/callback` as the redirect URI |
| `authServerMetadataUrl` | Skips discovery and reads the authorization server metadata from this URL |
| `scopes` | One space-separated string. It takes precedence over discovered scopes |

Do not put a client secret into the plugin. Document in the plugin README which scopes the server asks for.

## Headers from a script: headersHelper

Use a helper when a token expires or has to be computed.

```json
{
  "type": "http",
  "url": "https://mcp.example.com/helper",
  "headersHelper": "${CLAUDE_PLUGIN_ROOT}/scripts/headers.sh"
}
```

The contract:

- The command prints one JSON object of string keys and string values to stdout.
- It runs in a shell and is stopped after 10 seconds.
- For a plugin server, the working directory is the plugin root.
- It receives `CLAUDE_CODE_MCP_SERVER_NAME`, `CLAUDE_CODE_MCP_SERVER_URL` and `CLAUDE_PLUGIN_ROOT`.
- It runs again at every connection and reconnection, and once more after a `401` or `403` answer. Claude Code caches nothing, so the script owns token reuse.
- Its headers override static `headers` with the same name.
- For a server from a plugin or a project `.mcp.json`, Claude Code removes every variable from the helper environment whose name looks like a credential, such as names with `TOKEN`, `SECRET`, `PASSWORD`, `KEY` or `AUTH`. The script must read its secret from a file or a credential store.

## Values from the shell

`${VAR}` and `${VAR:-default}` read the environment of the user. Use them for values that are not secret, such as a region or a log level. Credential variables read as empty in a remote `url` and `headers`. Use `userConfig` for secrets.

## Never

- A literal token in `headers`, `env` or `url`. The validator warns about a header value that looks like a credential.
- An `http://` URL to a host that is not loopback. The validator warns, because headers travel in clear text.
- A secret in the plugin README, in a template or in a commit.
