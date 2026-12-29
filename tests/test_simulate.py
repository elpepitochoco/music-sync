from contextlib import redirect_stdout
import io
from pathlib import Path
import subprocess
import tempfile
import sys
import unittest
from unittest.mock import patch

from music_sync import simulate, state, tracking
from music_sync.sync import Inventory, Session
from test_sync import reading


class SimulationTests(unittest.TestCase):
    def test_command(self):
        command = [sys.executable, "-B", "-X", "utf8", "-m", "music_sync.simulate"]
        first = subprocess.run(command, capture_output=True, encoding="utf-8", check=True)
        second = subprocess.run(command, capture_output=True, encoding="utf-8", check=True)
        self.assertFalse(first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertIn("3 occurrences, 2 titres", first.stdout)
        self.assertIn("B · Attendre", first.stdout)
        self.assertIn("B · Ajouter", first.stdout)
        invalid = subprocess.run(command + ["private-token"], capture_output=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertFalse(invalid.stdout)
        self.assertTrue(invalid.stderr)
        self.assertNotIn(b"private-token", invalid.stderr)

    def test_no_io(self):
        with (patch("builtins.open", side_effect=AssertionError),
              patch("sqlite3.connect", side_effect=AssertionError),
              patch("socket.socket", side_effect=AssertionError),
              redirect_stdout(io.StringIO())):
            self.assertEqual(simulate.main([]), 0)

    def test_replay(self):
        session = Session()
        first = reading("AB")
        session.step(first, Inventory())
        session.step(reading("ABC", 10, "two"), Inventory())
        before = session.tracking
        self.assertEqual(session.step(first, Inventory()).reason, "already_seen")
        self.assertEqual(session.step(first, Inventory({"A"})).reason, "conflict")
        self.assertEqual(session.step(reading("A", 9, "three"), Inventory()).reason, "conflict")
        self.assertIs(session.tracking, before)

    def test_block_report(self):
        with redirect_stdout(io.StringIO()) as out:
            simulate.main([])
        text = out.getvalue()
        self.assertIn("Pertes massives · 4 pertes · A, B, C, D", text)
        self.assertEqual(text.count("· Proposer le retrait"), 4)
        self.assertIn("Accord confirmé", text)
        session = Session()
        session.step(reading("ABC"), Inventory())
        with redirect_stdout(io.StringIO()) as out:
            simulate.show(session, reading("private", 1, "other", "Q"), Inventory())
        self.assertEqual(out.getvalue().strip(), "Changement de playlist · aucune action")

    def test_isolation(self):
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            private = directory / "private"
            private.mkdir()
            self.assertEqual(state.initialize(private), "created")
            with self.assertRaises(ValueError):
                tracking.create(private)
            sandbox = directory / "sandbox"
            sandbox.mkdir()
            tracking.create(sandbox)
            copies = Inventory(copies=dict.fromkeys("ABCDE", "managed"))
            tracking.record(sandbox, reading("ABCDE"), copies)
            tracking.record(sandbox, reading("E", 1, "loss"), copies)
            before = {p: p.read_bytes() for p in directory.rglob("*.sqlite3")}
            self.assertEqual(len(before), 2)
            with patch.dict("os.environ", MUSIC_SYNC_STATE_DIR=root), redirect_stdout(io.StringIO()):
                simulate.main([])
            self.assertEqual(before, {p: p.read_bytes() for p in directory.rglob("*.sqlite3")})

    def test_no_false_approval(self):
        copies = Inventory(copies=dict.fromkeys("ABCDE", "managed"))
        session = Session()
        session.step(reading("ABCDE"), copies)
        session.step(reading("E", 1, "loss"), copies)
        with redirect_stdout(io.StringIO()) as out:
            simulate.show(session, reading("BCDE", 1801, "changed"), copies,
                          approval=session.tracking.challenge)
        self.assertNotIn("Accord confirmé", out.getvalue())
        self.assertIn("Proposer le retrait", out.getvalue())

    def test_approved_losses_include_protected(self):
        session = Session()
        copies = Inventory(copies={"A": "protected", "B": "managed", "E": "managed"})
        session.step(reading("ABCDE"), copies)
        session.step(reading("E", 0, "loss"), copies)
        with redirect_stdout(io.StringIO()) as out:
            simulate.show(session, reading("E", 1800, "again"), copies,
                          approval=session.tracking.challenge)
        text = out.getvalue()
        self.assertIn("Accord confirmé · 4 pertes · A, B, C, D", text)
        self.assertIn("Proposer le retrait = 1", text)
        self.assertIn("A · Conserver · cible protégée", text)
