from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from music_sync import playlist, sources, sync
from test_playlist import Transport, page, read


class Safeguards(unittest.TestCase):
    def test_protections(self):
        a = playlist.key("a")
        prior = sync.Tracking(playlist_id=playlist.key("P_1", "p"),
                              reference={a, "b", "c"})
        copies = sync.Inventory(copies={a: "managed"})
        hidden = page("a")
        del hidden["items"][0]["snippet"]["title"]
        for data, reason in [(page(), "empty"), (hidden, "mass")]:
            report, state = sync.evaluate(prior, read(Transport(data)), copies)
            self.assertEqual(report.reason, reason)
            self.assertEqual(state.reference, prior.reference)
            if reason == "mass":
                self.assertEqual(report.decisions[a], "keep")
        prior = sync.Tracking(playlist_id="other", reference={a})
        report, state = sync.evaluate(prior, read(Transport(page("a"))), copies)
        self.assertEqual(report.reason, "playlist_changed")
        self.assertEqual(state.reference, prior.reference)


class Boundaries(unittest.TestCase):
    def test_invalid_targets_never_opened(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("../out", "a/../b", "/abs", "C:/bad", "a\\b",
                         "file:stream", "NUL.mp3", "a//b", "./b", "a\tb"):
                with patch.object(Path, "open") as opened:
                    with self.assertRaises(ValueError):
                        sources.check_audio(root, name, {})
                    opened.assert_not_called()

    def test_links_and_special_files(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "file"
            target.touch()
            (root / "alias").hardlink_to(target)
            with self.assertRaises(ValueError):
                sources.check_audio(root, "alias", {})
            self.assertEqual(sources.resolve(root, target, ["a"])[1],
                             {"a": "table_invalid"})
            with patch.object(sources, "is_link", return_value=True):
                with self.assertRaises(ValueError):
                    sources.check_audio(root, "file", {})
            if os.name == "posix":
                (root / "link").symlink_to(root)
                os.mkfifo(root / "pipe")
                for name in ("link/file", "pipe"):
                    with self.assertRaises(ValueError):
                        sources.check_audio(root, name, {})


class Controls(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root = base / "audio"
        self.state = base / "state"
        self.root.mkdir()
        self.state.mkdir()
        self.lock = self.state / "sources.lock"
        self.lock.write_bytes(b"0")
        self.table = base / "private.csv"
        self.header = "video_id,relative_path\n"
        self.table.write_text(self.header + "A,one\nB,two\nC,three")
        for name in ("one", "two"):
            (self.root / name).touch()
        self.env = dict(MUSIC_SYNC_STATE_DIR=str(self.state),
                        MUSIC_SYNC_SOURCE_DIR=str(self.root),
                        MUSIC_SYNC_MAPPING_FILE=str(self.table),
                        MUSIC_SYNC_API_KEY="private", MUSIC_SYNC_PLAYLIST_ID="P_1")

    def cli(self, transport, env=None):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = sources.main(self.env if env is None else env, transport)
        text = output.getvalue()
        for value in ("private", "P_1", "same", "Traceback", str(self.root),
                      playlist.key("A"), "three"):
            self.assertNotIn(value, text)
        return code, text

    def test_resume(self):
        a, b, c = map(playlist.key, "ABC")
        def run(cycle, prior, copies):
            return sources.check(self.env, cycle, 1800, prior, copies,
                                 Transport(page("A", "B", "C", "C")))
        def snapshot():
            return {p: p.read_bytes() for p in self.root.parent.rglob("*") if p.is_file()}
        before = snapshot()
        first = run("first", sync.Tracking(), {})
        self.assertEqual(first.paths, {a: "one", b: "two"})
        self.assertEqual(first.waits, {3: "missing"})
        self.assertEqual(first, run("first", sync.Tracking(), {}))
        self.assertEqual(snapshot(), before)
        self.table.write_text(self.header + "B,two\nC,three")
        (self.root / "three").touch()
        before = snapshot()
        second = run("second", first.tracking, {a: "managed", b: "managed"})
        self.assertEqual(second.paths, {c: "three"})
        self.assertEqual(second.report.decisions, {a: "keep", b: "keep", c: "add"})
        self.assertEqual(run("third", second.tracking, {c: "protected"}).paths, {b: "two"})
        self.assertEqual(snapshot(), before)

    def test_interval(self):
        a, b = map(playlist.key, "AB")
        prior = sync.Tracking(playlist_id=playlist.key("P_1", "p"),
                              reference={a, b}, absences={a: (0, False)})
        for env, expected in [(self.env, "wait_absence"),
                              (dict(self.env, MUSIC_SYNC_INTERVAL_SECONDS="90"), "propose_removal")]:
            result = sources.check(env, "test", 90, prior, {a: "managed"}, Transport(page("B")))
            self.assertEqual(result.report.decisions[a], expected)

    def test_cli(self):
        code, text = self.cli(Transport(page("A", "C")))
        self.assertEqual(code, 0)
        self.assertIn("position=2 reason=missing", text)
        self.assertEqual(self.cli(Transport(page()))[0], 1)
        with patch.object(sources, "resolve") as resolve:
            for failure in (OSError("private"), (403, b"private"), (200, b"private")):
                self.assertEqual(self.cli(Transport(failure))[0], 1)
            resolve.assert_not_called()
        self.assertEqual(self.cli(Transport(RuntimeError("private")))[0], 2)
        self.assertEqual(self.cli(Transport(page("A")))[0], 0)

    def test_invalid_configuration(self):
        for env in ({}, dict(self.env, MUSIC_SYNC_INTERVAL_SECONDS="0"),
                    dict(self.env, MUSIC_SYNC_MAPPING_FILE=str(self.root / "map")),
                    dict(self.env, MUSIC_SYNC_SOURCE_DIR="../private"),
                    dict(self.env, MUSIC_SYNC_API_KEY="private\n")):
            transport = Transport()
            self.assertEqual(self.cli(transport, env)[0], 2)
            self.assertFalse(transport.calls)
        self.lock.write_bytes(b"")
        self.assertEqual(self.cli(Transport())[0], 2)
        self.lock.unlink()
        self.assertEqual(self.cli(Transport())[0], 2)
        self.assertFalse(self.lock.exists())

    def test_process_interruption(self):
        program = """
import os, time
from music_sync import sources, sync
def hold(path, headers):
    print('ready', flush=True)
    time.sleep(20)
sources.check(os.environ, 'test', 0, sync.Tracking(), {}, hold)
"""
        env = dict(os.environ, **self.env, MUSIC_SYNC_INTERVAL_SECONDS="1800")
        with subprocess.Popen([sys.executable, "-B", "-c", program], env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              text=True, cwd=Path(__file__).resolve().parents[1]) as child:
            try:
                self.assertEqual(child.stdout.readline().strip(), "ready")
                transport = Transport()
                self.assertEqual(self.cli(transport), (1, "busy\n"))
                self.assertFalse(transport.calls)
            finally:
                child.kill()
        self.assertEqual(self.cli(Transport(page("A")))[0], 0)
        self.assertEqual(self.lock.read_bytes(), b"0")

    def test_only_selected_files_opened(self):
        self.table.write_text(self.header + "A,one\nB,two\nC,three")
        with patch.object(sources, "check_audio", wraps=sources.check_audio) as validate:
            code, text = self.cli(Transport(page("A", "A")))
            self.assertEqual(code, 0)
            self.assertIn("occurrences=2 videos=1", text)
            self.assertEqual(validate.call_count, 1)
            self.assertEqual(validate.call_args.args[1], "one")

    def test_table_link_and_special_directories(self):
        from types import SimpleNamespace
        import stat
        original = Path.lstat
        for unsafe in (self.table, self.root):
            def fake(path):
                if path == unsafe:
                    return SimpleNamespace(st_mode=stat.S_IFDIR,
                                           st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
                return original(path)
            with patch.object(Path, "lstat", fake):
                code, text = self.cli(Transport(page("A")))
                self.assertEqual(code, 0)
                self.assertIn("table_invalid" if unsafe == self.table else "unsafe", text)

    def test_keyboard_interrupt_releases_lock_without_trace(self):
        def interrupt(*args):
            raise KeyboardInterrupt("private")

        try:
            self.assertEqual(self.cli(interrupt), (130, "interrupted\n"))
        except KeyboardInterrupt:
            self.fail("uncaught interrupt")
        self.assertEqual(self.cli(Transport(page("A")))[0], 0)


    def test_shared_selection_under_one_lock(self):
        params = sources.parameters(self.env)
        transport = Transport(page("A", "B", "C"))
        with sources.exclusive(self.state):
            batch = sources.select(params, "cycle", 1, sync.Tracking(), {}, transport)
            self.assertEqual(len(batch.positions), 3)
            self.assertEqual(len(transport.calls), 1)
            self.assertEqual(self.cli(Transport()), (1, "busy\n"))
        for data, reason in [(page("A"), "mass"), (page(), "empty"),
                             (page("A", total=2), "partial")]:
            result = sources.check(self.env, "later", 2, batch.tracking, {}, Transport(data))
            self.assertEqual(result.report.reason, reason)
            self.assertEqual(result.tracking.reference, batch.tracking.reference)
