# ArcGIS Online MCP

Use Codex, Claude Desktop, or another MCP client with ArcGIS Online. This repository is independently installable and uses your own account, endpoint, and data. **23 tools** · MCP stdio · Python 3.11+.

[العربية](README.ar.md) · [Tool reference](docs/TOOLS.md) · [Detailed API](docs/API.md) · [Configuration](docs/CONFIGURATION.md) · [Security](SECURITY.md)

## Requirements

Windows with ArcGIS Pro sign-in, or a supported ArcGIS API for Python environment with a saved profile. The MCP adapter needs a separate Python 3.11+ environment with pip. Product licenses, service permissions, network access and any metered service costs remain the user’s responsibility.

## Install

```sh
git clone https://github.com/saadbarghouth2-blip/arcgis-online-mcp.git
cd arcgis-online-mcp
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
```

Linux/macOS (where the target product is supported):

```sh
.venv/bin/python -m pip install -e .
```

## Connect your service

Default authentication uses your existing ArcGIS Pro sign-in on Windows. For other systems install the ArcGIS API for Python into a compatible, separate Python environment, create a named authenticated GIS profile using Esri’s supported sign-in flow, set `ARCGIS_AUTH_MODE=profile`, `ARCGIS_PROFILE=your-profile`, and `ARCGIS_PYTHON` to that environment’s Python. Set `ARCGIS_PORTAL_URL` to the intended portal; it must match your signed-in session. Optional `ARCGIS_EXPECTED_ORG` locks the session to an organization URL key. No organization is hardcoded. Each operation authenticates as you; new items are private.

See `.env.example` for variable names. It is a reference file, **not loaded automatically**. Pass environment variables through your MCP client’s server `env` configuration or its launching process. Do not commit populated credentials. On Windows optional encrypted storage is per Windows user and remains on that computer.

## Configure your MCP client

Copy the entry in [examples/codex-config.toml](examples/codex-config.toml) or [examples/claude_desktop_config.json](examples/claude_desktop_config.json) into your client’s existing configuration. Replace **both absolute paths**. On Windows use `C:/path/to/arcgis-online-mcp/.venv/Scripts/python.exe` and `C:/path/to/arcgis-online-mcp/launch.py`. Merge the server entry; do not replace unrelated client settings. Restart or reconnect your client after changing its configuration.

## Enable editing deliberately

**Read-only by default.** Set `GIS_MCP_ALLOW_WRITES=1` in this server’s environment only when you want editing, publishing, exporting, project changes or code execution. All tools remain discoverable; a write tool returns a clear permission error until enabled. This opt-in is checked before dispatch, and does not grant any extra database or service permissions. MCP tool annotations identify read-only operations to clients.

Example Codex environment section (add under the server entry):

```toml
[mcp_servers.arcgis-online-mcp.env]
GIS_MCP_ALLOW_WRITES = "1"
```

Replace `arcgis-online-mcp` with this repository’s MCP server key. For Claude add `"env": {"GIS_MCP_ALLOW_WRITES": "1"}` to its server entry.

## Verify

```powershell
.\.venv\Scripts\python.exe scripts/verify_connection.py
```

Use `.venv/bin/python` on Linux/macOS. The script initializes a real MCP stdio session, lists tools, and calls `connection_status`. A successful tool listing alone is not treated as a successful service connection. Verification is read-only and exits nonzero on failure.

Offline checks: `python -m unittest discover -s tests -v`. These do not require a live GIS application or credentials. GitHub Actions runs these checks; it cannot verify your local desktop or private services.

## Troubleshooting

- Confirm the target application/service is running and credentials have the required permissions.
- Run the verification command with the exact Python interpreter configured in your MCP client.
- Keep standard output reserved for MCP; diagnostic messages belong on standard error.
- A timed-out write may have completed: inspect the remote object before retrying.
- Desktop bridges operate as your OS user. Use a trusted local MCP client and keep local bridge access restricted.

## License and attribution

MIT — see [LICENSE](LICENSE).
