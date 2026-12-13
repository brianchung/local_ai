import tempfile
import unittest
from pathlib import Path
from core.selector import discover_profiles
from core.prompt_builder import build
from search.base import SearchResult
from search.registry import load, available
from search.processors.deduplicate import deduplicate
from search.processors.citations import context
from search.archive import SearchArchive
from search.manager import SearchManager

class Tests(unittest.TestCase):
    def test_duplicates(self):
        r=SearchResult('a','https://example.com','b','test')
        self.assertEqual(deduplicate([r,r]),[r])
    def test_disabled(self):
        self.assertIn('searxng',available())
        self.assertEqual(load('disabled',{}).search('test',5),[])
    def test_prompt(self):
        self.assertEqual(build('a','b','c','d')[1]['content'],'d')
    def test_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'a.txt').write_text('old')
            (root/'a.md').write_text('new')
            self.assertEqual(discover_profiles(root)['a'].read_text(),'new')
    def test_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=SearchArchive(tmp)
            p=a.save('How does fusion work?',[],'test','example')
            self.assertRegex(p.name,r'^how_does_fusion_work_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}\.md$')
            self.assertIn('example',p.read_text())
            self.assertNotEqual(p,a.save('How does fusion work?',[],'test','example'))
    def test_context_budget(self):
        r=SearchResult('a','https://example.com','b'*500,'test')
        c=context([r],80)
        self.assertLessEqual(len(c),80)
        self.assertIn(r.url,c)
    def test_offline(self):
        m=SearchManager(load('disabled',{}),{'max_results':0})
        self.assertEqual(m.execute('test'),([], ''))
