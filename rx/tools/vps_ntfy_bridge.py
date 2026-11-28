#!/usr/bin/env python3
"""LibreRID VPS-Bruecke: MQTT (librerid/#) -> ntfy-Push.

Heartbeat (t=hb) bleibt auf MQTT und wird nicht gepusht.
Lage-Fixes werden gebuendelt: erste Position sofort, danach hoechstens
alle FIX_PUSH_S Sekunden oder bei Versatz ab FIX_MOVE_M Metern,
fruehestens aber alle FIX_MIN_S Sekunden.

Umgebung:
  MQTT_HOST  (Standard: 127.0.0.1)
  MQTT_PORT  (Standard: 7006)
  MQTT_USER / MQTT_PASS
  NTFY_URL   (Standard: https://rid-ntfy.hoferland.eu)
  NTFY_TOPIC
  NTFY_TOKEN (optional, Bearer) oder NTFY_BASIC (optional, Base64 user:pass)
  TLS=1      (Standard 1, Zertifikatspruefung aus – Broker-Zert lokal)
  FIX_PUSH_S / FIX_MOVE_M / FIX_MIN_S
"""
import json
import math
import os
import ssl
import sys
import time
import urllib.error
import urllib.request

import paho.mqtt.client as mqtt

HOST = os.environ.get("MQTT_HOST", "127.0.0.1")
PORT = int(os.environ.get("MQTT_PORT", "7006"))
USER = os.environ.get("MQTT_USER", "")
PW = os.environ.get("MQTT_PASS", "")
TLS = os.environ.get("TLS", "1") == "1"
NTFY = os.environ.get("NTFY_URL", "https://rid-ntfy.hoferland.eu")
TOPIC = os.environ.get("NTFY_TOPIC", "")
TOKEN = os.environ.get("NTFY_TOKEN", "")
BASIC = os.environ.get("NTFY_BASIC", "")
FIX_PUSH_S = float(os.environ.get("FIX_PUSH_S", "15"))
FIX_MOVE_M = float(os.environ.get("FIX_MOVE_M", "80"))
FIX_MIN_S = float(os.environ.get("FIX_MIN_S", "5"))

# key -> (monotonic, lat, lon)
_last_fix: dict[str, tuple[float, float, float]] = {}

_PHY = {1: "1M", 2: "2M", 3: "Coded"}
_STATUS = {1: "am Boden", 2: "in der Luft", 3: "Notfall", 4: "RID-Fehler"}


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def drone_key(d: dict) -> str:
    ident = d.get("id") or ""
    if ident:
        return "id:" + str(ident)
    return "mac:" + str(d.get("mac") or "?")


def coords(d: dict):
    lat, lon = _num(d.get("lat")), _num(d.get("lon"))
    if lat is None or lon is None:
        return None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    # OpenDroneID: beide 0 heisst "unbekannt", nicht der Nullmeridian.
    if lat == 0.0 and lon == 0.0:
        return None
    return lat, lon


def haversine_m(lat1, lon1, lat2, lon2) -> float:
    radius = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(min(1.0, a)))


def osm_url(lat: float, lon: float) -> str:
    return (
        "https://www.openstreetmap.org/"
        f"?mlat={lat:.6f}&mlon={lon:.6f}#map=17/{lat:.6f}/{lon:.6f}"
    )


def _rssi(d: dict):
    if "rssi" not in d or d.get("rssi") is None:
        return None
    return f"{d.get('rssi')} dBm"


def _phys(d: dict):
    phys = d.get("phys")
    if not isinstance(phys, list) or len(phys) < 2:
        return None
    if phys[0] in (0, None) and phys[1] in (0, None):
        return None
    return f"{_PHY.get(phys[0], phys[0])}/{_PHY.get(phys[1], phys[1])}"


def _lines(*parts) -> str:
    return "\n".join(p for p in parts if p)


def due_fix(key: str, lat: float, lon: float, now: float) -> tuple[bool, bool]:
    """Liefert (senden, erste_position)."""
    prev = _last_fix.get(key)
    if prev is None:
        _last_fix[key] = (now, lat, lon)
        return True, True
    then, plat, plon = prev
    elapsed = now - then
    if elapsed < FIX_MIN_S:
        return False, False
    moved = haversine_m(plat, plon, lat, lon)
    if elapsed >= FIX_PUSH_S or moved >= FIX_MOVE_M:
        _last_fix[key] = (now, lat, lon)
        return True, False
    return False, False


def forget(key: str) -> None:
    _last_fix.pop(key, None)
    if len(_last_fix) > 200:
        oldest = min(_last_fix, key=lambda k: _last_fix[k][0])
        _last_fix.pop(oldest, None)


def push(title: str, message: str, priority: int = 4, tags=None, click: str | None = None):
    if not TOPIC:
        print("ntfy-Fehler: NTFY_TOPIC fehlt", file=sys.stderr)
        return
    body = {
        "topic": TOPIC,
        "title": title,
        "message": message,
        "priority": priority,
        "tags": tags or [],
    }
    if click:
        body["click"] = click
    headers = {"Content-Type": "application/json"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    elif BASIC:
        headers["Authorization"] = "Basic " + BASIC
    # JSON nur an die Wurzel. Ein POST auf /<topic> speichert den Body
    # wortwoertlich und ignoriert Titel, Prioritaet und Click.
    req = urllib.request.Request(
        NTFY.rstrip("/") + "/",
        data=json.dumps(body, ensure_ascii=False).encode(),
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            r.read()
        print(f"push {title}", flush=True)
    except urllib.error.HTTPError as e:
        print(f"ntfy-Fehler: HTTP {e.code}", file=sys.stderr)
    except Exception as e:  # noqa: BLE001 – Push darf nie die Bruecke legen
        print(f"ntfy-Fehler: {type(e).__name__}", file=sys.stderr)


def format_seen(d: dict) -> str:
    return _lines(
        f"ID {d.get('id') or '?'}",
        f"MAC {d.get('mac') or '?'}",
        (f"RSSI {_rssi(d)}" if _rssi(d) else None),
        (f"Phy {_phys(d)}" if _phys(d) else None),
        (f"Empfänger {d.get('rx')}" if d.get("rx") else None),
    )


def format_fix(d: dict, lat: float, lon: float) -> str:
    alt = _num(d.get("alt"))
    spd = _num(d.get("spd"))
    direc = _num(d.get("dir"))
    status = d.get("st")
    motion = []
    if alt is not None and alt > -900:
        motion.append(f"Höhe {alt:.0f} m")
    if spd is not None and 0 <= spd < 254:
        motion.append(f"{spd:.1f} m/s")
    if direc is not None and 0 <= direc <= 360:
        motion.append(f"Kurs {direc:.0f}°")
    return _lines(
        f"ID {d.get('id') or '?'}",
        f"{lat:.5f}, {lon:.5f}",
        (" · ".join(motion) if motion else None),
        (_STATUS.get(status) if isinstance(status, int) else None),
        (f"RSSI {_rssi(d)}" if _rssi(d) else None),
        (f"Phy {_phys(d)}" if _phys(d) else None),
        (f"Pilot {d.get('op')}" if d.get("op") else None),
        (f"Empfänger {d.get('rx')}" if d.get("rx") else None),
        osm_url(lat, lon),
    )


def format_gone(d: dict) -> str:
    return _lines(
        f"ID {d.get('id') or '?'}",
        f"MAC {d.get('mac') or '?'}",
        (f"Empfänger {d.get('rx')}" if d.get("rx") else None),
    )


def format_rf(d: dict) -> str:
    peak = d.get("rssi")
    parts = []
    if d.get("ev") == "start":
        # Ehrlich: v0 misst nur Energieereignisse auf einem Kanal,
        # kein Nachweis von Frequenzhopping.
        parts.append("Wiederholt 2,4-GHz-Energie ueber Grundrauschen"
                     " – moeglicherweise Drohnen-Funkstrecke.")
        if peak is not None:
            parts.append(f"Staerkster Messwert: {peak} dBm")
    else:  # end
        hits = d.get("hits")
        dur = d.get("up_ms")
        if hits is not None:
            parts.append(f"{hits} Signaltreffer")
        if dur is not None:
            s = round(dur / 1000)
            parts.append(f"dauer ca. {s // 60} min {s % 60} s" if s >= 60
                         else f"dauer ca. {s} s")
        if peak is not None:
            parts.append(f"Peak {peak} dBm")
    if d.get("rx"):
        parts.append(f"Empfaenger {d.get('rx')}")
    return _lines(*parts)


def on_message(_c, _u, msg):
    try:
        d = json.loads(msg.payload.decode())
    except (ValueError, UnicodeDecodeError):
        return
    if not isinstance(d, dict):
        return
    kind = d.get("t")
    key = drone_key(d)
    if kind == "seen":
        push("Drohne gesichtet", format_seen(d), priority=4, tags=["small_airplane"])
    elif kind == "rf":
        if d.get("ev") == "start":
            push("Funksignal 2,4 GHz erkannt", format_rf(d), priority=4,
                 tags=["small_airplane", "radio"])
        elif d.get("ev") == "end":
            # Leise Info, damit die Meldung nicht "offen" stehen bleibt.
            push("Funksignal 2,4 GHz: keine Aktivitaet mehr", format_rf(d),
                 priority=2, tags=["radio"])
    elif kind == "fix":
        pos = coords(d)
        if pos is None:
            return
        lat, lon = pos
        send, first = due_fix(key, lat, lon, time.monotonic())
        if not send:
            return
        emergency = d.get("st") == 3
        push(
            "Drohnenposition",
            format_fix(d, lat, lon),
            priority=5 if emergency else (4 if first else 3),
            tags=["rotating_light"] if emergency else ["round_pushpin"],
            click=osm_url(lat, lon),
        )
    elif kind == "gone":
        forget(key)
        push("Drohne verschwunden", format_gone(d), priority=2, tags=["house"])


def on_connect(c, _u, _f, rc, _p=None):
    print(f"connect rc={rc}", flush=True)
    c.subscribe("librerid/#")


def main():
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if USER:
        c.username_pw_set(USER, PW)
    if TLS:
        c.tls_set(cert_reqs=ssl.CERT_NONE)
    c.on_connect, c.on_message = on_connect, on_message
    c.connect(HOST, PORT, 30)
    print(f"lausche librerid/# auf {HOST}:{PORT}", flush=True)
    c.loop_forever()


if __name__ == "__main__":
    main()
