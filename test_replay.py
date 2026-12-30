import unittest
from replay import ROWS, TICKETS, window, ticket_candidates, rack, scan_counts, low_flags


class EvidenceTests(unittest.TestCase):
    def test_ticket(self):
        self.assertEqual(window(29), ("N11", "N10", "N09"))
        for locations, decision in [([], "INVALID"), ([29], "MATCH"),
                                    ([30], "EXCLUDE"), ([29, 30], "VERIFY")]:
            self.assertEqual(ticket_candidates("N09", locations), decision)

    def test_every_offset(self):
        for r in ROWS:
            for ticket in TICKETS:
                centers = [r-1, r, r+1]
                d = ticket_candidates(ticket, centers)
                for c in centers:
                    self.assertIn(d, ["VERIFY", "MATCH" if ticket in window(c) else "EXCLUDE"])

    def test_card_replay(self):
        self.assertEqual(rack(), (dict(possible=52, fetch=466, CHECK=29, DEFER=321,
                                       EXCLUDE=136, false_exclusion=0),
                                  dict(queries=306, possible=49, false_exclusion=15)))

    def test_threshold_and_wrap(self):
        self.assertEqual(sum(low_flags([0.5]*24)), 0)
        readings = [0.49]+[0.5]*23
        self.assertTrue(low_flags(readings)[23])
        self.assertEqual(scan_counts(readings), dict(queries=24, positive=3,
                                                     review=4, positive_review=2))

    def test_scan_fragment(self):
        # Fig. 4. Other channels are synthetic padding, not a full recorded scan.
        x = [1.0]*24
        x[13:19] = [.798, .787, .792, .390, .870, .835]
        self.assertEqual(low_flags(x)[14:17], (False, True, True))

    def test_bad_values(self):
        for x in ([0.1]*23, [float("nan")]*24, [-1.0]*24):
            with self.assertRaises(ValueError):
                low_flags(x)

    def test_reference_envelope(self):
        from replay import guarded, sensitivity
        self.assertEqual(guarded("N09", window(30), 0), "EXCLUDE")
        self.assertEqual(guarded("N09", window(30), 1), "DEFER")
        self.assertEqual(guarded("N09", ("?",)*3, 1), "DEFER")
        for d, r, excluded, deferred, wrong in [
            (0, 1, 121, 15, 0), (1, 0, 256, 0, 15),
            (1, 1, 227, 29, 0), (2, 1, 213, 28, 13), (2, 2, 189, 52, 0)]:
            x = sensitivity(d, r)
            self.assertEqual((x["EXCLUDE"], x["DEFER"], x["false_exclusion"]),
                             (excluded, deferred, wrong))
            self.assertEqual(x["CHECK"] + excluded + deferred, x["queries"])
