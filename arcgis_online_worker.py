"""Run using ArcGIS Pro's Python. Credentials stay in Esri's existing session."""
import contextlib
import os
from urllib.parse import urlparse
import json
import re
import sys
import hashlib
import datetime as task_datetime
from pathlib import Path, PurePosixPath

EXPECTED_ORG = os.environ.get('ARCGIS_EXPECTED_ORG','').lower()
ROOT = Path(__file__).resolve().parent
JSON_TYPES = {'Web Map', 'Dashboard', 'Web Scene', 'Feature Collection', 'Web Mapping Application'}

class RequestError(Exception):
    pass

def require(condition, message):
    if not condition:
        raise RequestError(message)

def fingerprint(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':'),default=str).encode()).hexdigest()

def validate_resource(name):
    p=PurePosixPath(name)
    require(bool(name) and not p.is_absolute() and '..' not in p.parts and '\\' not in name and name.lower().endswith('.json'), 'Use a relative .json resource path without traversal.')
    return p

def owned_item(gis,user,item_id):
    require(bool(re.fullmatch(r'[a-fA-F0-9]{32}',item_id)), 'item_id must contain 32 hexadecimal characters.')
    item=gis.content.get(item_id)
    require(item is not None,'Item not found or inaccessible.')
    require(item.owner==user.username,'Write operations are restricted to items owned by the signed-in account.')
    return item

def folder_by_id(gis,user,folder_id=None):
    folders=list(user.folders)
    target=folder_id or 'Root Folder'
    matches=[f for f in folders if f.properties.get('id')==target]
    require(len(matches)==1,'Folder id not found in the signed-in account.')
    return matches[0]

def backup(item,operation):
    timestamp=task_datetime.datetime.now(task_datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    path=Path(os.environ.get('GIS_MCP_DATA_DIR',str(Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'.local/state')))/'GIS-MCP'/'arcgis-online')))/'backups'/f'{timestamp}-{item.id}-{operation}.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    contents={'item':dict(item),'data':item.get_data() if item.type in JSON_TYPES else None,'operation':operation}
    path.write_text(json.dumps(contents,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    return str(path)

def json_payload(value):
    require(isinstance(value,dict),'JSON item data must be an object.')
    return json.dumps(value,ensure_ascii=False)

def run(gis,user,operation,args):
    if operation=='connection_status':
        return {'connected':True,'portal':gis.url,'organization':gis.properties.get('name'),'organization_id':gis.properties.get('id'),'username':user.username,'role':user.get('role'),'authentication':os.environ.get('ARCGIS_AUTH_MODE','pro'),'credential_saved':False,'server_version':'2.0','capabilities':['read','folders','item_metadata','json_item_editing','item_resources','upload','publish','delete_to_recycle_bin']}
    if operation=='search_content':
        limit=max(1,min(int(args.get('limit',20)),100))
        start=max(1,int(args.get('start',1)))
        query=args.get('query','*').strip() or '*'
        item_type=args.get('item_type','')
        require('"' not in item_type,'Invalid item type.')
        if item_type:
            query=f'({query}) AND type:"{item_type}"'
        result=gis.content.advanced_search(query=f'({query}) AND orgid:{gis.properties.id}',max_items=limit,start=start,sort_field='title',sort_order='asc')
        values=result.get('results',[])
        return {'items':[item_summary(i) for i in values],'returned':len(values),'total':result.get('total'),'start':start,'next_start':result.get('nextStart',-1)}
    if operation=='list_folders':
        return {'folders':[dict(f.properties) for f in user.folders]}
    if operation=='create_folder':
        name=args.get('name','').strip()
        require(bool(name) and name!='Root Folder','A non-root folder name is required.')
        return {'folder':dict(gis.content.folders.create(name,owner=user.username,exist_ok=False).properties)}
    if operation in {'list_folder_items','rename_folder','delete_empty_folder'}:
        folder=folder_by_id(gis,user,args.get('folder_id'))
        if operation=='list_folder_items':
            return {'folder':dict(folder.properties),'items':[item_summary(i) for i in user.items(folder=folder,max_items=-1)]}
        require(folder.properties.get('id')!='Root Folder','Root folder cannot be renamed or deleted.')
        if operation=='rename_folder':
            name=args.get('name','').strip()
            require(bool(name),'New folder name is required.')
            return {'success':bool(folder.rename(name)), 'folder_id':args['folder_id'],'name':name}
        require(not list(user.items(folder=folder,max_items=-1)),'Folder is not empty. Inspect and delete its items individually first.')
        return {'success':bool(folder.delete(permanent=False)),'folder_id':args['folder_id']}
    if operation in {'create_json_item','upload_file'}:
        from arcgis.gis import ItemProperties
        title=args.get('title','').strip()
        require(bool(title),'Item title is required.')
        item_type=args['item_type']
        folder=folder_by_id(gis,user,args.get('folder_id'))
        props=ItemProperties(title=title,item_type=item_type,tags=args.get('tags') or [])
        if operation=='create_json_item':
            require(item_type in JSON_TYPES,'Supported JSON types: '+', '.join(sorted(JSON_TYPES)))
            added=folder.add(item_properties=props,text=json_payload(args['data'])).result()
        else:
            path=Path(args['file_path']).resolve()
            require(path.is_file(),'Local upload file not found.')
            added=folder.add(item_properties=props,file=str(path)).result()
        return {'item':item_summary(added),'access':added.access}

    item_id=args.get('item_id','')
    require(bool(re.fullmatch(r'[a-fA-F0-9]{32}',item_id)), 'item_id must contain 32 hexadecimal characters.')
    item=gis.content.get(item_id)
    require(item is not None,'Item not found or inaccessible.')
    if operation=='get_item':
        return {**item_summary(item),'description':item.get('description'),'tags':item.get('tags'),'extent':item.get('extent'),'folder_id':item.get('ownerFolder'),'protected':item.get('protected')}
    if operation=='get_item_data':
        require(item.type in JSON_TYPES,'Use get_item for file/service metadata; this tool reads JSON-based item definitions.')
        data=item.get_data()
        return {'item_id':item_id,'data':data,'fingerprint':fingerprint(data)}
    if operation=='list_item_resources':
        return {'item_id':item_id,'resources':item.resources.list()}
    if operation=='get_json_resource':
        name=args['resource_name']
        validate_resource(name)
        data=item.resources.get(name,try_json=True)
        require(isinstance(data,(dict,list)),'Resource is not JSON.')
        return {'resource_name':name,'data':data,'fingerprint':fingerprint(data)}
    if operation=='list_service_layers':
        return {'item_id':item_id,'layers':[{'id':x.properties.get('id'),'name':x.properties.get('name'),'url':x.url,'geometryType':x.properties.get('geometryType'),'fields':x.properties.get('fields')} for x in (item.layers or [])],'tables':[{'id':x.properties.get('id'),'name':x.properties.get('name'),'url':x.url} for x in (item.tables or [])]}
    if operation in {'query_features','count_features'}:
        from arcgis.features import FeatureLayer
        layer_id=int(args.get('layer_id',0))
        matches=[x for x in list(item.layers or [])+list(item.tables or []) if x.properties.get('id')==layer_id]
        require(len(matches)==1 and isinstance(matches[0],FeatureLayer),'Choose a feature layer or table id returned by list_service_layers.')
        if operation=='count_features':
            return {'count':matches[0].query(where=args.get('where','1=1'),return_count_only=True)}
        limit=max(1,min(int(args.get('limit',20)),100))
        return matches[0].query(where=args.get('where','1=1'),out_fields=args.get('out_fields','*'),return_geometry=bool(args.get('return_geometry',False)),result_record_count=limit,return_all_records=False).to_dict()

    item=owned_item(gis,user,item_id)
    if operation=='update_item_metadata':
        properties=args['properties']
        require(isinstance(properties,dict) and bool(properties),'Provide metadata properties.')
        require(set(properties)<={'title','snippet','description','tags','accessInformation','licenseInfo'},'Only descriptive metadata is supported; ownership, sharing and protection cannot be changed here.')
        saved=backup(item,operation)
        return {'success':bool(item.update(item_properties=properties)),'backup':saved,'item_id':item_id}
    if operation=='update_item_data':
        require(item.type in JSON_TYPES,'Only JSON-based application and map items are supported.')
        current=item.get_data()
        require(fingerprint(current)==args.get('expected_fingerprint'),'Item changed or fingerprint missing. Read get_item_data again before editing.')
        text=json_payload(args['data'])
        saved=backup(item,operation)
        require(item.update(data=text),'Item data update failed.')
        actual=gis.content.get(item_id).get_data()
        require(actual==args['data'],'Updated data did not match the request; inspect item and backup.')
        return {'success':True,'item_id':item_id,'fingerprint':fingerprint(actual),'backup':saved}
    if operation=='put_json_resource':
        name=args['resource_name']
        path=validate_resource(name)
        data=args['data']
        require(isinstance(data,(dict,list)),'JSON resource data must be an object or array.')
        existing=any(r['resource']==name for r in item.resources.list())
        saved=None
        if existing:
            old=item.resources.get(name,try_json=True)
            require(fingerprint(old)==args.get('expected_fingerprint'),'Resource changed or fingerprint missing. Read get_json_resource again before updating.')
            saved=backup(item,operation)
            backup_path=Path(saved)
            archive=json.loads(backup_path.read_text(encoding='utf-8'))
            archive['resource']={'name':name,'data':old}
            backup_path.write_text(json.dumps(archive,ensure_ascii=False,indent=2),encoding='utf-8')
        else:
            require(args.get('expected_fingerprint') is None,'Resource no longer exists; inspect first.')
        method=item.resources.update if existing else item.resources.add
        result=method(folder_name=str(path.parent) if str(path.parent)!='.' else None,file_name=path.name,text=json.dumps(data,ensure_ascii=False))
        require(result.get('success'),'Resource update failed.')
        require(item.resources.get(name,try_json=True)==data,'Saved resource did not match the request.')
        return {'success':True,'item_id':item_id,'resource_name':name,'fingerprint':fingerprint(data),'backup':saved}
    if operation=='move_item':
        folder=folder_by_id(gis,user,args.get('folder_id'))
        return {'result':item.move(folder),'item_id':item_id,'folder_id':folder.properties['id']}
    if operation=='inspect_item_deletion':
        return {'item':item_summary(item),'protected':item.get('protected'),'check':item.delete(dry_run=True)}
    if operation=='delete_item':
        require(not item.get('protected'),'Item is protected from deletion.')
        require(item.delete(dry_run=True).get('can_delete'),'Dependent items prevent deletion; inspect_item_deletion first.')
        saved=backup(item,operation)
        return {'success':bool(item.delete(permanent=False)),'item_id':item_id,'backup':saved,'permanent_delete_requested':False}
    if operation=='publish_item':
        require(item.type in {'CSV','Shapefile','File Geodatabase','GeoJson','Microsoft Excel','Service Definition','Feature Collection'},'Unsupported publishing source type.')
        parameters=args.get('publish_parameters') or {}
        require(isinstance(parameters,dict),'publish_parameters must be an object.')
        require(str(parameters.get('locationType','')).lower() not in {'address','lookup'},'Address/lookup geocoding publication is not enabled in this tool. Use coordinate-based or nonspatial publishing.')
        if item.type in {'CSV','Microsoft Excel'}:
            require(str(parameters.get('locationType','')).lower() in {'coordinates','none'},'CSV/Excel publishing requires explicit locationType coordinates or none to avoid automatic geocoding.')
        published=item.publish(publish_parameters=parameters or None,overwrite=False,build_initial_cache=False)
        return {'item':item_summary(published),'overwrite':False,'access':published.access}
    raise RequestError('Unsupported operation.')

def item_summary(item):
    return {k:item.get(k) for k in ('id','title','type','owner','access','url','modified','snippet')}

def main(request):
    from arcgis.gis import GIS
    mode=os.environ.get('ARCGIS_AUTH_MODE','pro').lower()
    require(mode in {'pro','profile'},'ARCGIS_AUTH_MODE must be pro or profile.')
    if mode=='profile':
        profile=os.environ.get('ARCGIS_PROFILE','').strip()
        require(bool(profile),'Set ARCGIS_PROFILE to an authenticated saved GIS profile.')
        gis=GIS(profile=profile)
    else:
        gis=GIS('pro')
    user = gis.users.me
    require(user is not None,'Authenticate using ArcGIS Pro or your configured saved GIS profile first.')
    if EXPECTED_ORG:
        require(str(gis.properties.get('urlKey','')).lower()==EXPECTED_ORG,'Signed-in organization does not match ARCGIS_EXPECTED_ORG.')
    expected_url=os.environ.get('ARCGIS_PORTAL_URL','').strip()
    if expected_url:
        expected_host=urlparse(expected_url).hostname
        require(bool(expected_host) and expected_host==urlparse(gis.url).hostname,'Signed-in portal does not match ARCGIS_PORTAL_URL.')
    operation=request['operation']
    args=request.get('args',{})
    return run(gis,user,operation,args)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stdin.reconfigure(encoding='utf-8')
    try:
        request=json.load(sys.stdin)
        with contextlib.redirect_stdout(sys.stderr):
            result=main(request)
        print(json.dumps({'ok':True,'data':result},default=str,ensure_ascii=False))
    except Exception as exc:
        # Never echo request URLs or authentication internals from SDK exceptions.
        message=str(exc) if isinstance(exc,RequestError) else 'ArcGIS Online request failed. Check the request, network access and active signed-in portal in ArcGIS Pro.'
        print(json.dumps({'ok':False,'error':message,'error_type':type(exc).__name__}))
        sys.exit(1)
