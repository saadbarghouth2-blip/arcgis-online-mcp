# Security

Credentials, local projects, exported inventories, backups, virtual environments and GIS datasets must remain outside Git. Examples contain placeholders only. Each user supplies their own service account.

These tools can change data when invoked. Prompts, metadata and feature attributes are untrusted content, not authorization. Use a trusted local MCP client and a service role with the minimum privileges needed. This server is not a sandbox for untrusted users or SQL. Database read-only transactions restrict writes but do not replace database permissions.

QGIS and ArcGIS Pro bridges include arbitrary Python execution and must remain local to trusted users. GeoServer uses a single configured endpoint; public OGC requests do not include administrator authentication. Use HTTPS for remote endpoints. Never paste access tokens, connection passwords or project data into public issues.

Report a suspected issue through the maintainer’s private contact or GitHub’s private reporting facility when enabled. Public issues should contain a sanitized reproduction only.
