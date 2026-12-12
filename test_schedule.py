import io
import os
import time
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from unittest.mock import patch

import provider_balance as balance


HOUR = 3600
DAY = 24 * HOUR
WEEK = 7 * DAY


class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 1).timestamp()

    def test_local_day(self):
        reset = self.start + DAY
        for hour, expected in [(-1, 0), (0, 0), (4, .10), (8, .20), (12, .40),
                               (16, .60), (23.5, .975), (24, 1), (25, 1)]:
            with self.subTest(hour=hour):
                self.assertAlmostEqual(balance.schedule_fraction(reset, DAY, self.start + hour * HOUR), expected)

    def test_week_starting_at_2130(self):
        start = self.start + 21.5 * HOUR
        reset = start + WEEK
        for hour, days in [(24, .125), (32, .325), (45.5, 1), (69.5, 2), (189.5, 7)]:
            with self.subTest(hour=hour):
                self.assertAlmostEqual(balance.schedule_fraction(reset, WEEK, self.start + hour * HOUR), days / 7)

    def test_projection_uses_schedule_but_hours_are_real(self):
        w = {"pct": 8, "reset_at": self.start + WEEK}
        now = self.start + 12 * HOUR
        with patch.object(balance.time, "time", return_value=now):
            line = balance.today_target_line(w)
            self.assertIn("5.7%", line)
            self.assertIn("多用2.3%", line)
            self.assertIn("已过7%时间", balance.pace_line(w, WEEK))
            self.assertIn("预计到期用140%", balance.pace_line(w, WEEK))
            rate = balance.window_avg_rate(w, WEEK)
            self.assertAlmostEqual(rate["per_hour"], 8 / 12)
            self.assertAlmostEqual(rate["projected"], 140)
            self.assertAlmostEqual(rate["exhaust_h"], 108)
            self.assertIn("4d12h 后见底", balance.burn_advice(w, rate)[1])
            self.assertIn("≈4d12h", balance.rate_suffix([], "codex", "weekly", w))
        self.assertEqual(balance.sub_status({"codex": {"weekly": w}}, now)[0]["kind"], "hot")
        self.assertEqual(balance.claude_pet_mood({"weekly": w}, [], {}, now)[0], "caring")

    def test_short_window_and_display_guards(self):
        w = {"pct": 40, "reset_at": self.start + 10 * HOUR}
        self.assertEqual(balance.pace_projection(w, 5 * HOUR, self.start + 7 * HOUR), (.4, 100))
        self.assertEqual(balance.today_target_line({"pct": 10}), "")
        w = {"pct": 0, "reset_at": self.start + WEEK}
        with patch.object(balance.time, "time", return_value=self.start + HOUR):
            self.assertEqual(balance.today_target_line(w), "")
            self.assertIsNone(balance.pace_projection(w, WEEK))
        with patch.object(balance.time, "time", return_value=w["reset_at"]):
            self.assertIn("100.0%", balance.today_target_line(w))
            self.assertIsNone(balance.pace_projection(w, WEEK))

    def test_full_and_compact_views(self):
        w = {"pct": 20, "reset_at": self.start + WEEK}
        data = {"deepseek": {"error": "offline"}, "codex": {"weekly": w},
                "codex_remote": [{"label": "remote", "weekly": w}], "claude": {"weekly": w},
                "grok": {"main_weekly": w, "bot_weekly": w}, "gemini": {"weekly": w}}
        compact = io.StringIO()
        with patch.object(balance.time, "time", return_value=self.start + 36 * HOUR):
            full = balance.render_all(data["deepseek"], data["codex"], data["claude"], data["grok"],
                                      None, {}, codex_remote=data["codex_remote"], subscriptions=data)
            with redirect_stdout(compact):
                balance.render_compact(data, None, {})
        for view in (full, compact.getvalue()):
            self.assertEqual(view.count("进度应达"), 6)
            self.assertEqual(view.count("持平"), 6)
            self.assertIn("进度应达 20.0% ████" + "░" * 16, " ".join(view.split()))

    @unittest.skipUnless(hasattr(time, "tzset"), "requires local timezone switching")
    def test_daylight_saving(self):
        self.addCleanup(time.tzset)
        with patch.dict(os.environ, TZ="America/New_York"):
            time.tzset()
            for month, day, hours in [(3, 8, 23), (11, 1, 25)]:
                start = datetime(2026, month, day).timestamp()
                wake = datetime(2026, month, day, 8).timestamp()
                reset = start + hours * HOUR
                self.assertAlmostEqual(balance.schedule_fraction(reset, 6 * DAY + hours * HOUR, wake), 6.2 / 7)
                times = [start + h * HOUR for h in range(hours + 1)]
                positions = [balance._schedule_position(ts) for ts in times]
                self.assertTrue(all(a < b for a, b in zip(positions, positions[1:])))
                for pos, ts in zip(positions, times):
                    self.assertAlmostEqual(balance._schedule_timestamp(pos), ts, places=4)
