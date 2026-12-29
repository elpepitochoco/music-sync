from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class ReportTests(unittest.TestCase):
    def test_failed_subtest(self):
        with tempfile.TemporaryDirectory() as root:
            tests = Path(root) / "tests"
            tests.mkdir()
            # La copie isolée ne charge aucun test d’intégration du dépôt.
            (tests / "audio_debian.py").touch()
            runner = shutil.copy(Path(__file__).with_name("run.py"), tests)
            (tests / "test_probe.py").write_text("""
import unittest

class Probe(unittest.TestCase):
    def test_case(self):
        with self.subTest(value="private-token"):
            self.fail("private-error")
""", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-I", "-B", "-X", "utf8", runner],
                capture_output=True, encoding="utf-8", timeout=10,
            )
        self.assertEqual(result.returncode, 1)
        self.assertFalse(result.stderr)
        self.assertEqual(result.stdout.splitlines()[1:], [
            "test_probe.Probe.test_case échec", "Total 1, échecs 1",
        ])
