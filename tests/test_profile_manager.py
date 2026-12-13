import tempfile
import unittest
from pathlib import Path
from core.profile_manager import ProfileManager
class ProfileTests(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/'rules/general/default.md'
            p.parent.mkdir(parents=True)
            p.write_text('original')
            m=ProfileManager(root)
            m.save('rules','general/default','updated')
            self.assertEqual(p.read_text(),'original')
            self.assertEqual(m.get('rules','general/default'),'updated')
            m.save('rules','custom/new','new',create=True)
            m.delete('rules','general/default')
            self.assertNotIn('general/default',m.entries('rules'))
            self.assertTrue(list((root/'backups').rglob('*.md')))
            with self.assertRaises(ValueError): m.delete('rules','custom/new')
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            m=ProfileManager(d)
            for name in ('../bad','global/base','a/b/c'):
                with self.assertRaises(ValueError): m.save('rules',name,'test',create=True)
