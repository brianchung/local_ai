import unittest
from unittest.mock import Mock, patch
from remote.server import Handler, main

class ReliabilityTests(unittest.TestCase):
    def handler(self):
        h=Handler.__new__(Handler)
        h.send_response=Mock()
        h.send_header=Mock()
        h.end_headers=Mock()
        h.wfile=Mock()
        return h
    def test_body_disconnect(self):
        h=self.handler()
        h.wfile.write.side_effect=BrokenPipeError()
        h.send_data(200,b'answer')
        h.send_data(502,b'error')
        self.assertTrue(h.close_connection)
        h.send_response.assert_called_once_with(200)
    def test_header_disconnect(self):
        h=self.handler()
        h.end_headers.side_effect=ConnectionResetError()
        h.send_data(200,b'answer')
        self.assertTrue(h.close_connection)
        h.wfile.write.assert_not_called()
    @patch('remote.server.ThreadingHTTPServer',side_effect=OSError(98,'Address already in use'))
    @patch('sys.argv',['server','--local'])
    def test_port_conflict(self,server):
        self.assertEqual(main(),1)
