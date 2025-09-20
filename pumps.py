# Pump control with original active-high relays and non-blocking timers.

import time
from machine import Pin
import config

# Hardware
_relay = [None, None]          # Pin objects
pump_until = [0, 0]            # absolute ticks_ms when each pump stops (0 = idle)

# === Init ===
def init(relay1_pin, relay2_pin, cfg):
    # Original main.py used value=0 (off) and ON=1 → active-high.
    global _relay
    _relay[0] = Pin(relay1_pin, Pin.OUT, value=0)
    _relay[1] = Pin(relay2_pin, Pin.OUT, value=0)

# === Helpers ===
def pump_on(i):  _relay[i].value(1)
def pump_off(i): _relay[i].value(0)

def ticks_add(a, b):
    return (a + b) & 0x7FFFFFFF

def schedule_run_ms(i, ms):
    from time import ticks_ms
    if ms <= 0:
        return
    pump_on(i)
    pump_until[i] = ticks_add(ticks_ms(), int(ms))

def ml_to_ms(i, ml, cfg):
    mlmin = cfg["cal_ml_min"][i]
    if mlmin <= 0:
        return 0
    return int((ml / mlmin) * 60000)

# === Public dosing primitives (non-blocking) ===
def prime_seconds(i, seconds):
    schedule_run_ms(i, int(seconds * 1000))

def dose_ml(i, ml, cfg):
    schedule_run_ms(i, ml_to_ms(i, float(ml), cfg))

def stop(i):
    pump_off(i)
    pump_until[i] = 0

# === Called every loop to auto-stop ===
def tick():
    try:
        from time import ticks_ms, ticks_diff
        now = ticks_ms()
        for i in (0, 1):
            if pump_until[i] and ticks_diff(pump_until[i], now) <= 0:
                pump_off(i); pump_until[i] = 0
    except:
        pass
