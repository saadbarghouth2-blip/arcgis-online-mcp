import os,sys,unittest
from pathlib import Path
from types import ModuleType,SimpleNamespace
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import arcgis_online_worker as worker

class AuthenticationTests(unittest.TestCase):
    def fixture(self):
        user=SimpleNamespace(username='example_user',get=lambda key:'org_user')
        gis=SimpleNamespace(url='https://example.maps.arcgis.com',users=SimpleNamespace(me=user),properties={'name':'Example','id':'example_org','urlKey':'example'})
        sdk=ModuleType('arcgis.gis');sdk.GIS=Mock(return_value=gis)
        return sdk

    def test_saved_profile_authentication_is_not_tied_to_pro(self):
        sdk=self.fixture()
        with patch.dict(sys.modules,{'arcgis.gis':sdk}),patch.dict(os.environ,{'ARCGIS_AUTH_MODE':'profile','ARCGIS_PROFILE':'example_profile','ARCGIS_PORTAL_URL':'https://example.maps.arcgis.com'},clear=True),patch.object(worker,'EXPECTED_ORG',''):
            result=worker.main({'operation':'connection_status'})
            self.assertTrue(result['connected'])
            self.assertEqual(result['portal'],'https://example.maps.arcgis.com')
            sdk.GIS.assert_called_once_with(profile='example_profile')

    def test_configured_portal_mismatch_is_rejected(self):
        sdk=self.fixture()
        with patch.dict(sys.modules,{'arcgis.gis':sdk}),patch.dict(os.environ,{'ARCGIS_AUTH_MODE':'profile','ARCGIS_PROFILE':'example_profile','ARCGIS_PORTAL_URL':'https://another.maps.arcgis.com'},clear=True),patch.object(worker,'EXPECTED_ORG',''):
            with self.assertRaises(worker.RequestError):
                worker.main({'operation':'connection_status'})

    def test_profile_requires_explicit_name(self):
        sdk=self.fixture()
        with patch.dict(sys.modules,{'arcgis.gis':sdk}),patch.dict(os.environ,{'ARCGIS_AUTH_MODE':'profile'},clear=True):
            with self.assertRaises(worker.RequestError):
                worker.main({'operation':'connection_status'})
            sdk.GIS.assert_not_called()
