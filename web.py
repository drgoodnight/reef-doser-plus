# Socket-based web server + UI + handlers (mirrors your original behavior).

import socket
import wifi_time
import config
import pumps
from utils import format_time, html_escape, parse_qs

def start_web(port=80):
    wlan, ssid = wifi_time.wifi_connect()
    ip = wlan.ifconfig()[0] if (wlan and wlan.isconnected()) else "0.0.0.0"
    netname = ssid if ssid else "?"
    print("[WEB] visit: http://%s:%d/  (SSID: %s)" % (ip, port, netname))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('0.0.0.0', port))
    s.listen(2)
    s.settimeout(0.1)
    return s, ip, port

def try_accept(server_sock):
    try:
        conn, addr = server_sock.accept()
        try:
            conn.settimeout(5)
        except:
            pass
        return (conn, addr)
    except OSError:
        return None

def _send_resp(conn, status="200 OK", ctype="text/html; charset=utf-8", body=""):
    try:
        if isinstance(body, str):
            body_bytes = body.encode()
        else:
            body_bytes = body
        headers = (
            "HTTP/1.1 %s\r\n"
            "Content-Type: %s\r\n"
            "Content-Length: %d\r\n"
            "Connection: close\r\n\r\n"
        ) % (status, ctype, len(body_bytes))
        conn.send(headers)
        conn.sendall(body_bytes)
    except:
        pass

def render_page(ip, cfg):
    import time
    tm = time.localtime()
    time_str = format_time("%Y-%m-%d %H:%M:%S", tm)
    cal = cfg["cal_ml_min"]
    a0, a1 = cfg["auto"][0], cfg["auto"][1]
    rows = "".join(
        f"<tr><td>{i}</td><td>P{e['p']+1}</td><td>{e['h']:02d}:{e['m']:02d}</td>"
        f"<td>{e['ml']}</td>"
        f"<td><form method='POST'><input type='hidden' name='del' value='{i}'>"
        f"<button>Del</button></form></td></tr>"
        for i, e in enumerate(cfg["schedule"])
    )
    return f"""<!doctype html><html><body>
<h2>Reef Doser (2 pumps)</h2>
<p><b>Time:</b> {html_escape(time_str)} &nbsp;
<a href="/time">Sync NTP</a> &nbsp; <small>IP: {ip}</small></p>

<h3>Calibration (ml/min)</h3>
<form method="POST">
P1:<input name="cal1" type="number" step="0.01" value="{cal[0]}"> 
P2:<input name="cal2" type="number" step="0.01" value="{cal[1]}">
<button>Save</button></form>

<h3>Auto split-dosing</h3>
<form method="POST">
<table border=1>
<tr><th>Pump</th><th>Enabled</th><th>ml/day</th><th>splits/day</th></tr>
<tr><td>P1</td><td><input type="checkbox" name="a1" {"checked" if a0["enabled"] else ""}></td>
<td><input name="a1ml" type="number" step="0.1" value="{a0['ml_day']}"></td>
<td><input name="a1s" type="number" step="1" value="{a0['splits']}"></td></tr>
<tr><td>P2</td><td><input type="checkbox" name="a2" {"checked" if a1["enabled"] else ""}></td>
<td><input name="a2ml" type="number" step="0.1" value="{a1['ml_day']}"></td>
<td><input name="a2s" type="number" step="1" value="{a1['splits']}"></td></tr>
</table><button>Save Auto</button></form>

<h3>Manual schedule</h3>
<table border=1>
<tr><th>#</th><th>Pump</th><th>Time</th><th>ml</th><th>Delete</th></tr>
{rows if rows else "<tr><td colspan=5>(none)</td></tr>"}
</table>
<form method="POST">
Pump:<select name="p"><option value="1">P1</option><option value="2">P2</option></select>
Time:<input name="h" type="number" min="0" max="23" style="width:4em"> :
<input name="m" type="number" min="0" max="59" style="width:4em">
ml:<input name="ml" type="number" step="0.1" style="width:6em">
<button>Add</button></form>

<h3>Quick controls</h3>
<form method="POST">P1:<button name="prime1" value="5">Prime 5s</button>
<button name="dose1" value="1">Dose 1ml</button>
<button name="stop1" value="1">Stop</button></form><br>
<form method="POST">P2:<button name="prime2" value="5">Prime 5s</button>
<button name="dose2" value="1">Dose 1ml</button>
<button name="stop2" value="1">Stop</button></form>
</body></html>"""

def handle_http(conn_addr, ip, cfg):
    conn, addr = conn_addr
    try:
        req = conn.recv(2048)
        if not req:
            return
        first = req.split(b"\r\n", 1)[0]
        try:
            print("[HTTP]", addr, first.decode())
        except:
            print("[HTTP]", addr, first)

        head, _, body = req.partition(b"\r\n\r\n")
        line = head.split(b"\r\n")[0]
        parts = line.split(b" ")
        if len(parts) < 2:
            _send_resp(conn, "400 Bad Request", "text/plain", b"Bad Request")
            return
        method = parts[0]
        path = parts[1].decode() if isinstance(parts[1], bytes) else parts[1]

        if path == "/favicon.ico":
            _send_resp(conn, "204 No Content", "text/plain", b"")
            return

        if method == b"GET" and path == "/time":
            from machine import RTC
            wifi_time.sync_time(RTC())
            _send_resp(conn, "302 Found", "text/plain", b"")
            return

        if method == b"POST":
            p = parse_qs(body.decode())

            # delete schedule row
            if "del" in p:
                i = int(p["del"])
                if 0 <= i < len(cfg["schedule"]):
                    cfg["schedule"].pop(i); config.dirty = True

            # add schedule
            if all(k in p for k in ("p","h","m","ml")):
                try:
                    e = {"p": int(p["p"]) - 1, "h": int(p["h"]), "m": int(p["m"]), "ml": float(p["ml"])}
                    cfg["schedule"].append(e); config.dirty = True
                except:
                    pass

            # calibration
            if "cal1" in p and "cal2" in p:
                try:
                    cfg["cal_ml_min"][0] = float(p["cal1"])
                    cfg["cal_ml_min"][1] = float(p["cal2"])
                    config.dirty = True
                except:
                    pass

            # auto
            a1_on = ("a1" in p); a2_on = ("a2" in p)
            if "a1ml" in p and "a1s" in p:
                cfg["auto"][0]["enabled"] = a1_on
                cfg["auto"][0]["ml_day"]  = float(p["a1ml"])
                cfg["auto"][0]["splits"]  = int(p["a1s"]); config.dirty = True
            if "a2ml" in p and "a2s" in p:
                cfg["auto"][1]["enabled"] = a2_on
                cfg["auto"][1]["ml_day"]  = float(p["a2ml"])
                cfg["auto"][1]["splits"]  = int(p["a2s"]); config.dirty = True

            # quick controls (non-blocking)
            if "prime1" in p: pumps.schedule_run_ms(0, int(float(p["prime1"]) * 1000))
            if "prime2" in p: pumps.schedule_run_ms(1, int(float(p["prime2"]) * 1000))
            if "dose1"  in p: pumps.dose_ml(0, float(p["dose1"]), cfg)
            if "dose2"  in p: pumps.dose_ml(1, float(p["dose2"]), cfg)
            if "stop1"  in p: pumps.stop(0)
            if "stop2"  in p: pumps.stop(1)

            _send_resp(conn, "302 Found", "text/plain", b"")
            return

        # GET /
        page = render_page(ip, cfg)
        _send_resp(conn, "200 OK", "text/html; charset=utf-8", page)

    except Exception as e:
        msg = str(e)
        if not ("ETIMEDOUT" in msg or "timed out" in msg):
            print("[HTTP ERR]", e)
        try:
            _send_resp(conn, "500 Internal Server Error", "text/plain", msg)
        except:
            pass
    finally:
        try: conn.close()
        except: pass
