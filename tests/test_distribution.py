import sqlite3
from threading import Event
from unittest.mock import patch

from distribution_fixtures import Clock, Installation, pages
from music_sync import distribution, sources


class Startup(Installation):
    def test_explicit_init(self):
        self.assertEqual(self.command("once"), 2)
        self.assertFalse(self.db.exists())
        self.assertEqual(self.command("init"), 0)
        before = self.db.read_bytes()
        self.assertEqual(self.command("init"), 2)
        self.assertEqual(before, self.db.read_bytes())
        self.db.unlink()
        self.assertEqual(self.command("once"), 2)
        self.assertFalse(self.db.exists())

    def test_migration(self):
        self.assertEqual(self.command("init"), 0)
        for version in (9, 1):
            db = sqlite3.connect(self.db)
            with db:
                db.execute("DELETE FROM records WHERE name='policy'")
                db.execute(f"PRAGMA user_version={version}")
            db.close()
            before = self.db.read_bytes()
            self.assertEqual(self.command("preview"), 0 if version == 1 else 2)
            backup = self.state.parent / "backup"
            backup.mkdir(exist_ok=True)
            self.env["MUSIC_SYNC_MAINTENANCE_DIR"] = str(backup)
            self.assertEqual(self.command("snapshot"), 2)
            self.assertEqual(before, self.db.read_bytes())
            self.assertEqual(self.command("once"), 0 if version == 1 else 2)
        with self.registry() as store:
            self.assertFalse(store.policy.enabled)
            self.assertEqual(store.db.execute("PRAGMA user_version").fetchone(), (2,))

    def test_preview(self):
        for args in (["preview", "--initial"], ["preview"]):
            before = {p: p.read_bytes() for p in self.state.iterdir()}
            for _ in range(2):
                self.assertEqual(self.command(*args, transport=pages()), 0)
                self.assertIn("wait_source=50", self.output)
                self.assertEqual(before, {p: p.read_bytes() for p in self.state.iterdir()})
            if not self.db.exists():
                self.assertEqual(self.command("init"), 0)
        (self.stage / "foreign").touch()
        self.assertEqual(self.command("preview"), 2)
        with sources.exclusive(self.state):
            self.assertEqual(self.command("once"), 1)

    def test_schedule(self):
        for interval in (120, 1800):
            clock = Clock()
            starts = []
            def tick():
                starts.append(clock.now)
                if len(starts) == 3:
                    clock.now += interval * 2 + 1
                return ((0, "ok") if len(starts) <= 3 else
                    (1, "partial") if len(starts) <= 6 else (2, "registry"))
            self.assertEqual(distribution.schedule(interval, tick, lambda: clock.now, clock.sleep), 2)
            start = interval * 5
            self.assertEqual(starts, [0, interval, interval*2, start, start+30,
                                      start+90, start+210])

    def test_exact_deadline_and_block(self):
        clock = Clock()
        starts = []
        def tick():
            starts.append(clock.now)
            if len(starts) == 1:
                clock.now += 120
                return 0, "ok"
            if len(starts) == 2:
                return 1, "mass"
            return 2, "configuration"
        distribution.schedule(120, tick, lambda: clock.now, clock.sleep)
        self.assertEqual(starts, [0, 120, 240])

    def test_interrupted_migration(self):
        self.command("init")
        db = sqlite3.connect(self.db)
        with db:
            db.execute("DELETE FROM records WHERE name='policy'")
            db.execute("PRAGMA user_version=1")
        db.close()
        before = self.db.read_bytes()
        with patch("music_sync.publication.save", side_effect=KeyboardInterrupt):
            self.assertEqual(self.command("once"), 130)
        self.assertEqual(before, self.db.read_bytes())
        self.assertEqual(self.command("once"), 0)

    def test_graceful_stop(self):
        stop = Event()
        calls = []
        def tick():
            calls.append(1)
            stop.set()
            return 0, "ok"
        self.assertEqual(distribution.schedule(120, tick, sleep=stop.wait,
                                               stopped=stop.is_set), 0)
        self.assertEqual(calls, [1])


    def test_interrupted_init_never_adopts_incomplete_file(self):
        with patch("music_sync.publication.save", side_effect=KeyboardInterrupt):
            self.assertEqual(self.command("init"), 130)
        self.assertTrue(self.db.exists())
        self.assertEqual(self.command("init"), 2)
        self.assertEqual(self.command("once"), 2)
