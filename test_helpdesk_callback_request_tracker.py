import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from datetime import datetime
from main import delay_minutes, load_requests, verdict, wait_minutes


def request(requested, called):
    fmt = "%Y-%m-%d %H:%M"
    return {"request_id": "CB-1", "user": "U", "phone": "+92",
            "requested": datetime.strptime(requested, fmt),
            "called": (datetime.strptime(called, fmt) if called else None),
            "agent": "a" if called else ""}


class TestHelpdeskCallbackRequestTracker(unittest.TestCase):
    AS_OF = datetime(2026, 11, 22, 12, 0)

    def test_on_time_at_30_minutes(self):
        self.assertEqual(verdict(request("2026-11-22 08:00",
                                        "2026-11-22 08:30"),
                                 self.AS_OF)[0], "ON TIME")

    def test_late_at_31_minutes(self):
        self.assertEqual(verdict(request("2026-11-22 08:00",
                                        "2026-11-22 08:31"),
                                 self.AS_OF)[0], "LATE")

    def test_overdue_pending_after_60_minutes(self):
        label, detail = verdict(request("2026-11-22 10:00", None),
                                self.AS_OF)
        self.assertEqual(label, "OVERDUE")
        self.assertIn("waiting 120 minutes", detail)

    def test_waiting_pending_within_60_minutes(self):
        label, detail = verdict(request("2026-11-22 11:30", None),
                                self.AS_OF)
        self.assertEqual(label, "WAITING")
        self.assertIn("waiting 30 minutes", detail)

    def test_waiting_at_exactly_60_minutes(self):
        self.assertEqual(verdict(request("2026-11-22 11:00", None),
                                 self.AS_OF)[0], "WAITING")

    def test_delay_minutes_counts_whole_minutes(self):
        self.assertEqual(delay_minutes(request("2026-11-22 09:05",
                                              "2026-11-22 09:50")), 45)

    def test_pending_delay_is_none(self):
        self.assertIsNone(delay_minutes(request("2026-11-22 10:00", None)))

    def test_wait_minutes_uses_reference_time(self):
        self.assertEqual(wait_minutes(request("2026-11-22 10:00", None),
                                      self.AS_OF), 120)

    def test_load_requests_reads_sample(self):
        requests, skipped = load_requests(
            os.path.join(os.path.dirname(__file__), "sample-callbacks.csv"))
        self.assertEqual(len(requests), 6)
        self.assertEqual(skipped, 0)
        pending = [r for r in requests if r["called"] is None]
        self.assertEqual(len(pending), 2)


if __name__ == "__main__":
    unittest.main()
