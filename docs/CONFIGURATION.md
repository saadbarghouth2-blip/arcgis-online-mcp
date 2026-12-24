# Configuration reference

## Process and interpreter

Run `launch.py` using the Python interpreter in this repository’s virtual environment. It works from another working directory. Use an absolute command path; launching from a GUI may not inherit your terminal’s PATH. Windows interpreter: `C:/path/to/repository/.venv/Scripts/python.exe`. Linux/macOS interpreter: `/path/to/repository/.venv/bin/python`.

Merge the example server entry into the client configuration, keeping existing servers. Server keys must be unique. Restart/reconnect the client after updates. Default tool timeout is 180 seconds in the Codex example; timeout does not undo a remote write.

## Write policy

`GIS_MCP_ALLOW_WRITES=0` is the default. Only exact value `1` enables non-read operations. Pass it in the MCP server process environment, not as a tool argument. This is a deployment control, not a user authorization system. Keep database, service, desktop and OS permissions restrictive.

## Credentials

No credentials are distributed. Environment variables override locally stored credentials. `.env.example` documents variable names; no `.env` file is loaded automatically. Never commit a populated `.env`, local settings, project files, service inventories or backups.

For GeoServer and PostgreSQL on Windows, `configure_connection.py` verifies the connection and encrypts the entered credentials for the current Windows user using DPAPI. The encrypted file is `%APPDATA%/GIS-MCP/local-services.dpapi`; it must remain local and cannot be reused as a portable password file on someone else’s computer. Non-secret connection settings are saved beside the repository in ignored `local-service-settings.json`; `GIS_MCP_SETTINGS` can point to an alternative settings file. Linux/macOS use the service’s standard environment variables or an external secrets manager injecting them into the process.

## Product requirements

- QGIS: a local desktop session and this repository’s QGIS plugin; adapter and panel ports must match. `QGIS_MCP_PORT` defaults to 9876. The plugin listens on loopback.
- ArcGIS Pro: Windows, a licensed Pro 3.x installation, an open project and a running bridge started using `MCP_Bridge.pyt`. The adapter and bridge share the current user’s `.arcgis_mcp` IPC folder. Its optional hardening configuration also controls arbitrary Python and geoprocessing tools.
- ArcGIS Online: your own ArcGIS account, a portal session, appropriate content privileges, and network access. `ARCGIS_AUTH_MODE` is `pro` or `profile`. `ARCGIS_PYTHON` selects an interpreter where the ArcGIS SDK is installed; `ARCGIS_PRO_PYTHON` remains a compatibility alias. In `profile` mode, `ARCGIS_PROFILE` is required. Optional `ARCGIS_PORTAL_URL` verifies the portal hostname and `ARCGIS_EXPECTED_ORG` verifies its organization URL key. `GIS_MCP_DATA_DIR` selects the local backup directory; default is an OS user data directory. Do not share that directory.
- GeoServer: `GEOSERVER_URL`, `GEOSERVER_USERNAME`, `GEOSERVER_PASSWORD`. REST read/write privileges determine allowed actions. Publishing PostGIS tables additionally uses configured PostgreSQL credentials. Public OGC requests never attach admin credentials. Layer names commonly use `workspace:layer`.
- PostgreSQL: `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`; optional libpq TLS settings such as `PGSSLMODE`. No database is created or extension enabled automatically. PostGIS is needed only for spatial metadata. Read tools use read-only transactions and a 30-second statement timeout. `list_tables` returns approximate planner row counts; `-1` means unknown, not negative data. Use an explicit SELECT count query for an exact count when necessary.

## Compatibility limits

MCP protocol support is independent of GIS product availability: Linux CI can validate adapter registration, but cannot run ArcGIS Pro. A licensed desktop product cannot be replaced by installing this Python package. Hosted publishing can consume service resources and credits. Existing upstream ArcGIS Pro hardening controls may reject a tool even after MCP write access is enabled; inspect its configuration rather than weakening permissions blindly.
