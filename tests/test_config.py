from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from music_sync.config import settings


class SettingsTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.env = {"MUSIC_SYNC_STATE_DIR": temp.name}

    def test_interval_without_directory(self):
        from music_sync.config import interval_seconds

        self.assertEqual(interval_seconds({}), "1800")
        self.assertEqual(interval_seconds({"MUSIC_SYNC_INTERVAL_SECONDS": "00900"}), "900")
        with self.assertRaises(ValueError):
            interval_seconds({"MUSIC_SYNC_INTERVAL_SECONDS": "0"})

    def test_interval(self):
        self.assertEqual(settings(self.env)[1], "1800")
        for value in ("900", "000900"):
            self.env["MUSIC_SYNC_INTERVAL_SECONDS"] = value
            self.assertEqual(settings(self.env)[1], "900")
        for value in ("", "0", "00", "-1", "+1", "2.5", " 3", "٣", "text"):
            self.env["MUSIC_SYNC_INTERVAL_SECONDS"] = value
            with self.assertRaisesRegex(ValueError, "^interval$"):
                settings(self.env)

    def test_directory(self):
        for value in ("", ".", str(Path(self.env["MUSIC_SYNC_STATE_DIR"]) / "missing")):
            with self.assertRaisesRegex(ValueError, "^directory$"):
                settings({"MUSIC_SYNC_STATE_DIR": value})
        with patch("os.scandir", side_effect=PermissionError("private")):
            with self.assertRaisesRegex(ValueError, "^directory$"):
                settings(self.env)
        with patch("music_sync.config.is_link", return_value=True):
            with self.assertRaisesRegex(ValueError, "^directory$"):
                settings(self.env)
