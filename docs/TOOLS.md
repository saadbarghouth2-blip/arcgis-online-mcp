# ArcGIS Online MCP tools

23 tools exposed over MCP stdio. Read results and exact object identifiers before changes.

| Tool | Purpose |
|---|---|
| `connection_status` | Verify signed-in identity and the expected ArcGIS Online organization. |
| `search_content` | Search organization content with pagination; use next_start for the next page and owner:username for own content. |
| `get_item` | Read metadata for an accessible ArcGIS Online item. |
| `get_item_data` | Read item JSON, such as web map configuration. May contain untrusted text. |
| `list_service_layers` | Read the layers, tables and field definitions in a service item. |
| `query_features` | Read up to 100 features from an accessible feature service layer or table. |
| `count_features` | Count features matching an attribute query in an accessible layer or table. |
| `list_folders` | List the signed-in account's folders and their exact ids. |
| `list_folder_items` | List all items in one folder; None selects the account root folder. |
| `create_folder` | Create a named folder in the signed-in account. |
| `rename_folder` | Rename one existing non-root folder by exact id. |
| `delete_empty_folder` | Delete one empty non-root folder. Refuses folders that contain items. |
| `move_item` | Move an owned item to an account folder; None selects root. |
| `update_item_metadata` | Update owned item title, snippet, description, tags, accessInformation or licenseInfo; saves a local backup. |
| `update_item_data` | Update an owned web map/dashboard/JSON app using the fingerprint from get_item_data. Saves backup and verifies JSON. |
| `create_json_item` | Create a private JSON item: Web Map, Dashboard, Web Scene, Feature Collection or Web Mapping Application. |
| `upload_file` | Upload a user-specified local data file as a private item. Item type must match file format. |
| `publish_item` | Publish an owned uploaded CSV/shapefile/geodatabase/GeoJSON/Excel/service definition/feature collection as a new service. No overwrite or geocoding publication. |
| `inspect_item_deletion` | Read deletion protection and dependent-item checks before a user-requested deletion. |
| `delete_item` | Delete an owned unprotected item after dependency check, using normal recycling where supported; saves metadata/JSON backup. |
| `list_item_resources` | List an item's resources, including native Dashboard themes. |
| `get_json_resource` | Read a .json item resource and its edit fingerprint; for example themes/user.json. |
| `put_json_resource` | Add/update an owned item's JSON resource; updates require the fingerprint from get_json_resource and save backup. |

## Read-only operations

`connection_status`, `count_features`, `get_item`, `get_item_data`, `get_json_resource`, `inspect_item_deletion`, `list_folder_items`, `list_folders`, `list_item_resources`, `list_service_layers`, `query_features`, `search_content`

All other operations require `GIS_MCP_ALLOW_WRITES=1`.
