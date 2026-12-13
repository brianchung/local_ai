import unittest
from unittest.mock import patch
from pathlib import Path
import base64
from remote.documents import document

class RemoteDocumentsTests(unittest.TestCase):
    def data(self):
        return dict(filename='../../test.txt',file=base64.b64encode(b'hello').decode(),engine='ollama',model='test',rules='general/default',format='research/legacy',output='md')
    @patch('remote.documents.process')
    def test_upload_export_cleanup(self,process):
        paths=[]
        def fake(args):
            path=Path(args.file)
            paths.append(path)
            self.assertEqual(path.name,'input.txt')
            self.assertEqual(path.read_bytes(),b'hello')
            return 'Summary'
        process.side_effect=fake
        result=document(self.data())
        self.assertEqual(base64.b64decode(result['download']),b'Summary')
        self.assertFalse(paths[0].exists())
    def test_invalid_type(self):
        data=self.data()
        data['filename']='test.exe'
        with self.assertRaises(ValueError): document(data)
    def test_invalid_encoding(self):
        data=self.data()
        data['file']='!!!'
        with self.assertRaises(ValueError): document(data)
