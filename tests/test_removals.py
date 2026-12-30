import unittest
from unittest.mock import Mock, patch

from distribution_fixtures import Installation
from test_playlist import Transport, page
from music_sync import audio, publication, sync
from music_sync.playlist import key
from music_sync.sync import Inventory, Reading, Session
from test_sync import reading


class RemovalTests(unittest.TestCase):
    def setUp(self):
        self.session = Session()
        self.copies = Inventory(copies={"A": "managed"})
        self.session.step(reading("AABCDEFGHIJ"), self.copies)

    def test_timing(self):
        self.session.step(reading("ABCDEFGHIJ", cycle="single"), self.copies)
        self.assertFalse(self.session.tracking.absences)
        for t in (0, 60, 1799, 1800, 3600):
            report = self.session.step(reading("BCDEFGHIJ", t, str(t)), self.copies)
            if t < 1800:
                self.assertEqual(report.decisions["A"], "wait_absence")
            elif t == 1800:
                self.assertEqual(report.decisions["A"], "propose_removal")
            else:
                self.assertNotIn("A", report.decisions)

    def test_error_and_return(self):
        self.session.step(reading("BCDEFGHIJ", cycle="missing"), self.copies)
        self.session.step(Reading("error", "P", 10, "partial", None, ()), self.copies)
        self.assertFalse(self.session.tracking.absences)
        report = self.session.step(reading("BCDEFGHIJ", 1800, "again"), self.copies)
        self.assertEqual(report.decisions["A"], "wait_absence")
        self.session.step(reading("ABCDEFGHIJ", 1801, "back"), self.copies)
        self.assertFalse(self.session.tracking.absences)
        self.session.step(reading("BCDEFGHIJ", 1802, "gone"), self.copies, 10)
        report = self.session.step(reading("BCDEFGHIJ", 1812, "end"), self.copies, 10)
        self.assertEqual(report.decisions["A"], "propose_removal")

    def test_missing_playlist_breaks_series(self):
        self.session.step(reading("BCDEFGHIJ", cycle="loss"), self.copies)
        failure = Reading("offline", "", 60, "unavailable", None, ())
        self.assertEqual(self.session.step(failure, self.copies).reason, "unavailable")
        result = self.session.step(reading("BCDEFGHIJ", 1800, "back"), self.copies)
        self.assertEqual(result.decisions["A"], "wait_absence")


class Managed(Installation):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.command("init"), 0)
        with self.registry() as store:
            store.save_tracking(sync.Tracking(key("P_1", "p"), {self.video, key("b"), key("c")}))
            store.publish(self.video, "Test", "input", lambda p: p.write_bytes(b"signal"))
        self.path = next(self.library.iterdir())

    def read(self, at, *ids):
        self.clock.now = at
        return self.command("once", transport=Transport(page(*ids)))

    def activate(self):
        self.assertEqual(self.command("enable-removals", "--confirm-checks"), 0)

    def test_inactive_and_reset(self):
        self.assertEqual(self.command("enable-removals"), 2)
        for t in (0, 120, 240):
            self.assertEqual(self.read(t, "b", "c"), 0)
        self.activate()
        self.read(360, "b", "c")
        self.read(479, "b", "c")
        self.assertTrue(self.path.exists())
        self.assertEqual(self.command("once", transport=Transport(page("b", total=2))), 1)
        self.read(600, "b", "c")
        self.assertTrue(self.path.exists())
        self.read(720, "b", "c")
        self.assertFalse(self.path.exists())
        self.assertEqual(self.read(840, "clip_A", "b", "c"), 0)
        self.assertIn("position=1 status=waiting reason=missing", self.output)
        self.assertIn("waiting=3", self.output)

    def test_mass(self):
        self.activate()
        self.assertEqual(self.read(1, "b"), 1)
        self.assertEqual(self.command("review"), 2)
        with patch("sys.stdin.isatty", return_value=True), patch(
                "builtins.input", return_value="CONFIRM"):
            self.clock.now = 121
            self.assertEqual(self.command("review", transport=Transport(page("c"))), 1)
            self.assertTrue(self.path.exists())
            self.clock.now = 241
            self.assertEqual(self.command("review", transport=Transport(page("c"))), 0)
            self.assertFalse(self.path.exists())
            self.assertEqual(self.command("review"), 2)

    def interrupt(self):
        self.activate()
        self.read(1, "b", "c")
        with patch("pathlib.Path.unlink", side_effect=KeyboardInterrupt):
            self.assertEqual(self.read(121, "b", "c"), 130)
        self.assertFalse(self.path.exists())

    def test_interrupted_return(self):
        self.interrupt()
        self.assertEqual(self.read(241, "b", "c"), 0)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.read(361, "b", "c", "clip_A"), 0)
        self.assertEqual(self.path.read_bytes(), b"signal")

    def test_interrupted_absence(self):
        self.interrupt()
        self.assertEqual(self.read(241, "b", "c"), 0)
        self.assertTrue(list(self.stage.iterdir()))
        self.assertEqual(self.read(361, "b", "c"), 0)
        self.assertFalse(list(self.stage.iterdir()))

    def test_substitution(self):
        self.interrupt()
        self.path.write_bytes(b"foreign")
        self.assertEqual(self.read(241, "b", "c"), 2)
        self.assertEqual(self.path.read_bytes(), b"foreign")
        self.assertEqual(self.command("disable-removals"), 0)


    def test_before_move_and_after_delete(self):
        self.activate()
        self.read(1, "b", "c")
        with patch("pathlib.Path.rename", side_effect=KeyboardInterrupt):
            self.assertEqual(self.read(121, "b", "c"), 130)
        self.assertTrue(self.path.exists())
        self.assertEqual(self.command("preview"), 2)
        self.assertEqual(self.read(241, "b", "c"), 0)
        self.assertTrue(self.path.exists())
        settle = publication.Registry.settle
        def stop(store, tracking, completed, retained):
            if completed:
                raise KeyboardInterrupt
            return settle(store, tracking, completed, retained)
        with patch.object(publication.Registry, "settle", stop):
            self.assertEqual(self.read(361, "b", "c"), 130)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.read(481, "b", "c"), 0)
        with self.registry() as store:
            self.assertFalse(store.removals)

    def test_partial_batch(self):
        with self.registry() as store:
            store.save_tracking(sync.Tracking(key("P_1", "p"),
                {self.video, key("b"), key("c"), key("d")}))
            store.publish(key("b"), "B", "input", lambda p: p.write_bytes(b"second"))
        self.activate()
        self.read(1, "c", "d")
        from pathlib import Path
        unlink = Path.unlink
        def stop(path):
            if not any(self.library.iterdir()):
                raise KeyboardInterrupt
            unlink(path)
        with patch.object(Path, "unlink", stop):
            self.assertEqual(self.read(121, "c", "d"), 130)
        self.assertEqual(self.read(241, "c", "d"), 0)
        self.assertEqual(len(list(self.stage.iterdir())), 1)
        self.assertEqual(self.read(361, "c", "d"), 0)
        self.assertFalse(list(self.stage.iterdir()))

    def test_multiple_links_block_removal(self):
        self.activate()
        self.read(1, "b", "c")
        (self.root / "other").hardlink_to(self.path)
        self.assertEqual(self.read(121, "b", "c"), 2)
        self.assertEqual(self.path.read_bytes(), b"signal")

    def test_empty_approval_interrupted(self):
        self.activate()
        self.assertEqual(self.read(1), 1)
        with patch("sys.stdin.isatty", return_value=True), patch("builtins.input", return_value="CONFIRM"):
            self.clock.now = 121
            self.assertEqual(self.command("review", transport=Mock(side_effect=KeyboardInterrupt)), 130)
            self.assertEqual(self.command("review", transport=Transport(page())), 2)
            self.assertTrue(self.path.exists())
            self.assertEqual(self.read(241), 1)
            self.clock.now = 361
            self.assertEqual(self.command("review", transport=Transport(page())), 0)
            self.assertFalse(self.path.exists())

    def test_disable_and_repeat(self):
        self.activate()
        self.read(1, "b", "c")
        self.activate()
        for _ in range(2):
            self.assertEqual(self.command("disable-removals"), 0)
        self.read(121, "b", "c")
        self.read(241, "b", "c")
        self.assertTrue(self.path.exists())


    def test_preview_error_and_present_cancel(self):
        self.activate()
        self.read(120, "b", "c")
        self.clock.now = 240
        before = self.db.read_bytes()
        self.assertEqual(self.command("preview", transport=Transport(page("b", "c"))), 0)
        self.assertIn("propose_removal=1", self.output)
        self.assertEqual(before, self.db.read_bytes())
        self.read(60, "b", "c")
        self.read(240, "clip_A", "clip_A", "b", "c")
        self.read(360, "b", "c")
        self.assertTrue(self.path.exists())
        with patch("music_sync.publication.save", side_effect=KeyboardInterrupt):
            self.assertEqual(self.command("disable-removals"), 130)
        self.assertEqual(self.command("disable-removals"), 0)
        self.assertTrue(self.path.exists())

    def test_return_after_removal(self):
        self.activate()
        self.read(1, "b", "c")
        self.read(121, "b", "c")
        source = self.root / "a.wav"
        source.write_bytes(b"signal")
        with patch("music_sync.audio.inspect_audio", return_value=({}, {})), patch(
                "music_sync.audio.convert", side_effect=lambda src, dst, *_:
                dst.write_bytes(src.read_bytes())) as convert:
            for at in (241, 361):
                self.assertEqual(self.read(at, "clip_A", "b", "c"), 0)
            self.assertEqual(convert.call_count, 1)
        self.assertEqual(len(list(self.library.iterdir())), 1)
        self.assertEqual(source.read_bytes(), b"signal")

    def test_failed_activation(self):
        with patch("music_sync.publication.save", side_effect=KeyboardInterrupt):
            self.assertEqual(self.command("enable-removals", "--confirm-checks"), 130)
        with self.registry() as store:
            self.assertFalse(store.policy.enabled)


    def test_suspended_replacement_does_not_confirm(self):
        self.activate()
        self.assertEqual(self.read(1, "b"), 1)
        self.clock.now = 121
        with self.registry() as store:
            copy = store.copies[self.video]
            prior = store.tracking.absences
        with patch("shutil.which", return_value="tool"):
            self.assertEqual(audio.main(self.env, ["--replace", copy.alias, "1"],
                                        Transport(page("b"))), 1)
        with self.registry() as store:
            self.assertEqual(store.tracking.absences, prior)
            self.assertIsNone(store.tracking.challenge)

    def test_preview_waits_only_for_missing_copies(self):
        self.assertEqual(self.command("preview", transport=Transport(page("clip_A", "b", "c"))), 0)
        self.assertIn("keep=1", self.output)
        self.assertIn("reason=unmapped waiting=2", self.output)
        self.assertNotIn("reason=missing", self.output)

    def test_blocked_read_cannot_hide_a_substitution(self):
        self.activate()
        def changed(path, headers):
            self.path.write_bytes(b"foreign")
            return Transport(page("b"))(path, headers)
        self.assertEqual(self.command("once", transport=changed), 2)
        self.assertEqual(self.path.read_bytes(), b"foreign")


    def test_preview_changed_playlist_is_blocked(self):
        self.env["MUSIC_SYNC_PLAYLIST_ID"] = "P_2"
        other = page("clip_A")
        other["items"][0]["snippet"]["playlistId"] = "P_2"
        self.assertEqual(self.command("preview", transport=Transport(other)), 1)
        self.assertIn("playlist_changed", self.output)
