import unittest
from types import SimpleNamespace
from remote.server import Handler

class RemoteAuthTests(unittest.TestCase):
    def handler(self,local=False,headers=None,peer='127.0.0.1'):
        h=Handler.__new__(Handler)
        h.server=SimpleNamespace(local_mode=local,token='test-token',server_port=8765)
        h.client_address=(peer,12345)
        h.headers=headers or {}
        return h
    def test_default_requires_token(self):
        self.assertFalse(self.handler().authorized())
        self.assertTrue(self.handler(headers={'Authorization':'Bearer test-token'}).authorized())
    def test_local_requires_loopback(self):
        self.assertTrue(self.handler(local=True).authorized())
        self.assertFalse(self.handler(local=True,peer='192.168.1.2').authorized())
    def test_host(self):
        self.assertTrue(self.handler(headers={'Host':'localhost:8765'}).valid_host())
        self.assertFalse(self.handler(headers={'Host':'evil.example:8765'}).valid_host())
    def test_origin(self):
        for origin,site,expected in [('http://localhost:8765','same-origin',True),('http://evil.example','cross-site',False),('null','cross-site',False),('http://localhost:9999','same-site',False)]:
            with self.subTest(origin=origin):
                self.assertEqual(self.handler(headers={'Host':'localhost:8765','Origin':origin,'Sec-Fetch-Site':site}).valid_origin(),expected)
        self.assertTrue(self.handler().valid_origin())
