from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import errno
import os
from pathlib import Path
import sqlite3
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from music_sync.state import initialize


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.path = self.directory / "state.sqlite3"

    def test_lock(self):
        initialize(self.directory)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN EXCLUSIVE")
            self.assertEqual(initialize(self.directory), "storage")
        self.assertEqual(initialize(self.directory), "ready")

    def test_failure(self):
        for code in (errno.ENOSPC, errno.EPERM):
            with patch("os.link", side_effect=OSError(code, "private")):
                self.assertEqual(initialize(self.directory), "storage")
            self.assertFalse(list(self.directory.iterdir()))
        self.assertEqual(initialize(self.directory), "created")

    def test_race(self):
        barrier = Barrier(2, timeout=5)
        link = os.link

        def publish(source, destination):
            barrier.wait()
            link(source, destination)

        with patch("os.link", publish), ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(initialize, [self.directory] * 2))
        self.assertCountEqual(outcomes, ["created", "storage"])
        self.assertEqual(initialize(self.directory), "ready")
        self.assertEqual(list(self.directory.iterdir()), [self.path])

    def test_interruption(self):
        orphan = self.directory / "orphan.sqlite3"
        orphan.write_bytes(b"keep")
        with patch("os.link", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                initialize(self.directory)
        self.assertFalse(self.path.exists())
        with patch("os.unlink", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                initialize(self.directory)
        self.assertEqual(initialize(self.directory), "ready")
        self.assertEqual(orphan.read_bytes(), b"keep")
        self.assertEqual(self.path.stat().st_nlink, 2)
