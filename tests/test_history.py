import tempfile
import unittest
from pathlib import Path
from core.history import History

class HistoryTests(unittest.TestCase):
    def test_persistence_search_delete(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'history.sqlite3'
            h=History(path)
            h.add('Question','Answer',model='test')
            h=History(path)
            entries=h.list('answer')
            self.assertEqual(len(entries),1)
            self.assertEqual(h.get(entries[0]['id'])['question'],'Question')
            h.delete(entries[0]['id'])
            self.assertEqual(h.list(),[])
            h.add('Second','Answer')
            h.clear()
            self.assertEqual(h.list(),[])
