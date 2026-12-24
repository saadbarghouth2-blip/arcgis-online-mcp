import importlib,os,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'src'))
module=importlib.import_module('arcgis_online_mcp_server')
class PolicyTests(unittest.TestCase):
    def test_reads_are_allowed_without_write_permission(self):
        with patch.dict(os.environ,{'GIS_MCP_ALLOW_WRITES':'0'}):
            for operation in module.READ_OPERATIONS:
                module._require_write_access(operation)
    def test_unknown_and_write_operations_are_denied_by_default(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(PermissionError):
                module._require_write_access('unknown_or_write')
    def test_write_access_requires_explicit_opt_in(self):
        for value in ['true','yes','0','']:
            with patch.dict(os.environ,{'GIS_MCP_ALLOW_WRITES':value}):
                with self.assertRaises(PermissionError):
                    module._require_write_access('unknown_or_write')
        with patch.dict(os.environ,{'GIS_MCP_ALLOW_WRITES':'1'}):
            module._require_write_access('unknown_or_write')
