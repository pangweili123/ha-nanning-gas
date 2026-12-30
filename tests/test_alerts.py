import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "nanning_gas"))
from alerts import decide


SHANGHAI = timezone(timedelta(hours=8))
BASE_READING = "2026-11-13 07:00:00"


def poll(when, balance, memory=None, *, meter=BASE_READING, topup=None, thresholds=(30, 20, 10, 5)):
    now = datetime.fromisoformat(when).replace(tzinfo=SHANGHAI)
    return decide(now, balance, meter, *(topup or (None, None)), memory or {}, thresholds)


class GasAlertsTest(unittest.TestCase):
    def test_regular_cadence_and_exact_thresholds(self):
        for balance, expected in [(30, []), (20, [9]), (19.99, [9, 19]), (10, [9, 19]), (5, [9, 12, 19])]:
            with self.subTest(balance=balance):
                sent = []
                state = {}
                for hour, minute in [(8, 59), (9, 0), (12, 0), (19, 0), (20, 59), (21, 0)]:
                    state, action = poll(f"2026-11-13 {hour:02}:{minute:02}:00", balance, state)
                    if action:
                        self.assertEqual(action["kind"], "low")
                        sent.append(hour)
                self.assertEqual(sent, expected)

    def test_late_recovery_covers_only_latest_due_slot_and_reset_is_daily(self):
        state, action = poll("2026-11-13 19:15:00", 6)
        self.assertEqual(action["kind"], "low")
        restarted = json.loads(json.dumps(state))
        for when in ["2026-11-13 19:15:00", "2026-11-13 20:59:00", "2026-11-14 08:59:00"]:
            restarted, action = poll(when, 6, restarted)
            self.assertIsNone(action)
        _, action = poll("2026-11-14 09:00:00", 6, restarted)
        self.assertEqual(action["kind"], "low")

    def test_regular_catchup_respects_cooldown_across_restart(self):
        state, action = poll("2026-11-13 11:55:00", 6)
        self.assertEqual(action["kind"], "low")
        state = json.loads(json.dumps(state))
        state, action = poll("2026-11-13 12:24:59", 6, state)
        self.assertIsNone(action)
        _, action = poll("2026-11-13 12:25:00", 6, state)
        self.assertEqual(action["kind"], "low")

    def test_critical_crossing_can_add_one_notice_to_three_slots(self):
        state, action = poll("2026-11-13 08:01:00", 4.99)
        self.assertEqual(action["kind"], "urgent")
        self.assertIn("4.99元", action["text"])
        for hour in (9, 12, 19):
            state, action = poll(f"2026-11-13 {hour:02}:00:00", 4.99, state)
            self.assertEqual(action["kind"], "low")
        state, action = poll("2026-11-13 19:40:00", 5, state, meter="2026-11-13 19:40:00")
        self.assertIsNone(action)
        _, action = poll("2026-11-13 19:50:00", 4, state, meter="2026-11-13 19:50:00")
        self.assertIsNone(action)

    def test_critical_escalation_uses_short_cooldown_and_covers_due_slot(self):
        state, action = poll("2026-11-13 11:58:00", 8)
        self.assertEqual(action["kind"], "low")
        meter = "2026-11-13 12:00:00"
        state, action = poll("2026-11-13 12:00:00", 4, state, meter=meter)
        self.assertIsNone(action)
        state, action = poll("2026-11-13 12:03:00", 4, state, meter=meter)
        self.assertEqual(action["kind"], "urgent")
        _, action = poll("2026-11-13 12:35:00", 4, state, meter=meter)
        self.assertIsNone(action)

    def test_quiet_defers_critical_until_morning(self):
        state, action = poll("2026-11-13 21:00:00", 4)
        self.assertIsNone(action)
        state, action = poll("2026-11-14 07:59:59", 4, json.loads(json.dumps(state)))
        self.assertIsNone(action)
        _, action = poll("2026-11-14 08:00:00", 4, state)
        self.assertEqual(action["kind"], "urgent")

    def test_overnight_topup_announced_once_even_when_event_is_no_longer_supplied(self):
        state, action = poll("2026-11-13 20:40:00", 40)
        self.assertIsNone(action)
        meter = "2026-11-13 23:36:00"
        state, action = poll(meter, 60, state, meter=meter, topup=(21.25, meter))
        self.assertIsNone(action)
        saved = json.loads(json.dumps(state))
        state, action = poll("2026-11-14 08:00:00", 60, saved, meter=meter)
        self.assertEqual(action["kind"], "topup")
        self.assertIn("估计增加了21.25元", action["text"])
        self.assertIn("pending_topup", saved)
        for when in ["2026-11-14 08:00:00", "2026-11-14 09:00:00"]:
            state, action = poll(when, 60, state, meter=meter, topup=(21.25, meter))
            self.assertIsNone(action)

    def test_first_observation_old_event_and_expired_pending_event_are_silent(self):
        first = "2026-11-12 07:00:00"
        state, action = poll("2026-11-12 08:00:00", 40, meter=first, topup=(12, first))
        self.assertIsNone(action)
        state, action = poll("2026-11-13 09:00:00", 40, state, topup=(12, "2026-11-12 08:00:00"))
        self.assertIsNone(action)
        meter = "2026-11-13 21:00:00"
        state, action = poll(meter, 50, state, meter=meter, topup=(10, meter))
        self.assertIsNone(action)
        state, action = poll("2026-11-15 08:00:00", 50, state, meter=meter)
        self.assertIsNone(action)
        self.assertNotIn("pending_topup", state)

    def test_topup_takes_precedence_over_regular_notice(self):
        state, _ = poll("2026-11-13 08:20:00", 12)
        meter = "2026-11-13 09:00:00"
        state, action = poll(meter, 18, state, meter=meter, topup=(6, meter))
        self.assertEqual(action["kind"], "topup")
        state, action = poll("2026-11-13 09:00:00", 18, state, meter=meter)
        self.assertIsNone(action)
        _, action = poll("2026-11-13 09:30:00", 18, state, meter=meter)
        self.assertEqual(action["kind"], "low")

    def test_custom_thresholds_are_applied(self):
        _, action = poll("2026-11-13 08:30:00", 11, thresholds=(60, 40, 20, 12))
        self.assertEqual(action["kind"], "urgent")


if __name__ == "__main__":
    unittest.main()
