from dataclasses import replace
import unittest

from music_sync.sync import Approval, Inventory, Reading, Session
from test_sync import reading


class SafeguardTests(unittest.TestCase):
    def setUp(self):
        self.session = Session()
        self.inventory = Inventory(copies=dict.fromkeys("ABCDE", "managed"))
        self.session.step(reading("ABCDE"), self.inventory)

    def test_thresholds(self):
        for lost, size, blocked in [(4, 25, False), (5, 26, False), (2, 4, False),
                                    (4, 20, False), (3, 5, True), (5, 25, True),
                                    (5, 10, True), (4, 5, True), (8, 10, True),
                                    (20, 100, True)]:
            keys = [str(i) for i in range(size)]
            session = Session()
            session.step(reading(keys), Inventory())
            for at in (0, 1800, 3600):
                result = session.step(reading(keys[lost:], at, str(at)), Inventory())
                self.assertEqual(result.reason, "mass" if blocked else "ok")
                if blocked:
                    self.assertEqual(session.tracking.reference, set(keys))

    def test_empty(self):
        session = Session()
        session.step(reading(""), self.inventory)
        self.assertIsNone(session.tracking.playlist_id)
        self.assertIsNone(session.tracking.challenge)
        report = self.session.step(reading("", cycle="empty"), self.inventory)
        self.assertEqual(report.reason, "empty")
        approval = Approval("P", set("ABCDE"), "empty")
        result = self.session.step(reading("", 1800, "again"), self.inventory, approval=approval)
        self.assertEqual(list(result.decisions.values()), ["propose_removal"] * 5)

    def test_approval_scope(self):
        report = self.session.step(reading("EAXYZ", cycle="loss"), self.inventory)
        self.assertEqual(report.losses, ("B", "C", "D"))
        self.assertEqual(self.session.tracking.reference, set("ABCDE"))
        for index, wrong in enumerate(({"playlist_id": "Q"}, {"losses": {"C"}}, {"cycle_id": "old"})):
            invalid = replace(self.session.tracking.challenge, **wrong)
            report = self.session.step(reading("EA", 1800, str(index)), self.inventory, approval=invalid)
            self.assertEqual(report.reason, "mass")
        approval = self.session.tracking.challenge
        changed = self.session.step(reading("E", 3600, "changed"), self.inventory, approval=approval)
        self.assertEqual(changed.reason, "mass")
        self.assertEqual(changed.losses, tuple("ABCD"))

    def test_expiry_and_protection(self):
        self.session.step(reading("E", cycle="loss"), self.inventory)
        approval = Approval("P", set("ABCD"), "loss")
        early = self.session.step(reading("E", 60, "early"), self.inventory, approval=approval)
        self.assertEqual(early.reason, "mass")
        repeated = self.session.step(reading("E", 1800, "later"), self.inventory, approval=approval)
        self.assertEqual(repeated.reason, "mass")
        inventory = Inventory(copies={"A": "protected", "B": "managed"})
        valid = self.session.tracking.challenge
        report = self.session.step(reading("E", 3600, "valid"), inventory, approval=valid)
        self.assertEqual(report.decisions["A"], "keep")
        self.assertEqual(report.decisions["B"], "propose_removal")
        self.assertEqual(report.decisions["C"], "keep")
        replay = self.session.step(reading("E", 5400, "next"), inventory, approval=valid)
        self.assertNotIn("propose_removal", replay.decisions.values())

    def test_invalidated(self):
        self.session.step(reading("E", cycle="loss"), self.inventory)
        old = self.session.tracking.challenge
        self.session.step(Reading("error", "P", 1, "partial", None, ()), self.inventory)
        self.assertIsNone(self.session.tracking.challenge)
        for t in (1800, 3600):
            report = self.session.step(reading("E", t, str(t)), self.inventory, approval=old)
            self.assertEqual(report.reason, "mass")
        report = self.session.step(reading("E", 4000, "change", "Q"), self.inventory,
                                   approval=self.session.tracking.challenge)
        self.assertEqual(report.reason, "playlist_changed")
        self.assertFalse(report.losses or report.decisions)
        self.assertIsNone(self.session.tracking.challenge)
        self.assertEqual(self.session.tracking.playlist_id, "P")
        report = self.session.step(reading("ABCD", 6000, "back"), self.inventory)
        self.assertEqual(report.decisions["E"], "wait_absence")

    def test_approval_is_a_snapshot(self):
        self.session.step(reading("E", 0, "loss"), self.inventory)
        presented = self.session.tracking.challenge
        with self.assertRaises(AttributeError):
            presented.losses.remove("D")
        selected = set("ABCD")
        approval = Approval("P", selected, "loss")
        selected.remove("D")
        self.assertEqual(approval.losses, set("ABCD"))
        result = self.session.step(reading("DE", 1800, "changed"), self.inventory,
                                   approval=approval)
        self.assertEqual(result.reason, "mass")
        self.assertEqual(result.losses, tuple("ABC"))
        self.assertNotIn("propose_removal", result.decisions.values())
