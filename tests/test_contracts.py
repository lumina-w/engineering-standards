import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StandardsTests(unittest.TestCase):
    def test_package_versions_match(self):
        package = json.loads((ROOT / 'package.json').read_text())
        lock = json.loads((ROOT / 'package-lock.json').read_text())
        self.assertEqual(package['version'], lock['version'])
        self.assertEqual(package['version'], lock['packages']['']['version'])

    def test_existing_package_entry_points_are_present(self):
        package = json.loads((ROOT / 'package.json').read_text())
        for path in [package['main'], *package['files']]:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).exists())

    def test_flow_json_is_valid(self):
        with (ROOT / 'rules/flow.json').open() as source:
            self.assertIsInstance(json.load(source), dict)

    def test_shared_configurations_are_valid_json(self):
        for path in (ROOT / 'configs').rglob('*.json'):
            with self.subTest(path=path):
                self.assertIsInstance(json.loads(path.read_text()), dict)

    def test_contract_checksum(self):
        directory = ROOT / 'contracts/internal-commercial/v1'
        checksum, filename = (directory / 'SHA256SUMS').read_text().split()
        self.assertEqual(hashlib.sha256((directory / filename).read_bytes()).hexdigest(), checksum)

    def test_commit_message_guard(self):
        samples = [('docs(docs): valid message\n', 0), ('feature: invalid\n', 1)]
        with tempfile.TemporaryDirectory() as directory:
            message = Path(directory) / 'message'
            for content, expected in samples:
                with self.subTest(content=content):
                    message.write_text(content)
                    result = subprocess.run(
                        ['bash', str(ROOT / 'hooks/guard_commit_format.sh'), str(message)],
                        cwd=ROOT, capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_installer_preserves_unrelated_hook_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            consumer = Path(directory)
            subprocess.run(['git', 'init', '-q', str(consumer)], check=True)
            package = consumer / 'node_modules/@lumina-w/dev-standards'
            package.parent.mkdir(parents=True)
            shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns('.git', 'node_modules', '__pycache__'))
            existing = consumer / '.git/hooks/pre-commit'
            existing.write_text('#!/bin/sh\nexit 0\n')
            for _ in range(2):
                subprocess.run(['bash', str(package / 'setup.sh'), '--manager=none', '--claude'],
                               cwd=consumer, capture_output=True, text=True, check=True)
            self.assertIn('exit 0', existing.read_text())
            self.assertTrue((consumer / '.git/hooks/commit-msg').exists())
            self.assertTrue((consumer / '.claude/hooks/guard_branch_scoped_git.sh').exists())


if __name__ == '__main__':
    unittest.main()
