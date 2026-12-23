# Alarm Clock

A menu-based alarm clock for the Windows command line. Python standard library
only, so there is nothing to install.

```
python main.py
python -m unittest
```

## Features

- Add alarms that ring once, daily or on weekdays
- View, turn on or off, and delete alarms
- Live clock that rings alarms, with snooze and dismiss
- Alarms saved in `alarms.json`
- Missed alarms shown in the menu

Enter `0` to go back to the main menu. In the clock, press `Ctrl+C`.

## Screenshots

### Main menu

![Main menu](images/main-menu.png)

### Adding an alarm

![Adding an alarm, with an invalid time rejected](images/add-alarm.png)

### Alarm list

![List of alarms with status and next ring time](images/view-alarms.png)

### Alarm ringing

![Live clock and a ringing alarm](images/alarm-ringing.png)

## Architecture

```mermaid                                              
flowchart TD
    User(["User"]) --> Main["main.py<br/>menu, clock, ringing"]
    Main --> Alarm["alarm.py<br/>alarm rules"]
    Main --> Storage["storage.py<br/>load and save"]
    Main --> Sound["winsound<br/>alarm sound"]
    Storage --> File[("alarms.json")]
```

- `main.py` handles all input and output.
- `alarm.py` works out ring times. It never prints or asks for input, and the
  current time is passed in, so it can be tested without waiting.
- `storage.py` is the only file that knows alarms are stored as JSON.
- `test_alarm.py` tests the rules and storage.

### How an alarm rings

```mermaid
flowchart LR
    Show["Show time"] --> Due{"Alarm due?"}
    Due -- No --> Sleep["Sleep 0.2 s"]
    Sleep --> Show
    Due -- Yes --> Ring["Play sound<br/>and ask"]
    Ring -- Snooze --> Later["Ring again<br/>in 5 min"]
    Ring -- Dismiss --> Finish["Once: turn off<br/>Repeating: next day"]
    Later --> Sleep
    Finish --> Sleep
```

## Known limits

- Alarms ring only while **Start clock** is running. This keeps the code simple:
  no threads or background service.
- Windows only, because the sound uses `winsound`.

## Next steps

Edit alarms, choose specific days, and ring from any menu.