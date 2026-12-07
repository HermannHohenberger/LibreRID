# LibreRID-RX (Knoten v0)

**Status:** EXPERIMENT
**Bereich:** Privat (Entwicklung)
**Fokus (jetzt):** Gesamtstrecke LIVE: RX s3-01 empfängt Chupito per Bluetooth-RID, sendet über WLAN/MQTT zum VPS-Broker, ntfy-Brücke pusst auf Hermanns iPhone (rid-ntfy.hoferland.eu). Reparatur 2026-11-11 dokumentiert in docs/FELDBETRIEB-VPS.md, Abschnitt 7. Feldtest Fuchshügel bestanden (2026-11-13, s. docs/TESTPROTOKOLL.md). Nächste Schritte: Erkennung Chupito in der Luft, dann RF-Frontend v0 (SX1280, siehe BESTELLUNG.md).
**Blockade:** -
**Zuletzt angefasst:** 2026-11-13 – Feldtest Modellflugplatz Fuchshügel bestanden: Chupito im Feld erkannt, automatisch mit iPhone-Hotspot verbunden, ntfy-Meldung angekommen. Nächste Aktion: Erkennung wenn Chupito in der Luft ist.

## Wozu existiert das?

Passiver Remote-ID-Empfänger als Keimzelle des Groundstack: erst eigene Chupito
(LibreRID-TX) sehen und Überflüge des eigenen Grundstücks protokollieren
(„Liegenschaftswache"), später Mesh und mehr Erkennungsstufen.

## Erkennungsstufen & Grenzen (Stand 2026-11-12)

Der v0-RX ist ein reiner **Bluetooth-RID-Sniffer**. Was er hört und was nicht,
wurde am 2026-11-12 zuhause verifiziert (Chupito ✅, DJI Mavic ohne RID ❌ —
erwartetes Verhalten, kein Bug):

| Signal | v0 (BLE-RID) | v0 + E280 (RSSI-Sweep) |
|--------|:---:|:---:|
| Chupito / LibreRID (BLE-RID) | ✅ erkannt + ID | ✅ als Energie |
| ELRS-Drohne (RC-Signal, kein RID) | ❌ | ✅ als Energie, ohne ID |
| Crossfire-Drohne (868 MHz, kein RID) | ❌ | ❌ – anderes Band (v1-Kandidat Sub-GHz-Frontend) |
| DJI Mavic ohne RID | ❌ | ✅ als Energie, ohne ID |
| DJI mit EU-RID per BLE (z. B. Mini-Serie) | ✅ | — |
| DJI-RID per WiFi-Aware (Mavic-Serie) | ❌ (anderer Funkpfad) | ⚠️ allenfalls als Energie |

Drei Gründe, warum eine Mavic unsichtbar bleiben kann:
1. **RID ausgeschaltet** (DJI Fly App) oder keine Registrierungsnummer hinterlegt →
   es wird gar nichts gesendet.
2. **WiFi-Aware statt Bluetooth**: Die großen Mavics senden EU-RID meist als
   WiFi-Broadcasts — für einen BLE-RX prinzipiell nicht hörbar.
3. **Sendebedingungen**: je nach Modell/Firmware sendet RID oft erst ab Flug
   bzw. Motorstart, nicht schon beim Einschalten am Boden.

Festhalten: Der RSSI-Sweep mit E280 (RF-Frontend v0, Bestellung läuft) ist die
Stufe, die auch **nicht-kooperative Signale ohne RID** zumindest als Funkenergie
meldet — Lücken wie die stumme Mavic schließt also die nächste Ausbaustufe,
nicht ein Fehler in der jetzigen Erkennungslogik.

## Wo ist was?

- Konzept v0: `docs/KONZEPTION.md` (Architektur, Hardware-Matrix, Demo-Plan, Rechtsrahmen)
- **Pflichtenheft-Entwurf v0: `docs/PFLICHTENHEFT-RX.md`** (Pocket-Frühwarnung; Benchmark REB Guard Yangol 1; MoSCoW, Non-Goals: kein Jamming)
- Firmware: wird `firmware/` (ESP-IDF, BLE-Scan + WiFi-Monitor + opendroneid-core-c)
- Server/Dashboard: wird `server/` (MQTT-Ingest, SQLite, Leaflet)

## Wieder rein kommen

0. Test-Roadmap mit allen anstehenden Tests: `docs/TESTROADMAP.md`
1. `docs/KONZEPTION.md` lesen (Entscheidungspunkte E1–E3 oben)
2. TX als Testsender: `../tx/` (README verdrahtet Chupito)
3. Referenz-Geiger zum Gegenprüfen: OpenDroneID `receiver-android` aufs Handy

## Offene Enden

- [x] E1: ESP32-Typ im Regal geklärt – gemessen 2026-11-10: ESP32-S3 rev v0.2, 8 MB PSRAM, BT5 LE (Pfad B)
- [ ] Routen-Speicherung + Kartenansicht (Dashboard): Recorder + Export **live auf
      dem VPS** (2026-12-05, Service `librerid-recorder`, SQLite mit 90 Tagen
      Retention, `export-sichten.sh` -> KML/GeoJSON/CSV, End-to-End getestet).
      Betrieb + Neubaubefehle: `docs/FELDBETRIEB-VPS.md` Abschnitt 8.
      Offen: Live-Dashboard (E3) und eigenständige Kartenansicht;
      erste echte Daten kommen mit dem nächsten Feldflug.
      Achtung Kommunikation: RX meldet bislang nur „Drohne erkannt“ per
      ntfy; die in Blogbeiträgen gezeigten Routen-Screenshots stammen aus der kostenlosen
      Drone-Scanner-App (Dronetag). Nie als eigene Aufzeichnung darstellen –
      Formulierung in beiden Blogposts am 05.12. korrigiert.
- [ ] E3: Dashboard-Stack wählen (Empfehlung Python)
- [ ] MQTT-Broker-Topic-Design (`rid/<empfaenger>` auf dem HomeLab)
- [ ] Nach go: Portieren aus dem Startup-Trichter in dieses Repo ist erledigt – dieses hier ist fortan der Produktordner

## Entscheidungen (nur die teuren)

- 2026-11-08 – Ein Repo „LibreRID", zwei Stränge tx/ und rx/ – geteiltes Protokoll, geteilte Story; Ausgliederung von rx bleibt möglich.
- 2026-11-08 – RX wohn_t im LibreRID-Repo (nicht neues Projekt „RidNode") – der Trichter bleibt dünn.
