from contextlib import redirect_stderr, redirect_stdout
import io
import subprocess
from unittest.mock import patch

from music_sync import audio, publication
from test_playlist import Transport, page
from test_publication import Library


class Audio(Library):
    def cli(self, *args, data=None):
        out = io.StringIO()
        transport = Transport(data if data is not None else page("clip_A"))
        with redirect_stdout(out), redirect_stderr(out):
            code = audio.main(self.env, list(args), transport)
        text = out.getvalue()
        for value in ("private-key", str(self.root), "clip_A", self.video, "Traceback"):
            self.assertNotIn(value, text)
        return code, text

    def test_tools(self):
        with patch("shutil.which", return_value=None):
            self.assertEqual(self.cli(), (2, "tool_missing\n"))
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("private-key", 1)) as run:
            with self.assertRaisesRegex(audio.MediaError, "timeout"):
                audio.probe(self.root / "private-key")
            args, kw = run.call_args
            self.assertIn("-protocol_whitelist", args[0])
            self.assertIn("-format_whitelist", args[0])
            self.assertNotIn("MUSIC_SYNC_API_KEY", kw["env"])
            self.assertFalse(kw.get("shell"))
            self.assertEqual(kw["timeout"], 30)

    def test_bad_media(self):
        for data in ({}, {"streams": []}, {"streams": [{"codec_type": "video"}]},
                     {"streams": [{"codec_type": "audio", "codec_name": "aac"}],
                      "format": {"format_name": "hls"}}):
            with patch.object(audio, "probe", return_value=data):
                with self.assertRaises(audio.MediaError):
                    audio.inspect_audio(self.root / "private-key")

    def test_failure_is_private(self):
        (self.root / "a.wav").touch()
        with patch("shutil.which", return_value="tool"), patch.object(
                audio, "inspect_audio", side_effect=KeyboardInterrupt("private-key")):
            self.assertEqual(self.cli(), (130, "interrupted\n"))
        with patch("shutil.which", return_value="tool"), patch.object(
                audio, "inspect_audio", side_effect=audio.MediaError("decode")):
            code, text = self.cli()
            self.assertEqual(code, 1)
            self.assertIn("reason=decode", text)
        self.assertFalse(list(self.library.iterdir()))

    def test_blocked_and_save_failure(self):
        with patch("shutil.which", return_value="tool"), patch.object(audio, "convert") as convert:
            self.assertEqual(self.cli(data=page("clip_A", "clip_B", "clip_C"))[0], 0)
            for data in (page("clip_A"), page(), page("clip_A", total=2)):
                self.assertEqual(self.cli(data=data)[0], 1)
            with self.registry() as store:
                self.assertEqual(len(store.tracking.reference), 3)
            with patch.object(publication.Registry, "save_tracking", side_effect=publication.RegistryError):
                self.assertEqual(self.cli(), (2, "registry\n"))
            convert.assert_not_called()


    def test_metadata(self):
        private = {"clip_A", "v-616263", "private-key"}
        stream = {"tags": {"title": "Deleted video", "artist": "https://private",
                           "album": "clip_A", "comment": "private-key"}}
        fmt = {"tags": {"title": " Aube (Live) [Official Video] ", "artist": "E\u0301te\u0301"}}
        titles = ["Private video", "Aube (Remix) (Official Audio)"]
        self.assertEqual(audio.metadata((stream, fmt), titles, private),
                         {"title": "Aube (Live)", "artist": "Été"})
        self.assertEqual(audio.metadata((stream, {}), titles, private), {"title": "Aube (Remix)"})
        for rejected in ("[Official Video]", "private-key", "v-616263", "/dir/track",
                         "C:\\folder", "https://example.org", "cli\x00p_A"):
            self.assertEqual(audio.metadata((stream, {}), [rejected], private),
                             {"title": "Sans titre"})

    def test_names(self):
        alias = "a" * 32
        for title in ("NUL", "a:b/c*?...", "🎶" * 200, "CON.txt", ".."):
            name = publication.filename(title, alias)
            self.assertLessEqual(len(name.encode("utf-16-le")), 300)
            self.assertTrue(name.endswith(f" - {alias}.m4a"))
            self.assertNotRegex(name, r'[/\\:*?"<>|]')
            self.assertFalse(name.startswith(("NUL", "CON.")))


    def test_replace_only_target(self):
        source = self.root / "a.wav"
        source.write_bytes(b"a")
        with patch("shutil.which", return_value="tool"), patch.object(
                audio, "inspect_audio", return_value=({}, {})), patch.object(
                audio, "convert", side_effect=lambda src, dst, *_: dst.write_bytes(src.read_bytes())) as convert:
            with audio.sources.exclusive(self.state):
                self.assertEqual(self.cli(), (1, "busy\n"))
            self.assertEqual(self.cli()[0], 0)
            with self.registry() as store:
                copy = store.copies[self.video]
            args = ("--replace", copy.alias, "1")
            source.write_bytes(b"b")
            self.assertIn("current", self.cli()[1])
            self.assertEqual(convert.call_count, 1)
            (self.root / "b.wav").touch()
            self.assertIn("replaced", self.cli(*args, data=page("clip_A", "clip_B"))[1])
            self.assertEqual(len(list(self.library.iterdir())), 1)
            self.assertIn("stale", self.cli(*args)[1])
            self.assertEqual(convert.call_count, 2)
            target = self.library / copy.filename
            self.assertEqual(target.read_bytes(), b"b")
            target.write_bytes(b"foreign")
            self.assertIn("protected", self.cli("--replace", copy.alias, "2")[1])
            self.assertEqual(target.read_bytes(), b"foreign")
            target.unlink()
            self.assertIn("created", self.cli()[1])
            self.assertEqual(convert.call_count, 3)

    def test_invalid_args(self):
        for args in (("--replace", "private-key", "1"), ("--replace",), ("other",)):
            self.assertEqual(self.cli(*args), (2, "configuration\n"))


    def test_unexpected_stream_tags(self):
        stream = {"codec_name": "aac", "profile": "LC", "channels": 1,
                  "sample_rate": "44100", "duration": "1.0", "tags": {"comment": "private-key"}}
        result = {"format": {"format_name": "mov,mp4", "tags": {"title": "Signal"}},
                  "streams": [stream]}
        with patch.object(audio, "probe", return_value=result), patch.object(
                audio, "tool", return_value=b"same"):
            with self.assertRaisesRegex(audio.MediaError, "validation"):
                audio.convert(self.root / "a", self.stage / "b", (stream, {}), {"title": "Signal"})

    def test_recheck_source(self):
        source = self.root / "a.wav"
        source.touch()
        def invalidate(*args):
            (self.root / "alias").hardlink_to(source)
            return {}, {}
        with patch("shutil.which", return_value="tool"), patch.object(
                audio, "inspect_audio", side_effect=invalidate), patch.object(audio, "convert") as convert:
            self.assertIn("unsafe", self.cli()[1])
            convert.assert_not_called()
        self.assertFalse(list(self.library.iterdir()))


    def test_private_paths_are_not_tags(self):
        for text in ("file:/private/song", "FILE:relative.mp3", "Track (/home/test/file)",
                     "see ../folder/title", "file:\x00/private"):
            tags = audio.metadata(({"tags": {"album": text, "artist": text}}, {}),
                                  [text, "Fallback"], set())
            self.assertEqual(tags, {"title": "Fallback"})

    def test_incoherent_probe_is_local(self):
        for name in ("a.wav", "b.wav"):
            (self.root / name).touch()
        bad = {"streams": [{"codec_type": "audio", "codec_name": "pcm_s16le",
                            "channels": 1, "duration": "1", "tags": ["private-key"]}],
               "format": {"format_name": "wav"}}
        good = {"streams": [dict(bad["streams"][0], tags={})], "format": bad["format"]}
        with patch("shutil.which", return_value="tool"), patch.object(
                audio, "probe", side_effect=[bad, good]), patch.object(
                audio, "convert", side_effect=lambda src, dst, *_: dst.write_bytes(b"valid")):
            code, text = self.cli(data=page("clip_A", "clip_B"))
            self.assertEqual(code, 1)
            self.assertIn("failed=1", text)
            self.assertIn("published=1", text)

    def test_outside_selection_replacement(self):
        for name in ("a.wav", "b.wav", "c.wav"):
            (self.root / name).touch()
        with patch("shutil.which", return_value="tool"), patch.object(
                audio, "inspect_audio", return_value=({}, {})), patch.object(
                audio, "convert", side_effect=lambda src, dst, *_: dst.write_bytes(b"valid")) as convert:
            self.assertEqual(self.cli(data=page("clip_A", "clip_B"))[0], 0)
            with self.registry() as store:
                before = store.copies.copy()
            convert.reset_mock()
            code, text = self.cli("--replace", before[self.video].alias, "1",
                                  data=page("clip_B", "clip_C"))
            self.assertEqual(code, 1)
            self.assertIn("not_selected", text)
            convert.assert_not_called()
            with self.registry() as store:
                self.assertEqual(store.copies, before)
                self.assertEqual(set(store.inventory().values()), {"managed"})
