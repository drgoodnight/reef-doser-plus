# Reef Doser (Plus)

Successor to the baseline 2-pump doser.  
Baseline is frozen at **reef-doser-2pump** @ tag **v1.0.0**.

## Hardware
- Pimoroni Automation 2040 W (RP2040 / Pico W)
- Relays on GPIO 9 & 10 (low-side switching)
- 12 V / 2 A PSU
- Flyback diodes (1N5819) across pumps
- Optional: 470–1000 µF capacitor across 12 V input

---

# Reef Doser Controller (2 Pumps, Pico W)

Modular MicroPython firmware for the Pimoroni Automation 2040 W (Raspberry Pi Pico W + relays).  
Controls 2× 12 V peristaltic pumps with a simple web UI for calibration, schedules, and quick dosing.

## Features
- GPIO 9 & 10 relay outputs (Pump 1, Pump 2)
- Non-blocking pump runs (web UI always responsive)
- Wi-Fi with multiple SSIDs (`secrets.py`)
- RTC with NTP sync + timezone offset
- Manual schedules + auto split dosing
- Calibration (ml/min per pump)
- Config persistence in `doser_cfg.json`

## File Layout

### On your PC (repo in VS Code)
reef-doser-2pump/
├─ main.py
├─ config.py
├─ wifi_time.py
├─ pumps.py
├─ scheduler.py
├─ web.py
├─ utils.py
├─ secrets.py # local only, not in git
├─ README.md
└─ .gitignore

graphql
Copy code

### On the Pico W filesystem
/ # MicroPython root
├─ main.py
├─ config.py
├─ wifi_time.py
├─ pumps.py
├─ scheduler.py
├─ web.py
├─ utils.py
├─ secrets.py # copy manually
└─ doser_cfg.json # created/updated automatically

pgsql
Copy code

## `secrets.py` Template
Create this file yourself (do not commit to git):
```python
# Wi-Fi networks (try in order)
WIFI_CREDENTIALS = [
    ("YourSSID1", "YourPassword1"),
    ("YourSSID2", "YourPassword2"),
]

# Timezone offset in seconds (e.g. +3600 = UTC+1, -18000 = UTC-5)
TZ_OFFSET = 0
Setup
Flash MicroPython to your Pico W.

Copy all .py files + your secrets.py onto the board.

With VS Code + Pico-Go: “Upload Project to Pico”.

Or via mpremote:

bash
Copy code
mpremote cp *.py :
mpremote reset
Reboot → Pico connects to Wi-Fi and prints IP.

Open http://<board-ip>:80/ (or :8080 fallback).

Use web UI to calibrate, set schedules, or run pumps.

Config saves automatically to doser_cfg.json.

Future Extensions
Password-protect the web UI

Logging to JSON or MQTT

Reef sensor integration (pH, KH, temperature)

OTA updates or SD storage