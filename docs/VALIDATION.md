# Validation

Release preparation checks: fresh virtual-environment installation; offline catalogue and write-policy tests; real MCP initialization and a read-only connection check against the target service/application. Local identities, endpoints, project names and inventories are excluded.

GitHub Actions verifies offline checks on Windows and Linux with Python 3.11 and 3.12. Local application/service availability and permissions must be tested on the installer’s own system. Editing/publishing is not tested against production data.
