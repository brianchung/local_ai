import unittest
from unittest.mock import patch
from types import SimpleNamespace
import cli

class CLITests(unittest.TestCase):
    @patch('cli.run',return_value=0)
    def test_chat(self,run):
        self.assertEqual(cli.main([]),0)
        self.assertTrue(run.call_args.args[1].endswith('main.py'))
        self.assertEqual(run.call_args.args[2:],('--log-level','INFO'))
    @patch('cli.run',return_value=0)
    def test_web(self,run):
        self.assertEqual(cli.main(['web','--port','9000']),0)
        self.assertEqual(run.call_args.args[-2:],('--port','9000'))
    @patch('cli.run',return_value=0)
    def test_local_web(self,run):
        self.assertEqual(cli.main(['web','--local']),0)
        self.assertEqual(run.call_args.args[-1],'--local')
    @patch('cli.run',return_value=0)
    def test_status(self,run):
        self.assertEqual(cli.main(['status']),0)
        self.assertEqual(run.call_args.args[-1],'scripts/healthcheck.py')
    @patch('cli.subprocess.run')
    def test_dirty_update(self,run):
        run.return_value=SimpleNamespace(stdout=' M config/settings.json')
        self.assertEqual(cli.main(['update']),1)
        self.assertEqual(run.call_count,1)
    @patch('cli.run',return_value=0)
    @patch('cli.subprocess.run')
    def test_clean_update(self,subprocess_run,run):
        subprocess_run.side_effect=[SimpleNamespace(stdout=''),SimpleNamespace(stdout='main\n')]
        self.assertEqual(cli.main(['update']),0)
        self.assertEqual(run.call_args_list[0].args,('git','pull','--ff-only'))
    def test_version(self):
        self.assertEqual(cli.main(['version']),0)
    def test_config_paths(self):
        self.assertEqual(cli.main(['config']),0)
