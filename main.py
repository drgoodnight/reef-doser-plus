# ---- Reef Doser (2 pumps, Automation 2040 W) – Modular Main ----
# Preserves original behavior: GPIO 9 & 10 (active-high), socket web UI,
# multi-WiFi via secrets.py, RTC+NTP with TZ_OFFSET, non-blocking dosing.

import time
from machine import RTC

# Local modules
import config
import wifi_time
import pumps
import scheduler
import web

# ===== Constants (DO NOT CHANGE PINS) =====
RELAY1_PIN = 9
RELAY2_PIN = 10

print("Starting doser (relays on GPIO 9 & 10)…")

# ===== Init RTC / Config =====
rtc = RTC()
cfg = config.load_cfg()

# ===== Hardware / Pump state =====
pumps.init(relay1_pin=RELAY1_PIN, relay2_pin=RELAY2_PIN, cfg=cfg)

# ===== Time sync (non-fatal if Wi-Fi down) =====
wifi_time.sync_time(rtc)

# ===== HTTP server (80 → fallback 8080) =====
try:
    server, ip, port = web.start_web(80)
except Exception as e:
    print("[WEB] port 80 failed (%s), trying 8080" % e)
    server, ip, port = web.start_web(8080)

# ===== Main loop =====
last_save_ms = 0
while True:
    # Schedulers (manual + auto)
    scheduler.scheduler_tick(cfg)

    # Auto-stop pumps when their timers elapse
    pumps.tick()

    # Accept one client (keeps loop responsive)
    conn = web.try_accept(server)
    if conn:
        web.handle_http(conn, ip, cfg)

    # Save config at most ~2s after changes (wear-friendly)
    now_ms = time.ticks_ms()
    if config.dirty and time.ticks_diff(now_ms, last_save_ms) > 2000:
        config.save_cfg(cfg)
        last_save_ms = now_ms
        config.dirty = False

    time.sleep(0.1)
