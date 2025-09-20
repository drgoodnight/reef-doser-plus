# Manual schedule and auto split-dosing (preserves original logic/state model).

import config
from utils import yday, minutes_since_midnight, format_time
import pumps

# Memory that used to live in main.py
_last_run_yday = {}          # schedule index -> dayKey
_last_auto_minute = [None, None]
_last_auto_day = [None, None]

def _run_manual_scheduler(cfg):
    import time
    tm = time.localtime()
    h, m = tm[3], tm[4]
    yd = yday()
    for i, e in enumerate(cfg["schedule"]):
        if e["h"] == h and e["m"] == m:
            if _last_run_yday.get(i, -1) != yd:
                _last_run_yday[i] = yd
                ms = pumps.ml_to_ms(e["p"], e["ml"], cfg)
                print("[RUN-MAN] %s P%d %.1f ml -> %d ms" %
                      (format_time("%Y-%m-%d %H:%M", tm), e['p'] + 1, e['ml'], ms))
                pumps.schedule_run_ms(e["p"], ms)

def _run_auto_scheduler(cfg):
    yd = yday()
    now_min = minutes_since_midnight()
    for idx in (0, 1):
        a = cfg["auto"][idx]
        if not a["enabled"]:
            _last_auto_minute[idx] = None
            _last_auto_day[idx] = yd
            continue
        splits = max(1, int(a["splits"]))
        interval = 1440 // splits if splits <= 1440 else 1
        if (now_min % interval) == 0:
            if _last_auto_day[idx] != yd or _last_auto_minute[idx] != now_min:
                _last_auto_day[idx] = yd
                _last_auto_minute[idx] = now_min
                ml_each = a["ml_day"] / float(splits)
                ms = pumps.ml_to_ms(idx, ml_each, cfg)
                print("[RUN-AUTO] %s P%d %.3f ml -> %d ms" %
                      (format_time("%H:%M"), idx + 1, ml_each, ms))
                pumps.schedule_run_ms(idx, ms)

def scheduler_tick(cfg):
    _run_manual_scheduler(cfg)
    _run_auto_scheduler(cfg)
