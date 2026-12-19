"""Synthetic safety cases: no account or agent work required."""
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "scripts" / "weekly_reset.py"
spec = importlib.util.spec_from_file_location("weekly_reset", path)
reset = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reset)
NOW = 1800000000

def window(hours, minutes=10080, used=30):
    return {"windowDurationMins": minutes, "resetsAt": NOW + int(hours * 3600), "usedPercent": used}

def payload(primary, ordinary=True, secondary=None, meter="codex"):
    return {"rateLimitsByLimitId": {meter: {"limitId": meter, "primary": primary, "secondary": secondary}},
            "ordinaryUsageAllowed": ordinary}

class ResetPolicyTests(unittest.TestCase):
    def test_weekly_meter_and_offer_policy(self):
        cases = [
            ("upper bound", payload(window(8)), "ok", True),
            ("lower bound", payload(window(6)), "ok", True),
            ("too early", payload(window(8.01)), "ok", False),
            ("too late", payload(window(5.99)), "ok", False),
            ("ordinary usage unavailable", payload(window(7), False), "ok", False),
            ("weekly exhausted", payload(window(7, used=100)), "ok", False),
            ("short limit", payload(window(7, 300)), "unavailable", None),
            ("stale reset", payload(window(-1)), "unavailable", None),
            ("secondary weekly", payload(window(7, 300), secondary=window(7)), "ok", True),
            ("conflicting weekly windows", payload(window(7), secondary=window(7.5)), "unavailable", None),
            ("other meter", payload(window(7), meter="other"), "unavailable", None),
            ("empty response", {}, "unavailable", None),
            ("malformed percentage", payload(window(7, used=float("nan"))), "unavailable", None),
        ]
        for name, data, state, offer in cases:
            with self.subTest(name=name):
                got = reset.interpret(data, NOW)
                self.assertEqual((got["status"], got.get("offer_window_open")), (state, offer))

if __name__ == "__main__":
    unittest.main()
