import runpy
import unittest
from datetime import date
from pathlib import Path


MODULE = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/fetch_events.py"))


class NumberedSessionsTest(unittest.TestCase):
    def test_only_year_bearing_session_dates_are_events(self):
        lines = MODULE["html_to_lines"]("""
          <p>参加申込受付開始：2026年12月8日（火）11:00</p>
          <h3>第1回</h3><p>2027年4月6日（火）</p>
          <p>参加申込締切：2027年3月29日（月）20:00</p>
          <h3>第2回</h3><p>2027年5月11日（火）</p>
          <p>参加申込締切：2027年5月3日（月）20:00</p>
          <h3>第3回</h3><p>2027年6月1日（火）</p>
          <p>参加申込締切：2027年5月24日（月）20:00</p>
          <h3>開催時間</h3><p>11:00〜14:00終了予定</p>
          <h3>第1回</h3><p>4月6日（火）</p>
        """)
        candidates = MODULE["collect_numbered_session_candidates"](lines, date(2026, 12, 8))
        self.assertEqual([str(c.event_date) for c in candidates],
                         ["2027-04-06", "2027-05-11", "2027-06-01"])
        venue = {"name": "ヒルノ神戸西会場", "url": "https://hirunokobenishi-shusei.club/",
                 "defaultStart": "10:00", "defaultEnd": "13:00"}
        for candidate in candidates:
            event = MODULE["build_event"](venue, candidate)
            self.assertTrue(event["startsAt"].endswith("T11:00:00+09:00"))
            self.assertTrue(event["endsAt"].endswith("T14:00:00+09:00"))

    def test_missing_year_and_past_dates_are_not_inferred(self):
        candidates = MODULE["collect_numbered_session_candidates"](
            ["第1回", "2026年4月6日", "第2回", "5月11日", "第3回", "2027年2月30日"],
            date(2026, 12, 8))
        self.assertEqual(candidates, [])


if __name__ == "__main__":
    unittest.main()
