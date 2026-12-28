import copy
import unittest

from music_sync.sync import Entry, Inventory, Reading, Tracking, evaluate


def reading(ids, at=0, cycle="first", playlist="P"):
    return Reading(cycle, playlist, at, "complete", len(ids), tuple(Entry(i) for i in ids))


class ComparisonTests(unittest.TestCase):
    def test_identity(self):
        first = Reading("one", "P", 0, "complete", 3,
                        (Entry("A", "Same"), Entry("A"), Entry("B", "Same")))
        inventory = Inventory({"A", "B"})
        original = copy.deepcopy((first, inventory))
        report, state = evaluate(Tracking(), first, inventory)
        self.assertEqual(report.decisions, {"A": "add", "B": "add"})
        self.assertEqual(state.counts, {"A": 2, "B": 1})
        self.assertEqual((first, inventory), original)
        second = Reading("two", "P", 1, "complete", 2,
                         (Entry("B"), Entry("A", "Renamed", False)))
        copies = Inventory(copies={"A": "managed", "B": "managed"})
        report, after = evaluate(state, second, copies)
        self.assertEqual(report.decisions, {"A": "keep", "B": "keep"})
        self.assertEqual(after.reference, {"A", "B"})
        self.assertEqual(state.counts["A"], 2)

    def test_sources(self):
        report, state = evaluate(Tracking(), reading("ABC"), Inventory({"A", "B"}))
        self.assertEqual(report.decisions, {"A": "add", "B": "add", "C": "wait_source"})
        copies = {"A": "managed", "B": "managed"}
        report, _ = evaluate(state, reading("CAB", 1, "two"), Inventory({"C"}, copies))
        self.assertEqual(report.decisions, {"A": "keep", "B": "keep", "C": "add"})

    def test_readd_and_protection(self):
        for sources, expected in [({"A"}, "add"), (set(), "wait_source")]:
            inventory = Inventory(copies={"A": "managed"})
            _, state = evaluate(Tracking(), reading("ABC"), inventory)
            _, state = evaluate(state, reading("BC"), inventory)
            report, state = evaluate(state, reading("BC", 1800), inventory)
            self.assertEqual(report.decisions["A"], "propose_removal")
            report, state = evaluate(state, reading("ABC", 1801), Inventory(sources))
            self.assertEqual(report.decisions["A"], expected)
            self.assertFalse(state.proposed)
        for copies in ({}, {"A": "protected"}):
            inventory = Inventory({"A"}, copies)
            _, state = evaluate(Tracking(), reading("ABC"), inventory)
            _, state = evaluate(state, reading("BC"), inventory)
            report, _ = evaluate(state, reading("BC", 1800), inventory)
            self.assertEqual(report.decisions["A"], "keep")

    def test_unreliable(self):
        keys = [str(i) for i in range(51)]
        for bad in (Reading("bad", "P", 1, "partial", None, (Entry("0"),)),
                    Reading("bad", "P", 1, "unavailable", None, ()),
                    Reading("bad", "P", 1, "complete", 51, (Entry("0"),)),
                    reading([""], 1), reading(["private/token"], 1)):
            _, state = evaluate(Tracking(), reading(keys), Inventory())
            _, state = evaluate(state, reading(keys[1:]), Inventory())
            report, after = evaluate(state, bad, Inventory())
            self.assertFalse(report.decisions or after.absences)
            self.assertEqual(after.reference, set(keys))
            self.assertEqual(after.counts, state.counts)
