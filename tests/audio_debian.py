"""Intégration serveur hors réseau avec des signaux non musicaux."""
import subprocess
import unittest


def signal(path, *args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
                    "sine=frequency=440:duration=1", *args, str(path)],
                   check=True, capture_output=True, timeout=30)


class Tools(unittest.TestCase):
    def test_versions(self):
        for tool in ("ffmpeg", "ffprobe"):
            result = subprocess.run([tool, "-version"], check=True, capture_output=True,
                                    timeout=10)
            self.assertIn(b"version", result.stdout)


from music_sync import audio, publication
from distribution_fixtures import Installation
from test_publication import Library
from test_playlist import Transport, page


class RealAudio(Library):
    def test_batch(self):
        a, b, c = [self.root / name for name in ("a.wav", "b.wav", "c.wav")]
        signal(a, "-c:a", "aac", "-f", "ipod")
        signal(b)
        c.write_bytes(b"corrupt")
        before = [publication.digest(p) for p in (a, b, c)]
        transport = Transport(page("clip_C", "clip_A", "clip_B"))
        self.assertEqual(audio.main(self.env, [], transport), 1)
        files = list(self.library.glob("*.m4a"))
        self.assertEqual(len(files), 2)
        self.assertTrue(any(audio.packets(f) == audio.packets(a) for f in files))
        for path in files:
            meta = audio.probe(path)
            self.assertEqual(len(meta["streams"]), 1)
            self.assertTrue(audio.compatible(meta["streams"][0]))
            audio.decode(path)
        self.assertEqual([publication.digest(p) for p in (a, b, c)], before)

    def test_formats(self):
        for codec in ("flac", "libmp3lame", "pcm_s16le"):
            name = {"flac": "in.flac", "libmp3lame": "in.mp3", "pcm_s16le": "in.wav"}[codec]
            source = self.root / name
            signal(source, "-c:a", codec)
            target = self.stage / "test.part"
            target.touch()
            audio.convert(source, target, audio.inspect_audio(source), {"title": "Signal"})
            self.assertTrue(audio.compatible(audio.probe(target)["streams"][0]))


    def test_tags_and_homonyms(self):
        for name in ("a.wav", "b.wav"):
            signal(self.root / name, "-c:a", "aac", "-metadata", "comment=private-key",
                   "-metadata", "artist=Artiste", "-metadata", "album=Album",
                   "-metadata", "title=Aube (Live) [Official Video]", "-f", "ipod")
        self.assertEqual(audio.main(self.env, [], Transport(page("clip_A", "clip_B", "clip_A"))), 0)
        files = list(self.library.glob("*.m4a"))
        self.assertEqual(len(files), 2)
        for path in files:
            meta = audio.probe(path)
            tags = meta["format"]["tags"]
            self.assertEqual((tags["title"], tags["artist"], tags["album"]),
                             ("Aube (Live)", "Artiste", "Album"))
            self.assertNotIn("private-key", str(meta) + path.name)
            self.assertEqual(len(meta["streams"]), 1)
            self.assertEqual(audio.packets(path), audio.packets(self.root / "a.wav"))


    def test_real_replace(self):
        from unittest.mock import patch
        source = self.root / "a.wav"
        signal(source)
        def run(*args):
            return audio.main(self.env, list(args), Transport(page("clip_A")))

        with patch.object(audio, "convert", wraps=audio.convert) as convert:
            self.assertEqual(run(), 0)
            self.assertEqual(run(), 0)
            with self.registry() as store:
                copy = store.copies[self.video]
            path = self.library / copy.filename
            self.assertEqual(audio.probe(path)["format"]["tags"]["title"], "same")
            source.unlink()
            signal(source, "-metadata", "title=Changed (Remix)")
            self.assertEqual(run(), 0)
            self.assertEqual(convert.call_count, 1)
            args = ("--replace", copy.alias, "1")
            self.assertEqual(run(*args), 0)
            self.assertEqual(run(*args), 1)
            self.assertEqual(convert.call_count, 2)
            self.assertEqual(audio.probe(path)["format"]["tags"]["title"], "Changed (Remix)")
            self.assertFalse(list(self.stage.iterdir()))


    def test_local_uri_does_not_reach_library(self):
        source = self.root / "a.wav"
        signal(source, "-metadata", "title=file:/private/fixture-title-004",
               "-metadata", "artist=file:fixture-artist-004")
        before = audio.probe(source)["format"]["tags"]
        self.assertEqual(before["title"], "file:/private/fixture-title-004")
        self.assertEqual(before["artist"], "file:fixture-artist-004")
        self.assertEqual(audio.main(self.env, [], Transport(page("clip_A"))), 0)
        path = next(self.library.iterdir())
        result = audio.probe(path)
        self.assertEqual(result["format"]["tags"]["title"], "same")
        self.assertNotIn("artist", result["format"]["tags"])
        for marker in ("fixture-title-004", "fixture-artist-004"):
            self.assertNotIn(marker, str(result) + path.name)



class Distribution(Installation):
    def test_share_rights(self):
        self.assertEqual(self.command("init"), 0)
        (self.library / ".stfolder").mkdir()
        self.library.chmod(0o777)
        self.assertEqual(self.command("check-share"), 2)
        self.library.chmod(0o700)
        self.assertEqual(self.command("check-share"), 0)

    def test_debian_cycle(self):
        signal(self.root / "a.wav", "-c:a", "pcm_s16le")
        self.assertEqual(self.command("preview", "--initial"), 0)
        self.assertEqual(self.command("init"), 0)
        self.assertEqual(self.command("once"), 0)
        path, = self.library.glob("*.m4a")
        original = path.stat()
        (self.library / ".stfolder").mkdir()
        self.assertEqual(self.command("check-share"), 0)
        self.assertEqual(self.command("once"), 0)
        self.assertEqual(path.stat().st_ino, original.st_ino)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
