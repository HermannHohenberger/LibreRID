# LibreRID-RX Testprotokoll

Laufende Test- und Feldversuche des RX-Knotens (s3-01). Einzelne Einträge chronologisch; Details zu Setup/Fehlerbehebung: `FELDBETRIEB-VPS.md`.

| Datum | Ort | Szenario | Ergebnis | Nächste Aktion |
|-------|-----|----------|----------|----------------|
| 2026-11-11 | Home / VPS | End-to-End: Test-Sichtung → MQTT → ntfy-Push | ✅ bestanden (Push auf iPhone) | Realtest Chupito |
| 2026-11-12 | Home | Chupito (RID an) vs. DJI Mavic ohne RID | ✅ Chupito erkannt + ID; Mavic bewusst nicht erkannt (Grenze BLE-RID, s. PROJEKT.md) | Feldtest am Modellflugplatz |
| 2026-11-13 | Modellflugplatz Fuchshügel | Feldtest: Chupito am Boden, RX über iPhone-Hotspot | ✅ Chupito im Feld erkannt; RX automatisch mit iPhone-Hotspot verbunden; ✅ Meldung in ntfy angekommen | **Erkennung, wenn Chupito in der Luft ist** |
| 2026-11-20 | Home | SDR-Zweig (6e): Reserve-S3 (MAC …b3:50) geleert, ESP-SDR-Firmware 3ab3b65b (Build 16.11.) geflasht, Kommando-Check über UART0@2M; danach nativer USB: Continuous-Spektrum **gelesen** (1876 Frames/15 s, SPEC 2048 Bins @80 MS/s), Spektrum+Waterfall-PNG via `.tools/sdr_scan.py` (Mapping aus offiziellem Viewer: Anzeige[j]=Bins[(n/2−j)%n], dBFS=code/2−84.3; FREQ nur ganzzahlig!) | ✅ durchgängige Kette Antenne→PNG; 2,4-GHz-Band voll sichtbar (Wi-Fi-Blöcke, FHSS-Striche), Floor ≈ −69 dBFS | **Scan bei fliegender Drohne** (Chupito + Mavic ohne RID) vs. Baseline `kalibriert_2437.png` |
| 2026-11-27 | Home | RF-Frontend v0 Bring-up: E280-2G4T12S solo an CH340G-Adapter (5V→UCC, GND, TXD/RXD kreuz; M0=3V3, M1=GND, M2=3V3 → RSSI-Modus) | ✅ Modul live: 1 Byte/100 ms bei **9600 Baud** (NOT 115200 — dort nur 0x00-Framing-Müll); Byte signed interpretiert: Floor −106 dBm, Events bis −81 dBm; Lauscher `.tools/rssi_sniff.py 9600`. **BelastungstestGX15/ELRS an:✅ spikes bis −51 dBm (Floor −110), ~40 Events/15 s — RC-Link sicher erkennbar.** **Futaba-T-FHSS-Sender an:✅ erkennbar, aber ~10× dünnere Ereignisrate (3 Spikes/20 s, max −59 dBm) → Firmware-Schwelle pro Protokoll-Clustern (Rate+Peakhöhe), Fenster mind. 10 s.** **Spektrum DSMX (MultiPro-Modul im GX15):✅ erkannt; ~12 Spikes/20 s, max −68 dBm → Dichte liegt zwischen ELRS (50/20s) und Futaba (3/20s), alle 3 Protokolle sicher über Floor (−105…−110).** **Abend 2 — Firmware v0 aufs ESP32 gelötet & live: rf-Event (start/end, Hits, Peak, Dauer) läuft E280→S3→MQTT/TLS→VPS durch (GX15: start −52, end nach 45 s, 8 Hits, Peak −46). Wichtige Erkenntnisse: (1) Vergleichsrichtung dBm (Hit = weniger negativ!), (2) ESP-Eigen-WLAN saturiert das Nachbarmodul (Rohwerte bis +120) → Trefferband −60…−25 dBm + Hold nur für valide Hits, (3) Config.h-Werte überschreiben Modul-Defaults (beide pflegen!), (4) Boot-Framing-Müll ≤−120 filtern.** Stolpersteine: USB-Weg über Hub blieb tot (Billboard), 3V3-Kurzschluss-Theorie M0/M1/M2-Brücke (adapter verschwand bei M0/M2-Beschaltung; nach Fix sauber) | VPS-Brücke: ntfy-Push-Text für t=rf ergänzen (`rx/tools/vps_ntfy_bridge.py`, Deploy via Hermann); raeumliche Entkopplung E280-Antenne<->ESP (Koax-Piggy) testen; Distanzserie; danach Schwelle verfeinern |

## Notizen 2026-11-13 (Fuchshügel)

- Erstes Feldszenario erfolgreich: Chupito im Feld erkannt.
- Automatische Hotspot-Verbindung mit iPhone hat funktioniert (kein manueller Eingriff).
- Meldung kam als ntfy-Push an.
- **Nächste Aktion:** Erkennungsreichweite/-zuverlässigkeit testen, wenn der Chupito **in der Luft** ist.
