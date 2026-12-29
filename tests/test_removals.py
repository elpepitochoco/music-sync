import unittest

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
