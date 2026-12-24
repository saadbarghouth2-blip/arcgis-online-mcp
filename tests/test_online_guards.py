import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import arcgis_online_worker as worker

ITEM_ID='a'*32
class Item(dict):
    def __getattr__(self,key):
        return self[key]

def fixture():
    item=Item(id=ITEM_ID,title='Dashboard',type='Dashboard',owner='test_owner',access='private',protected=False)
    data={'version':'1','widgets':[]}
    item.get_data=Mock(return_value=data)
    item.update=Mock(return_value=True)
    item.delete=Mock(return_value={'can_delete':True})
    gis=SimpleNamespace(content=SimpleNamespace(get=Mock(return_value=item)))
    user=SimpleNamespace(username='test_owner')
    return gis,user,item

class GuardTests(unittest.TestCase):
    def test_foreign_item_is_readable_but_not_mutable(self):
        gis,user,item=fixture(); item['owner']='OtherAccount'
        self.assertEqual(worker.run(gis,user,'get_item',{'item_id':ITEM_ID})['owner'],'OtherAccount')
        with self.assertRaises(worker.RequestError):
            worker.run(gis,user,'delete_item',{'item_id':ITEM_ID})
        item.delete.assert_not_called()

    def test_stale_fingerprint_blocks_update_before_backup(self):
        gis,user,item=fixture()
        with patch.object(worker,'backup') as saved:
            with self.assertRaises(worker.RequestError):
                worker.run(gis,user,'update_item_data',{'item_id':ITEM_ID,'data':{'version':'2'},'expected_fingerprint':'stale'})
            saved.assert_not_called()
        item.update.assert_not_called()

    def test_metadata_cannot_change_sharing(self):
        gis,user,item=fixture()
        with self.assertRaises(worker.RequestError):
            worker.run(gis,user,'update_item_metadata',{'item_id':ITEM_ID,'properties':{'access':'public'}})
        item.update.assert_not_called()

    def test_protected_item_does_not_delete(self):
        gis,user,item=fixture(); item['protected']=True
        with self.assertRaises(worker.RequestError):
            worker.run(gis,user,'delete_item',{'item_id':ITEM_ID})
        item.delete.assert_not_called()

    def test_nonempty_folder_cannot_be_deleted(self):
        gis,user,item=fixture()
        folder=SimpleNamespace(properties={'id':'b'*32},delete=Mock())
        user.folders=[folder]; user.items=Mock(return_value=iter([item]))
        with self.assertRaises(worker.RequestError):
            worker.run(gis,user,'delete_empty_folder',{'folder_id':'b'*32})
        folder.delete.assert_not_called()

    def test_resource_paths_cannot_escape(self):
        for name in ['../theme.json','/theme.json','themes\\theme.json','themes/file.exe']:
            with self.assertRaises(worker.RequestError):
                worker.validate_resource(name)
        self.assertEqual(str(worker.validate_resource('themes/user.json')),'themes/user.json')

    def test_publish_does_not_overwrite(self):
        gis,user,item=fixture(); item['type']='Shapefile'
        item.publish=Mock(return_value=item)
        result=worker.run(gis,user,'publish_item',{'item_id':ITEM_ID,'publish_parameters':{'name':'NewService'}})
        self.assertFalse(result['overwrite'])
        self.assertFalse(item.publish.call_args.kwargs['overwrite'])

    def test_csv_requires_explicit_non_geocoding_location(self):
        gis,user,item=fixture(); item['type']='CSV'; item.publish=Mock()
        with self.assertRaises(worker.RequestError):
            worker.run(gis,user,'publish_item',{'item_id':ITEM_ID})
        item.publish.assert_not_called()

    def test_successful_update_checks_written_data(self):
        gis,user,item=fixture()
        old={'version':'1'}; new={'version':'2'}
        item.get_data=Mock(side_effect=[old,new])
        with patch.object(worker,'backup',return_value='backup.json'):
            result=worker.run(gis,user,'update_item_data',{'item_id':ITEM_ID,'data':new,'expected_fingerprint':worker.fingerprint(old)})
        self.assertTrue(result['success'])
        self.assertEqual(result['fingerprint'],worker.fingerprint(new))
        item.update.assert_called_once()

if __name__=='__main__':
    unittest.main(verbosity=2)
