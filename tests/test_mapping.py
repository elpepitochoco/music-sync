from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from music_sync import sources
from music_sync.playlist import key


class Mapping(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root = base / "audio"
        self.root.mkdir()
        self.table = base / "map.csv"
        self.a, self.b = key("A"), key("B")
        self.name = "Été, prise 1.flac"
        (self.root / self.name).touch()
        (self.root / "sub").mkdir()
        (self.root / "sub/B.m4a").touch()

    def resolve(self, rows, order=None):
        self.table.write_text("video_id,relative_path\n" + rows, encoding="utf-8")
        return sources.resolve(self.root, self.table, order or [self.a, self.b])

    def test_exact(self):
        rows = f'A,"{self.name}"\nB,sub/B.m4a\nC,other'
        expected = ({self.a: self.name, self.b: "sub/B.m4a"}, {})
        self.assertEqual(self.resolve(rows), expected)
        self.assertEqual(self.resolve(rows, [self.b, self.a]), expected)

    def test_global(self):
        for rows in ("A,sub/B.m4a\n,none", 'A,"abc', "bad id,none"):
            self.assertEqual(self.resolve(rows), ({}, {self.a: "table_invalid",
                                                      self.b: "table_invalid"}))
        for content in (b"other,header", b"\xff"):
            self.table.write_bytes(content)
            self.assertEqual(sources.resolve(self.root, self.table, [self.a]),
                             ({}, {self.a: "table_invalid"}))

    def test_isolated(self):
        for row, reason in [("", "unmapped"), ("A,none", "missing"),
                            ("A,none\nA,none", "ambiguous"),
                            ("A,x,y", "unsafe"), ("A,", "unsafe"),
                            ("A,sub/b.m4a", "unsafe"), ("A,sub", "unsafe")]:
            self.assertEqual(self.resolve("B,sub/B.m4a\n" + row),
                             ({self.b: "sub/B.m4a"}, {self.a: reason}))

    def test_unreadable(self):
        with patch.object(sources, "check_audio", side_effect=PermissionError()):
            self.assertEqual(self.resolve("A,none")[1][self.a], "unreadable")


    def test_wait_priorities(self):
        _, issues = self.resolve("A,../bad\nA,missing")
        report = {self.a: "wait_source", self.b: "keep"}
        positions = {self.a: 1, self.b: 2}
        self.assertEqual(sources.waits(positions, report, issues), {1: "ambiguous"})
        self.assertEqual(self.resolve("A,x\nA,x\n,none")[1][self.a], "table_invalid")


    def test_one_directory_listing_per_control(self):
        import os
        with patch("music_sync.sources.os.listdir", wraps=os.listdir) as listing:
            paths, issues = self.resolve(f'A,"{self.name}"\nB,"{self.name}"')
            self.assertEqual(len(paths), 2)
            self.assertEqual(issues, {})
            listing.assert_called_once_with(self.root)
