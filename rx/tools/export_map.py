#!/usr/bin/env python3
"""LibreRID Export: SQLite -> KML / GeoJSON / CSV fuer Kartentools.

KML     -> Google My Maps (Import), Google Earth, Google Maps (via My Maps)
GeoJSON -> QGIS, uMap, Leaflet, MapLibre, ArcGIS
CSV     -> Google My Maps (Tabellenimport), jede Tabellenkalkulation

Beispiele:
  export_map.py --db sightings.db --out ./export
  export_map.py --db sightings.db --days 7 --id RID-TEST-01
"""
import argparse
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
from xml.sax.saxutils import escape

_COLORS = ["#ff5a36", "#7c6ee0", "#d4a017", "#2a9d8f", "#e76f51",
           "#457b9d", "#b5651d", "#6a4c93"]


def rows(con, days: int, drone_id: str | None):
    q = ("SELECT ts, kind, drone_key, uas_id, mac, rx, rssi, lat, lon,"
         " alt, spd, dir, st FROM sightings")
    cond, args = [], []
    if days > 0:
        cutoff = (dt.datetime.now(dt.timezone.utc)
                  - dt.timedelta(days=days)).isoformat(timespec="seconds")
        cond.append("ts >= ?")
        args.append(cutoff)
    if drone_id:
        cond.append("(uas_id = ? OR drone_key = ?)")
        args += [drone_id, "id:" + drone_id]
    if cond:
        q += " WHERE " + " AND ".join(cond)
    q += " ORDER BY ts"
    con.row_factory = sqlite3.Row
    return [dict(r) for r in con.execute(q, args)]


def tracks(fixes):
    """fix-Zeilen -> {drone_key: [zeilenweise sortierte Fixes]}."""
    out = {}
    for f in fixes:
        out.setdefault(f["drone_key"] or "?", []).append(f)
    return out


def write_geojson(all_rows, path):
    feats = []
    for r in all_rows:
        if r["lat"] is None:
            continue
        feats.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
            "properties": {k: v for k, v in r.items()
                           if k not in ("lat", "lon") and v is not None},
        })
    for key, fixes in tracks([r for r in all_rows
                              if r["kind"] == "fix" and r["lat"] is not None]).items():
        coords = [[f["lon"], f["lat"]] for f in fixes]
        if len(coords) >= 2:
            feats.append({
                "type": "Feature",
                "geometry": {"type": "LineString", "coordinates": coords},
                "properties": {"drone_key": key, "kind": "track",
                               "fixes": len(coords),
                               "start": fixes[0]["ts"], "end": fixes[-1]["ts"]},
            })
    with open(path, "w") as fh:
        json.dump({"type": "FeatureCollection", "features": feats}, fh,
                  ensure_ascii=False)
    return len(feats)


def write_kml(all_rows, path):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<kml xmlns="http://www.opengis.net/kml/2.2">', "<Document>",
             "<name>LibreRID</name>"]
    fixes_by_key = tracks([r for r in all_rows
                           if r["kind"] == "fix" and r["lat"] is not None])
    for i, (key, fixes) in enumerate(sorted(fixes_by_key.items())):
        color = _COLORS[i % len(_COLORS)]
        lines.append("<Folder>")
        lines.append(f"<name>{escape(key)} "
                     f"({fixes[0]['ts'][:10]})</name>")
        if len(fixes) >= 2:
            coords = " ".join(f'{f["lon"]},{f["lat"]},{f.get("alt") or 0}'
                              for f in fixes)
            lines.append("<Placemark><name>Track</name>"
                         f"<Style><LineStyle><color>ff{color[5:]}{color[3:5]}"
                         f"{color[1:3]}</color><width>3</width>"
                         "</LineStyle></Style>"
                         f"<LineString><coordinates>{coords}</coordinates>"
                         "</LineString></Placemark>")
        for f in fixes[-1:]:
            desc = (f"zuletzt: {escape(f['ts'])} · RX "
                    f"{escape(str(f.get('rx') or '?'))}")
            lines.append(f"<Placemark><name>letzte Position</name>"
                         f"<description>{desc}</description><Point>"
                         f"<coordinates>{f['lon']},{f['lat']},0</coordinates>"
                         "</Point></Placemark>")
        lines.append("</Folder>")
    for r in all_rows:
        if r["kind"] == "rf" and r.get("ev"):
            continue  # rf ohne Position: nicht kartierbar
    lines += ["</Document>", "</kml>"]
    with open(path, "w") as fh:
        fh.write("\n".join(lines))
    return len(fixes_by_key)


def write_csv(all_rows, path):
    fixes = [r for r in all_rows if r["lat"] is not None]
    cols = ["ts", "kind", "uas_id", "mac", "rx", "rssi", "lat", "lon",
            "alt", "spd", "dir", "st"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(fixes)
    return len(fixes)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", default="export", help="Zielordner")
    ap.add_argument("--days", type=int, default=0, help="nur N Tage (0 = alle)")
    ap.add_argument("--id", help="nur diese UAS-/Drohnenkennung")
    a = ap.parse_args()
    if not os.path.exists(a.db):
        sys.exit(f"DB nicht gefunden: {a.db}")
    con = sqlite3.connect(a.db)
    data = rows(con, a.days, a.id)
    if not data:
        sys.exit("Keine Daten im gewählten Zeitrum/Filter.")
    os.makedirs(a.out, exist_ok=True)
    stamp = dt.date.today().isoformat()
    geo = os.path.join(a.out, f"librerid-{stamp}.geojson")
    kml = os.path.join(a.out, f"librerid-{stamp}.kml")
    csvp = os.path.join(a.out, f"librerid-{stamp}.csv")
    nf = write_geojson(data, geo)
    nt = write_kml(data, kml)
    nc = write_csv(data, csvp)
    n_fix = sum(1 for r in data if r["kind"] == "fix")
    print(f"{len(data)} Ereignisse ({n_fix} Positionsfixe), "
          f"{nt} Track(s)")
    print(f"KML:    {kml}")
    print(f"GeoJSON: {geo}")
    print(f"CSV:    {csvp}")


if __name__ == "__main__":
    main()
