import unittest
from unittest.mock import patch
from engines.manager import EngineManager
from engines.base import BaseEngine
from engines.providers.ollama import Provider
from io import BytesIO
class EngineTests(unittest.TestCase):
    def test_discovery(self):
        self.assertIn('ollama',EngineManager.available())
        self.assertIsInstance(EngineManager.create('ollama',{}),BaseEngine)
    def test_unknown(self):
        with self.assertRaises(ValueError): EngineManager.create('../bad',{})
    def test_legacy_config(self):
        self.assertEqual(EngineManager.create('ollama',{'ollama':{'url':'http://localhost:9999'}}).config['url'],'http://localhost:9999')
    @patch('engines.providers.ollama.urlopen')
    def test_stream(self,mock):
        mock.return_value=BytesIO(b'{"message":{"content":"hello"},"done":true}\n')
        chunks=[]
        self.assertEqual(Provider({'url':'http://localhost'}).generate('test',[],True,chunks.append),'hello')
        self.assertEqual(chunks,['hello'])
