from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from music_sync.state import initialize


class StateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="café # %")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.path = self.directory / "state.sqlite3"

    def test_reopen(self):
        self.assertEqual(initialize(self.directory), "created")
        before = self.path.read_bytes(), self.path.stat().st_mtime_ns
        self.assertEqual(initialize(self.directory), "ready")
        self.assertEqual(before, (self.path.read_bytes(), self.path.stat().st_mtime_ns))
        self.assertEqual(list(self.directory.iterdir()), [self.path])
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA application_id").fetchone(), (0x4D53594E,))
            self.assertEqual(db.execute("PRAGMA user_version").fetchone(), (1,))

    def test_unknown(self):
        for data in (b"", b"foreign", b"SQLite format 3\0" + bytes(400)):
            self.path.write_bytes(data)
            self.assertEqual(initialize(self.directory), "invalid_state")
            self.assertEqual(self.path.read_bytes(), data)
        self.path.unlink()
        self.path.mkdir()
        self.assertEqual(initialize(self.directory), "invalid_state")

    def test_trailing_data(self):
        initialize(self.directory)
        original = self.path.read_bytes() + b"unexpected"
        self.path.write_bytes(original)
        self.assertEqual(initialize(self.directory), "invalid_state")
        self.assertEqual(self.path.read_bytes(), original)

    def test_format(self):
        for sql in ("PRAGMA user_version=2", "PRAGMA application_id=42",
                    "CREATE TABLE foreign_data(value)", "PRAGMA journal_mode=WAL"):
            self.assertEqual(initialize(self.directory), "created")
            with closing(sqlite3.connect(self.path)) as db:
                db.execute(sql).fetchall()
            before = self.path.read_bytes()
            self.assertEqual(initialize(self.directory), "invalid_state")
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.directory.iterdir()), [self.path])
            self.path.unlink()

    def test_sidecars(self):
        for present in (False, True):
            if present:
                initialize(self.directory)
            for suffix in ("-wal", "-shm", "-journal"):
                other = Path(str(self.path) + suffix)
                other.write_bytes(b"keep")
                self.assertEqual(initialize(self.directory), "invalid_state")
                self.assertEqual(self.path.exists(), present)
                self.assertEqual(other.read_bytes(), b"keep")
                other.unlink()

    def test_link(self):
        try:
            self.path.symlink_to(self.directory / "absent")
        except OSError:
            from unittest.mock import patch
            self.path.touch()
            with patch("music_sync.state.is_link", return_value=True):
                self.assertEqual(initialize(self.directory), "invalid_state")
        else:
            self.assertEqual(initialize(self.directory), "invalid_state")
            self.assertTrue(self.path.is_symlink())
