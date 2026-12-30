from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from music_sync import publication, sources
from music_sync.playlist import key


class Library(unittest.TestCase):
    initialize = True

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root, self.state, self.library, self.stage = [
            base / name for name in ("in", "state", "out", "work")]
        for folder in (self.root, self.state, self.library, self.stage):
            folder.mkdir()
        (self.state / "sources.lock").write_bytes(b"0")
        self.table = base / "map.csv"
        self.table.write_text("video_id,relative_path\nclip_A,a.wav\nclip_B,b.wav\nclip_C,c.wav\n")
        self.env = dict(MUSIC_SYNC_STATE_DIR=str(self.state),
                        MUSIC_SYNC_SOURCE_DIR=str(self.root),
                        MUSIC_SYNC_MAPPING_FILE=str(self.table),
                        MUSIC_SYNC_LIBRARY_DIR=str(self.library),
                        MUSIC_SYNC_STAGING_DIR=str(self.stage),
                        MUSIC_SYNC_API_KEY="private-key", MUSIC_SYNC_PLAYLIST_ID="P_1")
        self.video = key("clip_A")
        if self.initialize:
            with publication.registry(self.env, sources.parameters(self.env), mode="init"):
                pass

    def registry(self):
        return publication.registry(self.env, sources.parameters(self.env))


class Safety(Library):
    initialize = False

    def test_directories(self):
        for path in (self.root, self.state, self.stage, self.root.parent):
            self.env["MUSIC_SYNC_LIBRARY_DIR"] = str(path)
            with self.assertRaises(ValueError), self.registry():
                self.fail()

    def test_devices_and_links(self):
        with patch.object(publication, "same_device", return_value=False):
            with self.assertRaises(ValueError), self.registry():
                self.fail()
        with patch.object(sources, "is_link", return_value=True):
            with self.assertRaises(ValueError), self.registry():
                self.fail()

    def test_unknown_library_and_state(self):
        foreign = self.library / "file"
        foreign.touch()
        with self.assertRaises(publication.RegistryError), publication.registry(
                self.env, sources.parameters(self.env), mode="init"):
            self.fail()
        self.assertEqual(foreign.read_bytes(), b"")
        foreign.unlink()
        db = self.state / "audio.sqlite3"
        db.write_bytes(b"other")
        with self.assertRaises(publication.RegistryError), self.registry():
            self.fail()
        self.assertEqual(db.read_bytes(), b"other")


class Publish(Library):
    def setUp(self):
        super().setUp()
        with self.registry() as store:
            from music_sync import sync
            store.save_tracking(sync.Tracking(playlist_id=key("P_1", "p")))

    def publish(self, store, data=b"first"):
        return store.publish(self.video, "Title", publication.checksum("input", data.hex()),
                             lambda path: path.write_bytes(data))

    def test_create_and_collision(self):
        with self.registry() as store:
            self.publish(store)
            path = next(self.library.iterdir())
            self.assertEqual(path.read_bytes(), b"first")
            self.assertEqual(store.inventory(), {self.video: "managed"})
            path.rename(self.root / "other")
            path.write_bytes(b"first")
            self.assertEqual(store.inventory(), {self.video: "protected"})

    def test_late_collision(self):
        def collision(src, dst):
            dst.write_bytes(b"foreign")
            raise FileExistsError

        with self.registry() as store, patch("os.link", collision):
            with self.assertRaises(publication.Collision):
                self.publish(store)
        self.assertEqual(next(self.library.iterdir()).read_bytes(), b"foreign")

    def test_resume_link(self):
        import os
        link = os.link

        def stop(src, dst):
            link(src, dst)
            raise KeyboardInterrupt

        with self.registry() as store, patch("os.link", stop):
            with self.assertRaises(KeyboardInterrupt):
                self.publish(store)
        with self.registry() as store:
            self.assertEqual(store.inventory(), {self.video: "managed"})
            self.assertEqual(store.copies[self.video].revision, 1)
        self.assertFalse(list(self.stage.iterdir()))

    def test_failed_preparation_and_orphan(self):
        with self.registry() as store:
            with self.assertRaises(OSError):
                store.publish(self.video, "Title", "input",
                              lambda path: (_ for _ in ()).throw(OSError()))
        self.assertFalse(list(self.library.iterdir()))
        self.assertFalse(list(self.stage.iterdir()))
        (self.stage / "foreign").touch()
        with self.assertRaises(publication.RegistryError), self.registry():
            self.fail()
        self.assertTrue((self.stage / "foreign").exists())


    def test_replace_interruption(self):
        import os
        with self.registry() as store:
            self.publish(store)
            copy = store.copies[self.video]
        target = self.library / copy.filename
        replace = os.replace
        for after in (False, True):
            def stop(src, dst):
                if after:
                    replace(src, dst)
                raise KeyboardInterrupt

            with self.registry() as store, patch("os.replace", stop):
                with self.assertRaises(KeyboardInterrupt):
                    store.publish(self.video, "Title", "new", lambda p: p.write_bytes(b"second"),
                                  (copy.alias, 1))
            with self.registry() as store:
                self.assertEqual(store.copies[self.video].revision, 2 if after else 1)
                self.assertEqual(target.read_bytes(), b"second" if after else b"first")
                self.assertFalse(list(self.stage.iterdir()))

    def test_space_and_external_change(self):
        with self.registry() as store:
            self.publish(store)
            copy = store.copies[self.video]
            target = self.library / copy.filename
            with patch("os.replace", side_effect=OSError(28, "space")):
                with self.assertRaises(OSError):
                    store.publish(self.video, "Title", "new", lambda p: p.write_bytes(b"new"),
                                  (copy.alias, 1))
            self.assertEqual(target.read_bytes(), b"first")
            self.assertIsNone(store.pending)
            target.write_bytes(b"foreign")
            with self.assertRaises(publication.Collision):
                store.publish(self.video, "Title", "new", lambda p: p.write_bytes(b"new"),
                              (copy.alias, 1))
            self.assertEqual(target.read_bytes(), b"foreign")

    def test_identical_and_replay(self):
        with self.registry() as store:
            self.publish(store)
            copy = store.copies[self.video]
            args = (self.video, "Title", copy.inputs, lambda p: self.fail())
            self.assertEqual(store.publish(*args, (copy.alias, 1)), "identical")
            with self.assertRaises(publication.Collision):
                store.publish(*args, (copy.alias, 1))
            self.assertEqual(store.publish(self.video, "Title", "other",
                                           lambda p: p.write_bytes(b"first"),
                                           (copy.alias, 2)), "identical")
            self.assertEqual(store.copies[self.video].revision, 3)
            self.assertEqual(store.copies[self.video].file_id, copy.file_id)
            (self.library / copy.filename).unlink()
            self.publish(store)
            self.assertEqual(store.copies[self.video].revision, 4)

    def test_identical_commit_boundary(self):
        for changed in (False, True):
            for after in (False, True):
                with self.registry() as store:
                    if not store.copies:
                        self.publish(store)
                    copy = store.copies[self.video]
                    finish = store.finish
                    def stop(*args):
                        if after:
                            finish(*args)
                        raise KeyboardInterrupt
                    with patch.object(store, "finish", stop), self.assertRaises(KeyboardInterrupt):
                        store.publish(self.video, "Title", "other" if changed else copy.inputs,
                                      lambda p: p.write_bytes(b"first"), (copy.alias, copy.revision))
                with self.registry() as store:
                    self.assertEqual(store.copies[self.video].revision, copy.revision + int(after))
                    self.assertFalse(list(self.stage.iterdir()))


    def test_changed_temporary_is_never_published(self):
        from music_sync import publication
        original = publication.save

        def change_after_validation(db, name, value):
            original(db, name, value)
            if name == "pending" and value["digest"]:
                (self.stage / value["name"]).write_bytes(b"changed")

        with self.registry() as store, patch.object(publication, "save", change_after_validation):
            with self.assertRaises(publication.RegistryError):
                self.publish(store)
        self.assertFalse(list(self.library.iterdir()))
        self.assertEqual(next(self.stage.iterdir()).read_bytes(), b"changed")

    def test_wrong_device_or_pending_link_protected(self):
        with self.registry() as store:
            with self.assertRaises(KeyboardInterrupt):
                store.publish(self.video, "Title", "input",
                              lambda path: (_ for _ in ()).throw(KeyboardInterrupt()))
        temp = next(self.stage.iterdir())
        (self.root / "other").hardlink_to(temp)
        with self.assertRaises(publication.RegistryError), self.registry():
            self.fail()
        self.assertTrue(temp.exists())


    def test_foreign_journal_preserved(self):
        journal = self.state / "audio.sqlite3-journal"
        for content in (b"foreign", bytes(1024)):
            journal.write_bytes(content)
            with self.assertRaises(publication.RegistryError), self.registry():
                self.fail()
            self.assertEqual(journal.read_bytes(), content)

    def test_transaction_interrupted(self):
        import subprocess
        import sys
        script = """
import os, sqlite3, sys
db = sqlite3.connect(sys.argv[1])
db.execute('PRAGMA cache_size=1')
db.execute("UPDATE records SET value=zeroblob(100000) WHERE name='tracking'")
os._exit(7)
"""
        result = subprocess.run([sys.executable, "-B", "-c", script,
                                 str(self.state / "audio.sqlite3")],
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 7)
        self.assertTrue((self.state / "audio.sqlite3-journal").is_file())
        with self.registry() as store:
            self.assertEqual(store.tracking.playlist_id, key("P_1", "p"))

    def test_changed_folders_preserve_pending(self):
        with self.registry() as store, patch("os.link", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.publish(store)
        temp = next(self.stage.iterdir())
        for variable in ("MUSIC_SYNC_STAGING_DIR", "MUSIC_SYNC_LIBRARY_DIR"):
            other = self.root.parent / variable
            other.mkdir()
            with patch.dict(self.env, {variable: str(other)}):
                with self.assertRaises(publication.RegistryError), self.registry():
                    self.fail()
            self.assertEqual(temp.read_bytes(), b"first")
        with self.registry() as store:
            self.assertIsNone(store.pending)
        self.assertFalse(temp.exists())
