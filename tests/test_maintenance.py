import json
from unittest.mock import patch

from distribution_fixtures import Installation
from music_sync import publication, sync
from music_sync.playlist import key


class Backup(Installation):
    def setUp(self):
        super().setUp()
        self.destination = self.state.parent / "backup"
        self.destination.mkdir()
        self.env["MUSIC_SYNC_MAINTENANCE_DIR"] = str(self.destination)
        self.assertEqual(self.command("init"), 0)
        with self.registry() as store:
            store.save_tracking(sync.Tracking(key("P_1", "p"), {self.video}))
            store.publish(self.video, "Test", "input", lambda p: p.write_bytes(b"signal"))
        self.path = next(self.library.iterdir())

    def test_isolated_restore(self):
        self.assertEqual(self.command("snapshot"), 0)
        self.assertEqual(self.command("snapshot"), 2)
        self.assertEqual(self.command("restore"), 2)
        self.library.rename(self.library.with_name("old"))
        self.library.mkdir()
        self.assertEqual(self.command("restore", "--confirm-isolated"), 2)
        self.path.write_bytes(b"wrong")
        self.assertEqual(self.command("restore", "--confirm-isolated"), 2)
        self.path.write_bytes(b"signal")
        before = self.db.read_bytes()
        with patch.object(publication, "save", side_effect=KeyboardInterrupt):
            self.assertEqual(self.command("restore", "--confirm-isolated"), 130)
        self.assertEqual(before, self.db.read_bytes())
        self.assertEqual(self.command("restore", "--confirm-isolated"), 0)
        with self.registry() as store:
            self.assertEqual(store.inventory(), {self.video: "managed"})
            self.assertFalse(store.policy.enabled)
        self.assertEqual(self.command("restore", "--confirm-isolated"), 2)

    def test_invalid_backup(self):
        extra = self.library / "extra"
        extra.touch()
        self.assertEqual(self.command("snapshot"), 2)
        extra.unlink()
        self.assertEqual(self.command("snapshot"), 0)
        manifest = self.destination / "manifest.json"
        data = json.loads(manifest.read_text())
        data["entries"][0]["path"] = "../extra"
        manifest.write_text(json.dumps(data))
        self.assertEqual(self.command("restore", "--confirm-isolated"), 2)
        self.assertEqual(self.path.read_bytes(), b"signal")


    def test_snapshot_interruption(self):
        with patch("music_sync.maintenance.json.dump", side_effect=KeyboardInterrupt):
            self.assertEqual(self.command("snapshot"), 130)
        self.assertEqual(self.command("snapshot"), 2)
        self.assertEqual(self.command("restore", "--confirm-isolated"), 2)
        self.assertEqual(self.path.read_bytes(), b"signal")
