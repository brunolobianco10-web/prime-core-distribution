"""Run PRIME Feed's own tests and check its standalone distribution."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FEED = ROOT / "prime_feed"


def load_tests(loader, tests, pattern):
    for path in sorted((FEED / "tests").glob("test_*.py")):
        tests.addTests(loader.loadTestsFromName(f"prime_feed.tests.{path.stem}"))
    return tests


class StandaloneFeedTests(unittest.TestCase):
    def run_diff(self, after):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(FEED, Path(tmp) / "prime_feed",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            return subprocess.run(
                [sys.executable, "-E", "-S", "-B", "-m", "prime_feed", "diff",
                 "prime_feed/examples/before.xml", after],
                cwd=tmp, capture_output=True, text=True, timeout=15,
            )

    def test_diff_without_prime_core_or_site_packages(self):
        result = self.run_diff("prime_feed/examples/after.xml")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["changes"],
                         dict(added=1, missing=1, retitled=1, unchanged=1))

    def test_missing_file_does_not_expose_its_path(self):
        result = self.run_diff("private-missing.xml")
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("private-missing.xml", result.stdout + result.stderr)
        self.assertIsNone(json.loads(result.stdout)["changes"])

    def test_standalone_license_matches_repository(self):
        self.assertEqual((FEED / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
