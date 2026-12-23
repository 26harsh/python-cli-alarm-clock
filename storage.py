"""Saves alarms to a JSON file and loads them back."""

import json
from datetime import datetime
from pathlib import Path

from alarm import Alarm

ALARMS_FILE = Path(__file__).with_name("alarms.json")


def load_alarms(file_path=ALARMS_FILE):
    if not file_path.exists():
        return []

    alarms = []
    for alarm_data in json.loads(file_path.read_text(encoding="utf-8")):
        alarm_data["next_ring_at"] = datetime.fromisoformat(alarm_data["next_ring_at"])
        alarms.append(Alarm(**alarm_data))
    return alarms


def save_alarms(alarms, file_path=ALARMS_FILE):
    alarm_list = []
    for alarm in alarms:
        alarm_list.append(
            {
                "label": alarm.label,
                "ring_time": alarm.ring_time,
                "repeat": alarm.repeat,
                "next_ring_at": alarm.next_ring_at.isoformat(),
                "is_enabled": alarm.is_enabled,
            }
        )
    file_path.write_text(json.dumps(alarm_list, indent=2), encoding="utf-8")
