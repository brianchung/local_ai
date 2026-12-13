import tempfile
import sqlite3
import unittest
from pathlib import Path
from types import SimpleNamespace
from core.history import History
from core.memory.manager import MemoryManager,new_id
from core.memory.context import inject

class MemoryTests(unittest.TestCase):
    def test_migration_and_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'history.sqlite3'
            with sqlite3.connect(path) as db:
                db.execute('CREATE TABLE history (id INTEGER PRIMARY KEY, timestamp TEXT, question TEXT, answer TEXT, engine TEXT, model TEXT, rules TEXT, format TEXT, attachment TEXT, source TEXT)')
                db.execute("INSERT INTO history(question,answer) VALUES ('legacy','old')")
            h=History(path)
            a,b=new_id(),new_id()
            h.add('Fedora','Linux',conversation=a)
            h.add('Secret','Other',conversation=b)
            memory=MemoryManager(h)
            prompt=[{'role':'system','content':'Rules'},{'role':'user','content':'Compare it'}]
            result=memory.messages(a,prompt,SimpleNamespace(config={'context_window':4096}))
            self.assertEqual([m['content'] for m in result],['Rules','Fedora','Linux','Compare it'])
            self.assertEqual(memory.messages(new_id(),prompt,SimpleNamespace()),prompt)
            h.clear()
            self.assertEqual(memory.messages(a,prompt,SimpleNamespace()),prompt)
    def test_budget(self):
        prompt=[{'role':'user','content':'Question'}]
        profile={'enabled':True,'max_pairs':5,'max_bytes':100,'context_fraction':.35,'reserve_tokens':1024}
        self.assertEqual(inject(prompt,[{'question':'x'*500,'answer':'y'}],profile),prompt)
