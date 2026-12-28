from contextlib import closing
import os
import sqlite3
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from music_sync.__main__ import main


class CommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="private-")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
        self.env.update(PYTHONUTF8="1", MUSIC_SYNC_STATE_DIR=temp.name)

    def invoke(self, *args, status, message):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "music_sync", *args],
            env=self.env, capture_output=True, encoding="utf-8", timeout=10,
        )
        self.assertEqual(result.returncode, status)
        self.assertFalse(result.stdout)
        self.assertTrue(result.stderr == message + "\n")

    def test_check(self):
        self.invoke("check", status=0, message="check succès checked Réglages valides 1800")
        self.env["MUSIC_SYNC_INTERVAL_SECONDS"] = "00900"
        self.invoke("check", status=0, message="check succès checked Réglages valides 900")
        self.env["MUSIC_SYNC_INTERVAL_SECONDS"] = "https://private.invalid/token"
        self.invoke("check", status=2, message="check échec interval Intervalle invalide")
        self.assertFalse(list(self.directory.iterdir()))

    def test_priority(self):
        self.env["MUSIC_SYNC_INTERVAL_SECONDS"] = "0"
        del self.env["MUSIC_SYNC_STATE_DIR"]
        for args in [(), ("secret",), ("init", "secret")]:
            self.invoke(*args, status=2, message="unknown échec usage Commande attendue")
        self.invoke("check", status=2, message="check échec directory Dossier privé invalide")

    def test_private_error(self):
        state = self.directory / "state"
        state.mkdir()
        neighbor = self.directory / "neighbor"
        neighbor.write_bytes(b"keep")
        with (patch.dict(os.environ, {"MUSIC_SYNC_STATE_DIR": str(state)}, clear=True),
              patch("os.link", side_effect=OSError("private-token")) as publish,
              self.assertLogs() as logs):
            self.assertEqual(main(["init"]), 3)
        publish.assert_called_once()
        self.assertEqual(logs.output, ["ERROR:root:init échec storage Stockage occupé ou inaccessible"])
        self.assertFalse(list(state.iterdir()))
        self.assertCountEqual(self.directory.iterdir(), [state, neighbor])
        self.assertEqual(neighbor.read_bytes(), b"keep")

    def test_init(self):
        self.env["MUSIC_SYNC_INTERVAL_SECONDS"] = "0"
        self.invoke("init", status=2, message="init échec interval Intervalle invalide")
        self.assertFalse(list(self.directory.iterdir()))
        del self.env["MUSIC_SYNC_INTERVAL_SECONDS"]
        self.invoke("init", status=0, message="init succès created État créé")
        self.invoke("init", status=0, message="init succès ready État reconnu")
        path = self.directory / "state.sqlite3"
        with closing(sqlite3.connect(path)) as db:
            db.execute("BEGIN EXCLUSIVE")
            self.invoke("init", status=3, message="init échec storage Stockage occupé ou inaccessible")
        path.write_bytes(b"private")
        self.invoke("init", status=3, message="init échec invalid_state État inconnu ou incompatible")
