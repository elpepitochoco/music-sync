from contextlib import redirect_stderr, redirect_stdout
import os
from pathlib import Path
import sqlite3
import sys
import unittest


class Report(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.cases = []

    def startTest(self, test):
        super().startTest(test)
        self.cases.append(test)


def main():
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    result = Report()
    print(f"Python {sys.version.split()[0]} / SQLite {sqlite3.sqlite_version}")
    with open(os.devnull, "w") as sink, redirect_stdout(sink), redirect_stderr(sink):
        loader = unittest.TestLoader()
        try:
            suite = loader.discover(str(root / "tests"))
            if sys.platform == "linux" and Path("/etc/debian_version").exists():
                suite.addTests(loader.loadTestsFromName("audio_debian"))
            if loader.errors:
                raise RuntimeError
            suite.run(result)
        except Exception:
            return "Échec de la découverte ou de la suite"

    if not result.testsRun:
        return "Échec de la suite vide"
    # Un sous-test porte les paramètres privés, seul son parent reçoit le verdict.
    failed = {getattr(test, "test_case", test)
              for test, _ in result.errors + result.failures + result.skipped}
    failed.update(result.unexpectedSuccesses)
    for test in result.cases:
        print(test.id(), "échec" if test in failed else "succès")
    print(f"Total {result.testsRun}, échecs {len(failed)}")
    return int(not result.wasSuccessful() or bool(result.skipped))


if __name__ == "__main__":
    sys.exit(main())
