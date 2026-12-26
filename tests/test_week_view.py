import unittest

from src.app import week_grid


def meeting(day, start, end):
    minute = None if start is None else int(start[:2]) * 60 + int(start[3:])
    return {"code": "CS1", "number": "01", "day": day, "start_time": start,
            "end_time": end, "start_minute": minute}


class WeekGridTests(unittest.TestCase):
    def test_empty_and_unscheduled_have_no_grid(self):
        self.assertIsNone(week_grid([]))
        self.assertIsNone(week_grid([meeting(None, None, None)]))

    def test_early_and_late_meetings_stay_inside_grid(self):
        week = week_grid([meeting("Sunday", "07:30", "08:45"), meeting("Saturday", "20:00", "21:15")])
        self.assertEqual(week["days"][-1]["name"], "Saturday")
        self.assertEqual(len(week["days"]), 6)
        for day in week["days"]:
            for block in day["blocks"]:
                self.assertGreaterEqual(block["top"], 0)
                self.assertLessEqual(block["top"] + block["height"], week["height"])
