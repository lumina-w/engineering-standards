import subprocess
import sys
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    def test_help(self):
        script = Path(__file__).resolve().parents[1] / "src" / "main.py"
        result = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, check=True)
        self.assertIn("Internal tool starter", result.stdout)

    def test_invalid_option_fails(self):
        script = Path(__file__).resolve().parents[1] / "src" / "main.py"
        result = subprocess.run([sys.executable, str(script), "--unknown"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
