#!/usr/bin/env python3
"""LibreRID VPS-Rekorder: MQTT (librerid/#) -> SQLite.

Gemaess Bridge-Format werden alle Ereignistypen gespeichert (seen, fix, gone,
rf, hb). heartbeats (t=hb) nur, wenn HB=1 gesetzt ist.

Export in Kartenformate: siehe export_map.py.

Umgebung:
  MQTT_HOST  (Standard: 127.0.0.1)
  MQTT_PORT  (Standard: 7006)
  MQTT_USER / MQTT_PASS
  TLS=1      (Standard 1, Zertifikatspruefung aus – Broker-Zert lokal)
  DB         (Standard: /var/lib/librerid/sightings.db)
  RETENTION_DAYS (Standard: 90; 0 = unbegrenzt)
  HB=0       (Standard: Heartbeats nicht mitschreiben)
"""
import datetime as dt
import json
import os
import sqlite3
import ssl
import sys

HOST = os.environ.get("MQTT_HOST", "127.0.0.1")
PORT = int(os.environ.get("MQTT_PORT", "7006"))
USER = os.environ.get("MQTT_USER", "")
PW = os.environ.get("MQTT_PASS", "")
TLS = os.environ.get("TLS", "1") == "1"
DB = os.environ.get("DB", "/var/lib/librerid/sightings.db")
RETENTION_DAYS = int(os.environ.get("RETENTION_DAYS", "90"))
HB = os.environ.get("HB", "0") == "1"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS sightings (
  id        INTEGER PRIMARY KEY,
  ts        TEXT NOT NULL,          -- ISO-UTC Aufnahmesekunde
  kind      TEXT NOT NULL,          -- seen | fix | gone | rf | hb
  drone_key TEXT,                   -- id:<uas_id> oder mac:<ble_mac>
  uas_id    TEXT,
  mac       TEXT,
  rx        TEXT,                   -- Empfaenger-Kennung (z. B. s3-01)
  rssi      REAL,
  lat       REAL,
  lon       REAL,
  alt       REAL,
  spd       REAL,
  dir       REAL,
  st        INTEGER,
  op        TEXT,
  ev        TEXT,                   -- rf: start|end
  raw       TEXT                    -- Original-JSON
);
CREATE INDEX IF NOT EXISTS idx_ts  ON sightings(ts);
CREATE INDEX IF NOT EXISTS idx_key ON sightings(drone_key);
"""


def open_db(path: str = DB) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    con = sqlite3.connect(path)
    con.executescript(_SCHEMA)
    con.commit()
    return con


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def drone_key(d: dict) -> str | None:
    if d.get("id"):
        return "id:" + str(d["id"])
    if d.get("mac"):
        return "mac:" + str(d["mac"])
    return None


def _coord(d: dict):
    lat, lon = _num(d.get("lat")), _num(d.get("lon"))
    if lat is None or lon is None:
        return None, None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None, None
    if lat == 0.0 and lon == 0.0:  # OpenDroneID: 0/0 = unbekannt
        return None, None
    return lat, lon


def handle_message(con: sqlite3.Connection, payload: str,
                   ts: str | None = None) -> bool:
    """Eine MQTT-Nutzlast in die DB schreiben. True wenn gespeichert."""
    try:
        d = json.loads(payload)
    except ValueError:
        return False
    if not isinstance(d, dict):
        return False
    kind = d.get("t")
    if kind in (None, "hb") and not (kind == "hb" and HB):
        return False
    if kind not in ("seen", "fix", "gone", "rf", "hb"):
        return False
    lat, lon = _coord(d)
    ts = ts or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    con.execute(
        "INSERT INTO sightings (ts, kind, drone_key, uas_id, mac, rx, rssi,"
        " lat, lon, alt, spd, dir, st, op, ev, raw)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ts, kind, drone_key(d), d.get("id"), d.get("mac"), d.get("rx"),
         _num(d.get("rssi")), lat, lon, _num(d.get("alt")), _num(d.get("spd")),
         _num(d.get("dir")), d.get("st") if isinstance(d.get("st"), int) else None,
         d.get("op"), d.get("ev"), payload),
    )
    con.commit()
    return True


def purge(con: sqlite3.Connection, days: int = RETENTION_DAYS) -> int:
    """Loescht alle Daten aelter als RETENTION_DAYS. 0 = nichts tun."""
    if days <= 0:
        return 0
    cutoff = (dt.datetime.now(dt.timezone.utc)
              - dt.timedelta(days=days)).isoformat(timespec="seconds")
    cur = con.execute("DELETE FROM sightings WHERE ts < ?", (cutoff,))
    con.commit()
    return cur.rowcount


def on_message(con, _c, _u, msg):
    if handle_message(con, msg.payload.decode(errors="replace")):
        print("save", msg.topic, flush=True)


def on_connect(c, _u, _f, rc, _p=None):
    print(f"connect rc={rc}", flush=True)
    c.subscribe("librerid/#")


def main():
    import paho.mqtt.client as mqtt  # nur auf dem VPS noetig
    con = open_db()
    removed = purge(con)
    if removed:
        print(f"retention: {removed} Zeilen geloescht", flush=True)
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if USER:
        c.username_pw_set(USER, PW)
    if TLS:
        c.tls_set(cert_reqs=ssl.CERT_NONE)
    c.on_connect, c.on_message = on_connect, on_message
    c.on_message = lambda cl, u, m: on_message(con, cl, u, m)
    c.connect(HOST, PORT, 30)
    print(f"rekordere librerid/# aus {HOST}:{PORT} nach {DB}", flush=True)
    c.loop_forever()


if __name__ == "__main__":
    sys.exit(main())
