"""Run with: python -m unittest"""

import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from alarm import (
    DAILY,
    ONCE,
    WEEKDAYS,
    calculate_next_ring_time,
    create_alarm,
    finish_alarm,
    snooze_alarm,
)
from storage import load_alarms, save_alarms

WEDNESDAY_4PM = datetime(2026, 12, 23, 16, 0)
FRIDAY_4PM = datetime(2026, 12, 25, 16, 0)


class AlarmTests(unittest.TestCase):
    def test_later_time_rings_today(self):
        result = calculate_next_ring_time("18:00", ONCE, WEDNESDAY_4PM)
        self.assertEqual(result, datetime(2026, 12, 23, 18, 0))

    def test_passed_time_rings_tomorrow(self):
        result = calculate_next_ring_time("07:00", ONCE, WEDNESDAY_4PM)
        self.assertEqual(result, datetime(2026, 12, 24, 7, 0))

    def test_weekdays_skip_the_weekend(self):
        result = calculate_next_ring_time("07:00", WEEKDAYS, FRIDAY_4PM)
        self.assertEqual(result, datetime(2026, 12, 28, 7, 0))

    def test_one_time_alarm_turns_off_after_ringing(self):
        alarm = create_alarm("Call", "18:00", ONCE, WEDNESDAY_4PM)
        finish_alarm(alarm, datetime(2026, 12, 23, 18, 0))
        self.assertFalse(alarm.is_enabled)

    def test_daily_alarm_keeps_its_time_after_snooze(self):
        alarm = create_alarm("Gym", "18:00", DAILY, WEDNESDAY_4PM)
        snooze_alarm(alarm, datetime(2026, 12, 23, 18, 0))
        self.assertEqual(alarm.next_ring_at, datetime(2026, 12, 23, 18, 5))
        finish_alarm(alarm, datetime(2026, 12, 23, 18, 5))
        self.assertEqual(alarm.next_ring_at, datetime(2026, 12, 24, 18, 0))

    def test_saved_alarms_can_be_loaded(self):
        alarms = [create_alarm("Gym", "18:00", DAILY, WEDNESDAY_4PM)]
        with tempfile.TemporaryDirectory() as folder:
            file_path = Path(folder) / "alarms.json"
            save_alarms(alarms, file_path)
            self.assertEqual(load_alarms(file_path), alarms)


if __name__ == "__main__":
    unittest.main()
