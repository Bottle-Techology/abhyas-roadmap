#!/usr/bin/env python3
"""Rule checks for build_class_data.py.  Run: python3 scripts/test_build_class_data.py"""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_class_data as b  # noqa: E402

CFG = {"exclude_below_minutes": 5, "live_class_min_minutes": 20, "live_class_min_attendees": 1,
       "school_hours": {"start": "10:00", "end": "16:00"},
       "school_days": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
       "test_account_domains": ["yopmail.com"], "test_accounts": []}


class Rules(unittest.TestCase):
    def test_naive_time_is_already_nepal(self):
        self.assertEqual(b.nepal_time("2026-11-27 11:05", 345), dt.datetime(2026, 11, 27, 11, 5))

    def test_nepal_time_crosses_midnight(self):
        t = b.nepal_time("2026-11-05 19:00:00+00:00", 345)
        self.assertEqual(t, dt.datetime(2026, 11, 6, 0, 45))
        self.assertEqual(b.week_start(t.date(), "Friday"), dt.date(2026, 11, 6))

    def test_sunday_week(self):
        self.assertEqual(b.week_start(dt.date(2026, 11, 7), "Sunday"), dt.date(2026, 11, 1))
        self.assertEqual(b.week_start(dt.date(2026, 11, 8), "Sunday"), dt.date(2026, 11, 8))

    def test_thursday_evening_in_week(self):
        self.assertEqual(b.week_start(dt.date(2026, 11, 5), "Friday"), dt.date(2026, 10, 30))

    def test_day_type_order(self):
        hol = {dt.date(2026, 10, 20): "Maha Navami"}
        self.assertEqual(b.day_type(dt.date(2026, 10, 20), hol), "holiday")   # Tuesday holiday
        self.assertEqual(b.day_type(dt.date(2026, 11, 1), hol), "sunday")
        self.assertEqual(b.day_type(dt.date(2026, 10, 31), hol), "saturday")
        self.assertEqual(b.day_type(dt.date(2026, 11, 2), hol), "weekday")

    def test_classification(self):
        self.assertEqual(b.classify(45, 12, CFG), "live")
        self.assertEqual(b.classify(12, 3, CFG), "short")
        self.assertEqual(b.classify(3, 10, CFG), "excluded")
        self.assertEqual(b.classify(50, 0, CFG), "recorded_no_attendees")

    def test_test_accounts(self):
        self.assertTrue(b.is_test_account("abhyasteacher10@yopmail.com", CFG))
        self.assertFalse(b.is_test_account("someone@gmail.com", CFG))

    def test_inferred_mode(self):
        self.assertEqual(b.infer_mode(dt.datetime(2026, 11, 2, 11, 15), {}, CFG), "classroom")  # Monday
        self.assertEqual(b.infer_mode(dt.datetime(2026, 11, 4, 18, 30), {}, CFG), "home")       # Wednesday
        self.assertEqual(b.infer_mode(dt.datetime(2026, 10, 31, 11, 0), {}, CFG), "home")       # Saturday

    def test_grade_from_name(self):
        self.assertEqual(b.grade_from_name("Class 9, Computer"), "9")
        self.assertEqual(b.grade_from_name("Class 12 ,Computer"), "12")
        self.assertEqual(b.grade_from_name("SEE Preparation Model Questions and solution"), "10")
        self.assertIsNone(b.grade_from_name("Indices"))


if __name__ == "__main__":
    unittest.main()
