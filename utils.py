# Small helpers: time formatting, HTML escape, form decode, day/minute math.

import time

def format_time(fmt="%Y-%m-%d %H:%M:%S", t=None):
    if t is None:
        t = time.localtime()
    y, m, d, hh, mm, ss, wd, yd = t
    if fmt == "%Y-%m-%d %H:%M:%S":
        return "%04d-%02d-%02d %02d:%02d:%02d" % (y, m, d, hh, mm, ss)
    if fmt == "%Y-%m-%d %H:%M":
        return "%04d-%02d-%02d %02d:%02d" % (y, m, d, hh, mm)
    if fmt == "%H:%M":
        return "%02d:%02d" % (hh, mm)
    return "%04d-%02d-%02d %02d:%02d:%02d" % (y, m, d, hh, mm, ss)

def html_escape(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def unquote_plus(s):
    s = s.replace("+", " ")
    out = ""
    i = 0
    while i < len(s):
        if s[i] == "%" and i + 2 < len(s):
            try:
                out += chr(int(s[i+1:i+3], 16)); i += 3; continue
            except:
                pass
        out += s[i]; i += 1
    return out

def parse_qs(body):
    params = {}
    for pair in body.split("&"):
        if not pair:
            continue
        if "=" in pair:
            k, v = pair.split("=", 1)
        else:
            k, v = pair, ""
        params[unquote_plus(k)] = unquote_plus(v)
    return params

def yday():
    tm = time.localtime()
    return (time.mktime((tm[0], tm[1], tm[2], 0, 0, 0, 0, 0)) // 86400)

def minutes_since_midnight():
    tm = time.localtime()
    return tm[3] * 60 + tm[4]
