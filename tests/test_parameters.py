import unittest
import json
from io import BytesIO
from unittest.mock import patch
from parameters.manager import resolve, mapped, OLLAMA_MAP, COMPATIBLE_MAP
from parameters.validator import validate
from engines.providers.ollama import Provider
from engines.openai_compatible import CompatibleEngine

class ParameterTests(unittest.TestCase):
    def test_defaults(self):
        p=resolve({})
        self.assertEqual(p['temperature'],0.3)
        self.assertEqual(mapped(p,OLLAMA_MAP),{'temperature':0.3,'num_ctx':4096})
        self.assertEqual(mapped(p,COMPATIBLE_MAP),{'temperature':0.3})
    def test_overrides(self):
        p=resolve({'temperature':0.7,'max_tokens':128,'top_k':20})
        self.assertEqual(mapped(p,OLLAMA_MAP)['num_predict'],128)
        self.assertNotIn('top_k',mapped(p,COMPATIBLE_MAP))
    def test_validation(self):
        for p in ({'temperature':True},{'top_p':1.1},{'max_tokens':0},{'seed':1.5},{'unknown':1}):
            with self.assertRaises(ValueError): validate(p)
    @patch('engines.providers.ollama.urlopen')
    def test_ollama_payload(self,mock):
        mock.return_value=BytesIO(b'{"message":{"content":"ok"}}')
        Provider({'url':'http://localhost','max_tokens':128}).generate('m',[])
        payload=json.loads(mock.call_args.args[0].data)
        self.assertEqual(payload['options']['num_predict'],128)
    @patch.object(CompatibleEngine,'request')
    def test_compatible_payload(self,mock):
        mock.return_value=BytesIO(b'{"choices":[{"message":{"content":"ok"}}]}')
        CompatibleEngine({'url':'http://localhost','top_p':0.8,'top_k':40}).generate('m',[])
        payload=mock.call_args.args[1]
        self.assertEqual(payload['top_p'],0.8)
        self.assertNotIn('top_k',payload)
