# Created by the IDE assistant
import unittest
from click.testing import CliRunner
from src.cli import cli

class TestCli(unittest.TestCase):
    def test_run_command(self):
        runner = CliRunner()
        # Create a dummy payload file for testing
        with open('dummy_payload.json', 'w') as f:
            f.write('{}')
        result = runner.invoke(cli, ['run', '--payload', 'dummy_payload.json'])
        self.assertEqual(result.exit_code, 0)
        self.assertIn('Running with payload: dummy_payload.json', result.output)

if __name__ == '__main__':
    unittest.main()
