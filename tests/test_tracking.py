from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import tempfile
import subprocess
import sys
from threading import Barrier
import unittest
from unittest.mock import patch

from music_sync.sync import Approval, Inventory, Reading
from music_sync.tracking import create, record
from test_sync import reading


class TrackingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="suivi # ")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.path = self.directory / "tracking.sqlite3"
        self.inventory = Inventory(copies=dict.fromkeys("ABCDE", "managed"))
        create(self.directory)
        self.first = reading("ABCDE")
        self.assertEqual(self.save(self.first).reason, "ok")

    def save(self, event, approval=None):
        return record(self.directory, event, self.inventory, approval=approval)

    def test_replay(self):
        self.save(reading("BCDE", 1, "loss"))
        self.assertEqual(self.save(self.first).reason, "already_seen")
        self.assertEqual(self.save(reading("AB")).reason, "conflict")
        self.assertEqual(self.save(reading("ABCDE", 0, "old")).reason, "conflict")
        error = Reading("error", "P", 2, "partial", None, ())
        self.assertEqual(self.save(error).reason, "partial")
        self.assertEqual(self.save(error).reason, "already_seen")
        self.assertEqual(self.save(reading("BCDE", 1801, "again")).decisions["A"], "wait_absence")

    def test_approval_after_restart(self):
        self.save(reading("E", 0, "loss"))
        old = Approval("P", set("ABCD"), "loss")
        self.assertEqual(self.save(reading("E", 60, "early"), old).reason, "mass")
        self.assertEqual(self.save(reading("E", 1800, "late"), old).reason, "mass")
        valid = Approval("P", set("ABCD"), "late")
        report = self.save(reading("E", 3600, "end"), valid)
        self.assertEqual(list(report.decisions.values()).count("propose_removal"), 4)
        self.assertEqual(self.save(reading("E", 3600, "end"), valid).reason, "already_seen")

    def test_two_writers(self):
        gate = Barrier(2, timeout=5)

        def writer(_):
            gate.wait()
            return self.save(reading("BCDE", 1, "same")).reason

        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(writer, range(2)))
        self.assertEqual(outcomes.count("ok"), 1)
        self.assertTrue(set(outcomes) <= {"ok", "already_seen", "storage"})
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM cycles").fetchone(), (2,))

    def test_interruptions(self):
        connect = sqlite3.connect

        class Interrupted(sqlite3.Connection):
            def execute(self, sql, *args):
                cursor = super().execute(sql, *args)
                if sql.startswith("INSERT"):
                    raise KeyboardInterrupt
                return cursor

        class LostResponse(sqlite3.Connection):
            def __exit__(self, *args):
                super().__exit__(*args)
                raise KeyboardInterrupt

        event = reading("BCDE", 0, "loss")
        for factory in (Interrupted, LostResponse):
            with patch("sqlite3.connect", lambda *a, **kw: connect(*a, **kw, factory=factory)):
                with self.assertRaises(KeyboardInterrupt):
                    self.save(event)
            if factory is Interrupted:
                with closing(connect(self.path)) as db:
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM cycles").fetchone(), (1,))
        self.assertEqual(self.save(event).reason, "already_seen")
        result = self.save(reading("BCDE", 1800, "later"))
        self.assertEqual(result.decisions["A"], "propose_removal")

    def test_refuse_alias(self):
        os.link(self.path, self.directory / "alias")
        original = self.path.read_bytes()
        self.assertEqual(self.save(reading("ABC", 1, "other")).reason, "storage")
        self.assertEqual(original, self.path.read_bytes())

    def test_refuse_unknown_state(self):
        original = self.path.read_bytes()
        for sql in ("PRAGMA user_version=9", "PRAGMA application_id=1",
                    "CREATE TABLE foreign_table(x)", "UPDATE cycles SET result='{}'"):
            with closing(sqlite3.connect(self.path)) as db, db:
                db.execute(sql)
            before = self.path.read_bytes()
            self.assertEqual(self.save(self.first).reason, "storage")
            self.assertEqual(self.path.read_bytes(), before)
            self.path.write_bytes(original)
        self.path.write_bytes(b"foreign")
        self.assertEqual(self.save(self.first).reason, "storage")
        self.assertEqual(self.path.read_bytes(), b"foreign")
        self.path.unlink()
        self.assertEqual(self.save(self.first).reason, "storage")
        self.assertFalse(self.path.exists())

    def test_process_exit_before_commit(self):
        script = """
import os, sqlite3, sys
from pathlib import Path
db = sqlite3.connect(Path(sys.argv[1]) / 'tracking.sqlite3')
db.execute("BEGIN IMMEDIATE")
db.execute("DELETE FROM cycles")
os._exit(7)
"""
        result = subprocess.run([sys.executable, "-B", "-c", script, str(self.directory)],
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 7)
        self.assertEqual(self.save(self.first).reason, "already_seen")
        self.assertEqual(self.save(reading("ABCD", 1, "new")).reason, "ok")

    def test_unknown_playlist_invalidates_approval(self):
        self.save(reading("E", 0, "loss"))
        error = Reading("bad", "", 60, "complete", 0, ())
        self.assertEqual(self.save(error).reason, "inconsistent")
        self.assertEqual(self.save(error).reason, "already_seen")
        old = Approval("P", set("ABCD"), "loss")
        after = self.save(reading("E", 1800, "next"), old)
        self.assertEqual(after.reason, "mass")
        self.assertNotIn("propose_removal", after.decisions.values())

    def test_refuse_truncated_journal(self):
        path = self.directory / "tracking.sqlite3-journal"
        before = self.path.read_bytes()
        for data in (bytes(8), bytes(8192), bytes.fromhex("d9d505f920a163d7")):
            path.write_bytes(data)
            self.assertEqual(self.save(reading("ABCDE", 1, "new")).reason, "storage")
            self.assertEqual(path.read_bytes(), data)
            self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_input_not_persisted(self):
        self.save(reading("E", 0, "loss"))
        before = self.path.read_bytes()
        invalid = Approval("P", list("ABCD"), "loss")
        self.assertEqual(self.save(reading("E", 1800, "next"), invalid).reason, "storage")
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.save(self.first).reason, "already_seen")

    def test_corrupt_inventory(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE cycles SET inputs=json_set(inputs,'$[1].copies',json('[]'))")
        before = self.path.read_bytes()
        self.assertEqual(self.save(self.first).reason, "storage")
        self.assertEqual(self.path.read_bytes(), before)
