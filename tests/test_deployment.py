from pathlib import Path
from unittest.mock import patch

from distribution_fixtures import Installation
from music_sync import distribution


class Deployment(Installation):
    def test_compose_separation(self):
        base = Path(__file__).resolve().parents[1]
        worker, sync = (base / "compose.example.yaml").read_text().split("\n  syncthing:")
        self.assertIn("target: /media\n", worker)
        self.assertNotIn("target: /media/", worker)
        for target in ("/sources", "/mapping.csv"):
            self.assertIn(f"target: {target}\n        read_only: true", worker)
        sync = sync.split("\nsecrets:")[0]
        self.assertEqual(sync.count("target:"), 2)
        self.assertIn("target: /published\n        read_only: true", sync)
        self.assertIn("condition: service_healthy", sync)
        self.assertIn("kill -TERM 1", worker)
        self.assertIn("check-share", worker)
        self.assertIn("STGUIADDRESS: 127.0.0.1", sync)
        self.assertNotIn("api_key", sync)
        self.assertNotIn("playlist_id", sync)
        self.assertEqual((base / ".dockerignore").read_text().splitlines(),
                         ["**", "!music_sync/", "!music_sync/*.py"])

    def test_file_credentials(self):
        folder = self.state.parent / "secrets"
        folder.mkdir()
        with self.assertRaises(ValueError):
            distribution.credentials(self.env, folder)
        for name in ("api_key", "playlist_id"):
            self.env.pop("MUSIC_SYNC_" + name.upper())
            (folder / name).write_text("private-key")
        result = distribution.credentials(self.env, folder)
        self.assertEqual(result["MUSIC_SYNC_API_KEY"], "private-key")
        self.assertNotIn("MUSIC_SYNC_API_KEY", self.env)
        (folder / "api_key").write_text("")
        with self.assertRaises(ValueError):
            distribution.credentials(self.env, folder)
        (folder / "api_key").unlink()
        with self.assertRaises((ValueError, OSError)):
            distribution.credentials(self.env, folder)

    def test_share_boundary(self):
        self.assertEqual(self.command("init"), 0)
        marker = self.library / ".stfolder"
        self.assertEqual(self.command("check-share"), 2)
        marker.mkdir()
        with patch("music_sync.publication.save", side_effect=KeyboardInterrupt):
            self.assertEqual(self.command("check-share"), 130)
        with self.registry() as store:
            self.assertFalse(store.policy.share_initialized)
        for _ in range(2):
            self.assertEqual(self.command("check-share"), 0)
        for folder in (marker, self.library):
            foreign = folder / "private-key"
            foreign.touch()
            self.assertEqual(self.command("check-share"), 2)
            self.assertEqual(self.command("once"), 2)
            self.assertTrue(foreign.exists())
            foreign.unlink()
        marker.rmdir()
        self.assertEqual(self.command("once"), 2)

    def test_offline_emergency_stop(self):
        self.assertEqual(self.command("init"), 0)
        self.env.pop("MUSIC_SYNC_API_KEY")
        self.env.pop("MUSIC_SYNC_PLAYLIST_ID")
        self.assertEqual(self.command("disable-removals"), 0)
        self.assertEqual(self.command("once"), 2)
