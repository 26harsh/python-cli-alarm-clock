"""Alarm clock menu. Run with: python main.py"""

import time
import winsound
from datetime import datetime

from alarm import (
    DAILY,
    ONCE,
    SNOOZE_MINUTES,
    WEEKDAYS,
    create_alarm,
    find_next_alarm,
    finish_alarm,
    is_due,
    snooze_alarm,
    turn_on_alarm,
)
from storage import load_alarms, save_alarms

ALARM_SOUND = "C:\\Windows\\Media\\Alarm01.wav"
REPEAT_OPTIONS = {"1": ONCE, "2": DAILY, "3": WEEKDAYS}
CLOCK_LINE_WIDTH = 78


# ----- Asking the user -----


def ask_ring_time():
    while True:
        answer = input("Time (HH:MM, 24-hour): ").strip()
        try:
            return datetime.strptime(answer, "%H:%M").strftime("%H:%M")
        except ValueError:
            print("Invalid time. Example: 07:00 or 19:30")


def ask_repeat():
    while True:
        answer = input("Repeat (1. Once  2. Daily  3. Weekdays): ").strip()
        if answer in REPEAT_OPTIONS:
            return REPEAT_OPTIONS[answer]
        print("Enter 1, 2 or 3")


def ask_alarm(alarms):
    """Return the alarm the user picks, or None to go back."""
    show_alarms(alarms)
    if not alarms:
        return None

    while True:
        answer = input("Alarm number (0 = back): ").strip()
        if answer == "0":
            return None
        if answer.isdecimal() and int(answer) <= len(alarms):
            return alarms[int(answer) - 1]
        print("Enter a number from the list")


# ----- Menu actions -----


def add_alarm(alarms):
    ring_time = ask_ring_time()
    label = input("Label [Alarm]: ").strip()
    if label == "":
        label = "Alarm"
    repeat = ask_repeat()

    alarm = create_alarm(label, ring_time, repeat, datetime.now())
    alarms.append(alarm)
    save_alarms(alarms)
    print(f"Saved. Rings on {format_date_time(alarm.next_ring_at)}")


def show_alarms(alarms):
    if not alarms:
        print("No alarms yet")
        return

    print(f"{'No':<4}{'Time':<7}{'Repeat':<10}{'Status':<8}{'Next ring':<18}Label")
    for number, alarm in enumerate(alarms, start=1):
        status = "OFF"
        next_ring = "-"
        if alarm.is_enabled:
            status = "ON"
            next_ring = format_date_time(alarm.next_ring_at)
        print(
            f"{number:<4}{alarm.ring_time:<7}{alarm.repeat:<10}"
            f"{status:<8}{next_ring:<18}{alarm.label}"
        )


def turn_alarm_on_or_off(alarms):
    alarm = ask_alarm(alarms)
    if alarm is None:
        return

    if alarm.is_enabled:
        alarm.is_enabled = False
        print(f"{alarm.label} is off")
    else:
        turn_on_alarm(alarm, datetime.now())
        print(f"{alarm.label} is on")
    save_alarms(alarms)


def delete_alarm(alarms):
    alarm = ask_alarm(alarms)
    if alarm is not None:
        alarms.remove(alarm)
        save_alarms(alarms)
        print(f"{alarm.label} deleted")


# ----- Clock and ringing -----


def start_clock(alarms):
    """Show the time and ring alarms until the user presses Ctrl+C."""
    print("Clock started. Press Ctrl+C to return to the menu.\n")
    try:
        while True:
            show_clock_line(alarms)
            for alarm in alarms:
                if is_due(alarm, datetime.now()):
                    ring_alarm(alarm)
                    save_alarms(alarms)
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nClock stopped")


def show_clock_line(alarms):
    clock_line = datetime.now().strftime("%a %d %b %Y  %H:%M:%S")
    next_alarm = find_next_alarm(alarms)
    if next_alarm is not None:
        next_ring = format_date_time(next_alarm.next_ring_at)
        clock_line += f"  |  Next: {next_ring} {next_alarm.label}"

    # \r returns to the start of the line, so the new time replaces the old one.
    # Padding covers leftover characters when the new line is shorter.
    clock_line = clock_line[:CLOCK_LINE_WIDTH].ljust(CLOCK_LINE_WIDTH)
    print(f"\r{clock_line}", end="", flush=True)


def ring_alarm(alarm):
    print(f"\n\n*** {alarm.ring_time}  {alarm.label} ***")

    # The sound repeats in the background while input() waits for an answer.
    winsound.PlaySound(
        ALARM_SOUND, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP
    )
    try:
        answer = ask_snooze_or_dismiss()
    finally:
        winsound.PlaySound(None, 0)

    if answer == "s":
        snooze_alarm(alarm, datetime.now())
        print(f"Snoozed until {format_date_time(alarm.next_ring_at)}\n")
    else:
        finish_alarm(alarm, datetime.now())
        print("Dismissed\n")


def ask_snooze_or_dismiss():
    while True:
        prompt = f"s = snooze {SNOOZE_MINUTES} min, d = dismiss, then Enter: "
        answer = input(prompt).strip().lower()
        if answer in ("s", "d"):
            return answer
        print("Enter s or d")


def report_missed_alarms(alarms):
    """Alarms ring only while the clock runs, so list any that passed."""
    current_time = datetime.now()
    for alarm in alarms:
        if is_due(alarm, current_time):
            print(f"Missed: {format_date_time(alarm.next_ring_at)} {alarm.label}")
            finish_alarm(alarm, current_time)
            save_alarms(alarms)


def format_date_time(date_time):
    return date_time.strftime("%a %d %b %H:%M")


# ----- Main menu -----


def show_menu():
    print("\n===== ALARM CLOCK =====")
    print("1. Add alarm")
    print("2. View alarms")
    print("3. Turn alarm on/off")
    print("4. Delete alarm")
    print("5. Start clock")
    print("0. Exit")


def run_menu(alarms):
    while True:
        show_menu()
        report_missed_alarms(alarms)
        choice = input("Choose: ").strip()
        print()
        # Time may have passed while the menu waited for an answer.
        report_missed_alarms(alarms)

        if choice == "1":
            add_alarm(alarms)
        elif choice == "2":
            show_alarms(alarms)
        elif choice == "3":
            turn_alarm_on_or_off(alarms)
        elif choice == "4":
            delete_alarm(alarms)
        elif choice == "5":
            start_clock(alarms)
        elif choice == "0":
            return
        else:
            print("Enter a number from 0 to 5")


def main():
    try:
        run_menu(load_alarms())
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye")


if __name__ == "__main__":
    main()
