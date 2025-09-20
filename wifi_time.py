# Wi-Fi (multi-SSID) and NTP time sync with secrets.py TZ offset.

import time, network
from machine import RTC
import ntptime

# Secrets (optional)
try:
    import secrets
    WIFI_CREDENTIALS = getattr(secrets, "WIFI_CREDENTIALS", [])
    TZ_OFFSET = getattr(secrets, "TZ_OFFSET", 0)
except ImportError:
    WIFI_CREDENTIALS = []
    TZ_OFFSET = 0
    print("[WARN] secrets.py not found, Wi-Fi disabled")

def wifi_connect(timeout_ms=8000):
    if not WIFI_CREDENTIALS:
        return None, None
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        try:
            return wlan, wlan.config('essid')
        except:
            return wlan, "connected"
    for ssid, pwd in WIFI_CREDENTIALS:
        print("[WIFI] trying %s…" % ssid)
        wlan.connect(ssid, pwd)
        t0 = time.ticks_ms()
        while not wlan.isconnected() and time.ticks_diff(time.ticks_ms(), t0) < timeout_ms:
            time.sleep(0.2)
        if wlan.isconnected():
            print("[WIFI] connected to %s" % ssid)
            return wlan, ssid
    print("[WIFI] no known networks available")
    return None, None

def sync_time(rtc: RTC):
    wlan, _ = wifi_connect()
    if wlan and wlan.isconnected():
        try:
            ntptime.host = "pool.ntp.org"
            ntptime.settime()
            t = time.time() + TZ_OFFSET
            tm = time.localtime(t)
            rtc.datetime((tm[0], tm[1], tm[2], tm[6] + 1, tm[3], tm[4], tm[5], 0))
            from utils import format_time
            print("[TIME] %s" % format_time("%Y-%m-%d %H:%M:%S"))
        except Exception as e:
            print("[TIME] NTP failed, using RTC: %s" % e)
    else:
        print("[TIME] no Wi-Fi; using RTC only")
