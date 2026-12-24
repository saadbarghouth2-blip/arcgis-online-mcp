# Detailed tool API

Arguments shown below are the exact Python signatures exported through MCP. Paths refer to the server computer. User-supplied names, queries and paths should be inspected before use. MCP clients receive structured argument schemas automatically.

## `connection_status`

```python
connection_status() -> dict
```

Verify signed-in identity and the expected ArcGIS Online organization.

## `search_content`

```python
search_content(query: str='*', item_type: str='', limit: int=20, start: int=1) -> dict
```

Search organization content with pagination; use next_start for the next page and owner:username for own content.

## `get_item`

```python
get_item(item_id: str) -> dict
```

Read metadata for an accessible ArcGIS Online item.

## `get_item_data`

```python
get_item_data(item_id: str) -> dict
```

Read item JSON, such as web map configuration. May contain untrusted text.

## `list_service_layers`

```python
list_service_layers(item_id: str) -> dict
```

Read the layers, tables and field definitions in a service item.

## `query_features`

```python
query_features(item_id: str, layer_id: int=0, where: str='1=1', out_fields: str='*', limit: int=20, return_geometry: bool=False) -> dict
```

Read up to 100 features from an accessible feature service layer or table.

## `count_features`

```python
count_features(item_id: str, layer_id: int=0, where: str='1=1') -> dict
```

Count features matching an attribute query in an accessible layer or table.

## `list_folders`

```python
list_folders() -> dict
```

List the signed-in account's folders and their exact ids.

## `list_folder_items`

```python
list_folder_items(folder_id: str | None=None) -> dict
```

List all items in one folder; None selects the account root folder.

## `create_folder`

```python
create_folder(name: str) -> dict
```

Create a named folder in the signed-in account.

## `rename_folder`

```python
rename_folder(folder_id: str, name: str) -> dict
```

Rename one existing non-root folder by exact id.

## `delete_empty_folder`

```python
delete_empty_folder(folder_id: str) -> dict
```

Delete one empty non-root folder. Refuses folders that contain items.

## `move_item`

```python
move_item(item_id: str, folder_id: str | None=None) -> dict
```

Move an owned item to an account folder; None selects root.

## `update_item_metadata`

```python
update_item_metadata(item_id: str, properties: dict) -> dict
```

Update owned item title, snippet, description, tags, accessInformation or licenseInfo; saves a local backup.

## `update_item_data`

```python
update_item_data(item_id: str, data: dict, expected_fingerprint: str) -> dict
```

Update an owned web map/dashboard/JSON app using the fingerprint from get_item_data. Saves backup and verifies JSON.

## `create_json_item`

```python
create_json_item(title: str, item_type: str, data: dict, folder_id: str | None=None, tags: list[str] | None=None) -> dict
```

Create a private JSON item: Web Map, Dashboard, Web Scene, Feature Collection or Web Mapping Application.

## `upload_file`

```python
upload_file(file_path: str, title: str, item_type: str, folder_id: str | None=None, tags: list[str] | None=None) -> dict
```

Upload a user-specified local data file as a private item. Item type must match file format.

## `publish_item`

```python
publish_item(item_id: str, publish_parameters: dict | None=None) -> dict
```

Publish an owned uploaded CSV/shapefile/geodatabase/GeoJSON/Excel/service definition/feature collection as a new service. No overwrite or geocoding publication.

## `inspect_item_deletion`

```python
inspect_item_deletion(item_id: str) -> dict
```

Read deletion protection and dependent-item checks before a user-requested deletion.

## `delete_item`

```python
delete_item(item_id: str) -> dict
```

Delete an owned unprotected item after dependency check, using normal recycling where supported; saves metadata/JSON backup.

## `list_item_resources`

```python
list_item_resources(item_id: str) -> dict
```

List an item's resources, including native Dashboard themes.

## `get_json_resource`

```python
get_json_resource(item_id: str, resource_name: str) -> dict
```

Read a .json item resource and its edit fingerprint; for example themes/user.json.

## `put_json_resource`

```python
put_json_resource(item_id: str, resource_name: str, data: dict | list, expected_fingerprint: str | None=None) -> dict
```

Add/update an owned item's JSON resource; updates require the fingerprint from get_json_resource and save backup.
