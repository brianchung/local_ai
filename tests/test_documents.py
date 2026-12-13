import tempfile
import unittest
from pathlib import Path
from readers.manager import read
from exporters.manager import export
from core.documents import chunks
import cli

class DocumentTests(unittest.TestCase):
    def test_text_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'test.md'
            export('Hello',path)
            self.assertEqual(read(path),'Hello')
            with self.assertRaises(FileExistsError): export('overwrite',path)
    def test_chunks(self):
        self.assertEqual(chunks('abcdef',3),['abc','def'])
    def test_cli(self):
        args=cli.parser().parse_args(['summarize','file.pdf'])
        self.assertEqual(args.output,'docx')
