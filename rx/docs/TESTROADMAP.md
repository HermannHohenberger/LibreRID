# LibreRID-RX Test-Roadmap (Stand 2026-12-05)

Grundprinzip jedes Tests: ntfy-Push aufs Handy ist das Live-Signal, die
Recorder-DB (`/var/lib/librerid/sightings.db`) ist der Beweis. Nach jedem
Flug: `/opt/librerid/export-sichten.sh --days 1` und Ergebnisse hier
eintragen (TESTPROTOKOLL.md).

## Phase 0 – Grundlagen (ERLEDIGT 2026-12-05)

- [x] Push-Kette seen/fix/gone live (2026-11-11, s. FELDBETRIEB-VPS.md)
- [x] Feldtest Chupito-Erkennung Fuchshügel (2026-11-13)
- [x] Recorder + SQLite + Export (KML/GeoJSON/CSV) live auf VPS (2026-12-05)
- [x] RF-Frontend v0 (E280-2G4T12S, RSSI) am RX bestückt

## Phase 1 – Boden/Bank-Tests (erster Feldtag, vor dem ersten Flug)

| # | Aufbau | Erwartung | Grenzfall / Ehrlichkeit |
|---|--------|-----------|--------------------------|
| T1 | Chupito TX an, GX15 aus (am Boden) | `seen` + `fix` (Push + DB) | RF sollte ruhig bleiben; einzelne RF-Hits durch BLE möglich und kein Fehler |
| T2 | Nur GX15 an (Copter TX aus) | `rf start`, später `rf end` | Kein `seen` – das ist die "stumme Drohne" im Miniformat |
| T3 | Beide an (Normalbetrieb) | Beide Meldearten, unabhängig voneinander | RF kann auch vom BLE-Sender selbst getriggert werden – Zuordnung unzulässig |
| T4 | Alles aus | Keine neuen Meldungen; `rf end` falls noch offen | Grundrauschen-Check: RF darf nicht dauerhaft anschlagen |

## Phase 2 – Feldflug mit Datenernte (Feldtag, inkl. Foto-Session)

| # | Aufbau | Erwartung / Abnahme |
|---|--------|---------------------|
| T5 | Kompletter Flugbetrieb, RX auf Stativ | `seen` -> `fix`-Folge -> `gone`; alles in DB |
| T6 | Gleicher Flug, parallel Drone-Scanner-App aufs Tablet | App-Track und eigene Fix-Folge grob deckungsgleich (Gegenprobe externe Referenz) |
| T7 | Nachflug: Export + KML in Google My Maps | Erster eigener Track sichtbar (Throttung 15 s / 80 m => 5 min Flug ≈ bis zu 20 Punkte) |
| T8 | Screenshot eigener Track + Feldfoto | Blog-Beweismaterial: "die schöne Karte macht jetzt mein eigener Empfänger" |

## Phase 3 – Fremddrohne & Reichweite (folgende Wochen)

- [ ] T9: Fremd-Copter mit aktivem BLE-RID (z. B. Mini-Serie) -> `seen` mit fremder ID.
      Datenschutz beachten: eigene Kennung im Klartext -> Verarbeitungs-Grundlagen
      (Speicherbegrenzung läuft, Zweck = eigene Liegenschaft/interessierte Öffentlichkeit)
- [ ] T10: Mavic ohne RID -> bewusst KEIN seen, idealerweise `rf` (Nicht-Kenner-Szenario dokumentieren)
- [ ] T11: Reichweiten-Vergleich BLE vs. RF-Frontend (wer schlägt weiter an?)
- [ ] T12: Funkloch-Verhalten: RX ohne Hotspot -> Zwischenspeichern? (heute: Meldungen fallen weg)

## Phase 4 – Produktisierung RX (nach Datenernte, Entscheidung E3)

- [ ] Live-Dashboard (Leaflet) auf VPS, liest SQLite
- [ ] Mehrere RX-Knoten (Mesh-Frage, Empfänger-ID ist schon jetzt in jeder Meldung)
- [ ] Alarm-Regeln (z. B. fremde ID länger als X über Grundstück)

## Offene Fragen an die Feldpraxis

1. Wie hoch ist die RF-Trefferrate bei echtem Flugbetrieb (ELRS-Hopping vs. Einkanal-RSSI)?
2. Liefert der fix-Strom aus der Luft genug Punkte für lesbare Tracks oder braucht
   `FIX_PUSH_S`/`FIX_MOVE_M` für Recording (statt Push) eine eigene, engere Spur?
3. Batterielaufzeit RX am Feldtag ohne Strom?
