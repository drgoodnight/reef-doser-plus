# Config load/save, preserving original schema and keys.

import json, os

CFG_FILE = "doser_cfg.json"

DEFAULT_CFG = {
    "cal_ml_min": [30.0, 30.0],
    "schedule": [
        {"p": 0, "h": 9,  "m": 0,  "ml": 5.0},
        {"p": 0, "h": 21, "m": 0,  "ml": 5.0},
        {"p": 1, "h": 10, "m": 30, "ml": 4.0},
        {"p": 1, "h": 22, "m": 30, "ml": 4.0},
    ],
    "auto": [
        {"enabled": False, "ml_day": 0.0, "splits": 24},
        {"enabled": False, "ml_day": 0.0, "splits": 24},
    ],
}

dirty = False  # set True when the in-memory cfg has changed

def _ensure_defaults(cfg):
    # keep exact schema stable
    if "cal_ml_min" not in cfg or not isinstance(cfg["cal_ml_min"], list):
        cfg["cal_ml_min"] = [30.0, 30.0]
    if "schedule" not in cfg or not isinstance(cfg["schedule"], list):
        cfg["schedule"] = []
    if "auto" not in cfg or not isinstance(cfg["auto"], list) or len(cfg["auto"]) != 2:
        cfg["auto"] = [
            {"enabled": False, "ml_day": 0.0, "splits": 24},
            {"enabled": False, "ml_day": 0.0, "splits": 24},
        ]
    return cfg

def load_cfg():
    try:
        with open(CFG_FILE, "r") as f:
            cfg = json.load(f)
    except:
        cfg = DEFAULT_CFG
        try:
            with open(CFG_FILE, "w") as f:
                json.dump(cfg, f)
        except:
            pass
    return _ensure_defaults(cfg)

def save_cfg(cfg):
    # atomic-ish write to reduce corruption risk
    try:
        tmp = CFG_FILE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(cfg, f)
        try:
            os.remove(CFG_FILE)
        except:
            pass
        os.rename(tmp, CFG_FILE)
    except Exception as e:
        print("[CONFIG] save error:", e)
