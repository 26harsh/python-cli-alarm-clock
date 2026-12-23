"""Alarm data and the rules for when an alarm rings. No input or output."""

from dataclasses import dataclass
from datetime import datetime, timedelta

ONCE = "Once"
DAILY = "Daily"
WEEKDAYS = "Weekdays"
SATURDAY = 5  # Python numbers weekdays from 0 (Monday) to 6 (Sunday).
SNOOZE_MINUTES = 5


@dataclass
class Alarm:
    label: str
    ring_time: str  # For example "07:00"
    repeat: str
    next_ring_at: datetime
    is_enabled: bool = True


def calculate_next_ring_time(ring_time, repeat, current_time):
    """Return the first matching date and time after current_time."""
    parsed_time = datetime.strptime(ring_time, "%H:%M").time()
    next_ring_at = datetime.combine(current_time.date(), parsed_time)

    if next_ring_at <= current_time:
        next_ring_at += timedelta(days=1)

    if repeat == WEEKDAYS:
        while next_ring_at.weekday() >= SATURDAY:
            next_ring_at += timedelta(days=1)

    return next_ring_at


def create_alarm(label, ring_time, repeat, current_time):
    next_ring_at = calculate_next_ring_time(ring_time, repeat, current_time)
    return Alarm(label, ring_time, repeat, next_ring_at)


def is_due(alarm, current_time):
    return alarm.is_enabled and alarm.next_ring_at <= current_time


def snooze_alarm(alarm, current_time):
    alarm.next_ring_at = current_time + timedelta(minutes=SNOOZE_MINUTES)


def finish_alarm(alarm, current_time):
    """Turn off a one-time alarm, or move a repeating one to its next day."""
    if alarm.repeat == ONCE:
        alarm.is_enabled = False
    else:
        turn_on_alarm(alarm, current_time)


def turn_on_alarm(alarm, current_time):
    alarm.next_ring_at = calculate_next_ring_time(
        alarm.ring_time, alarm.repeat, current_time
    )
    alarm.is_enabled = True


def find_next_alarm(alarms):
    """Return the enabled alarm that rings soonest, or None."""
    next_alarm = None
    for alarm in alarms:
        if not alarm.is_enabled:
            continue
        if next_alarm is None or alarm.next_ring_at < next_alarm.next_ring_at:
            next_alarm = alarm
    return next_alarm
