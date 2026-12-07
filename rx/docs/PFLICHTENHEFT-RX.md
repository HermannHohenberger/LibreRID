# Pflichtenheft-Entwurf: LibreRID-RX (v0, Diskussion)

> Zweck: Verbindlich machen, was LibreRID-RX können soll – abgeleitet aus
> realen Referenzgeräten (REB Guard, UA) statt aus Wunschdenken.
> Stand 06.12.2026. Diskussionsgrundlage, noch keine Zustimmung.
> Referenzdaten: reb-guard.com.ua (Produktdatenblätter, abgerufen 06.12.2026).

## 1. Referenz: Was echte Feldgeräte abdecken

REB Guard (ukrainischer Hersteller, Full-Stack, beliefert Einheiten) führt
passive Detektoren ("РЕР"/Виявлення) als eigene Produktfamilie:

| Gerät | Klassen | Bänder (MHz) | Reichweite | Bemerkung |
|---|---|---|---|---|
| **Yangol 1** | Pocket-Detektor | 750–1020 · 2400–2528 · 4900–6050 | ~500 m | 200 g, 15 h, 3 Schwellwerte, Log, USB |
| Yangol 2 | Video-Detektor | 1060–2200 · 3000–3500 · 4900–6100 | — | CVBS-Analogvideo, 3 Bänder |
| Yangol 3 | Video-Detektor | 840–2200 · 2700–4050 · 4860–6060 · 6000–7500 | — | 4 Bänder bis 7,5 GHz |
| Eclipse | Station | 900–2000 · 2500–7500 | 20–60 km | Funkpeilung, nicht Pocket-Klasse |

Yangol-1-Datenblatt (unser Benchmark):

- 125 × 55 × 45 mm, 200 ± 10 g, Alu, Gürtelclip
- 3 Bereiche mit getrennten Triggerschwellen (+ Auto-Anpassung)
- Alarm: Ton, Licht, Vibration; Event-Historie mit Frequenz + Pegel
- Abnehmbare SMA-Antennen, interner 2500-mAh-Akku, bis 15 h
- Hinweis des Herstellers: Falschalarme durch 2,4/5,8-GHz-Quellen in
  Ortschaften; nicht neben aktivem Störsender betreiben.

## 2. Was die Bandwahl uns verrät (Bedrohungs-Inventar)

| Band | Signale | Relevanz DACH-zivil |
|---|---|---|
| 433/316 | alte Fernsteuerungen, Billig-Telemetrie | gering (GUARD 7M deckt 200–1200 ab) |
| 750–1100 | **TBS Crossfire 868/915, Flysky, Hitec 900** | **hoch** – Lücke in v0 |
| 1060–1300 | FPV-Video Downlink (selten zivil) | niedrig |
| 2400–2528 | **ELRS/FrSky/DJI-Fernsteuerung, Telemetrie, BLE-RID (2402–2480), WiFi** | **hoch** (v0: nur RID) |
| 5725–5850 | **Analog-/HDZero-Video, DJI-Downlink** | **hoch** |
| 2700–3500, 6000–7500 | militärisch/Drohnen-Sonderbänder | nein |

Merksatz: **Steuerung sendet der Pilot, Video sendet die Drohne.**
Wer beides hört, erkennt Freund-Feind-Muster (Video da, keine eigene
Steuerung im Umkreis = fremde Drohne).

## 3. Abgrenzung (non-negotiable)

1. **Nur empfangen.** Kein Stören, kein Jamming, kein aktives Abfragen.
   (Jamming ist in DE/EU strafbar; unser rechtliches Fundament ist
   passiver Empfang.)
2. **Zivil.** Schutz der eigenen Person/Property, nicht Zielerfassung.
   Keine militärischen Use-Cases in Doku und Vermarktung.
3. **Offen.** Alles quelloffen; Gegenentwurf zur Closed-Field-Firmware
   (siehe Projekt-Claims).
4. **Datensparsam.** RF-Ereignisse sind personenbezogene Daten im Sinne
   der DSGVO; Retention + Zweckbindung wie im VPS-Rekorder umgesetzt.

## 4. Anforderungen (MoSCoW)

### M – Muss (v1 "Pocket-Frühwarnung")
- M1: BLE-RID-Empfang + Decode (IST-Zustand) – kooperative Drohnen,
  ntfy-Push mit Position.
- M2: Sub-GHz-RSSI-Stufe 868/915 MHz (T13, geplant): Alarm bei
  Crossfire/Flysky-Aktivität im Umkreis.
- M3: 5,8-GHz-RSSI-Stufe: Standard-5808-Videomodul mit Kanalscan +
  RSSI (Hardware haben wir teils schon; ~15 €).
- M4: Einstellbare, pro-Band-Schwellwerte + Auto-Lernmodus
  (Umgebungs-Rauschprofil) – direkt von Yangol 1 abgekupfert.
- M5: Alarm lokal (Summer/LED/Vibration optional) UND ntfy/Push.
- M6: Event-Log (Zeit, Band, Peak-RSSI, Kanal) auf dem Gerät, Export
  wie bisher (SQLite/KML).
- M7: Pocket-Klasse: < 250 g, Clip/Halter, USB-C-/Powerbank-Betrieb,
  Ziel ≥ 8 h Betrieb.

### W – Wunsch
- W1: 2,4-GHz-Breitband-RSSI mit FHSS-Erkennung (ELRS-Hopping-Muster
  ≠ WiFi-Muster); Reduktion der städtischen False-Positives.
- W2: Multi-RX-Betriebsart (MESH, Protokoll v1) → Kreuzpeilung
  grob (RSSI-Korrelation zweier Knoten).
- W3: Anbindung an Dashboard (E3) mit Live-Karte.
- W4: Kompass/Peilmodus (Richtantenne Yagi manuell schwenken,
  RSSI-Ton wie RDF-Standard).

### K – Kann / Zurückgestellt
- K1: 1,2-/3,3-GHz-Videodetektion (für Export-/Humanitär-Szenarien,
  in DACH zivil irrelevant).
- K2: Klassifikation per ML (Signalmuster im Basisband).
- K3: Display (Yangol 1 hat keines nötig – Handy übernimmt).

### X – Niemals
- X1: Jamming/Störung jeder Art.
- X2: Decodierung fremder Steuerungs-/Video-Inhalte (nur Energie-
  muster/Metadaten, kein Payload).
- X3: Personenbezogene Profilbildung über Zweckbindung hinaus.

## 5. Reichweiten-Erwartung (ehrlich)

Yangol 1: ~500 m, anpassbar (Hersteller angibt stark signal- und
umgebungsabhängig). Unsere Passive-Bänder liegen in ähnlicher
Größenordnung:
- Sub-GHz-CRSF: Link steht typisch > 1 km; passiver Nachweis ~ Sicht-
  verbindung, mit 50-mm-Dipol realistisch 300 m–1 km.
- 5,8-GHz-Video: stark visuell, 100–500 m realistisch.
- BLE-RID: wie gehabt 50–300 m.
Kein Gerät der Pocket-Klasse "sieht 20 km" – das ist Stationsklasse
(Eclipse) mit großen Antennen und Peilanzeige. Erwartungsmanagement
ist Teil des Produkts.

## 6. Hardware-Auswahl-Vorschlag (zur Diskussion)

| Baustein | Zweck | Kosten ca. |
|---|---|---|
| ESP32-S3 (IST) | RID-Decoder, Logik, WLAN/MQTT | 4 € |
| RFM868/SX1276 (T13) | Sub-GHz RSSI 868/915 | 5 € |
| RX5808-Klon o.ä. | 5,8-GHz-RSSI + Kanalscan | 15 € |
| Kleinkram (Piezo, LEDs, LiPo, USB-C) | M4–M7 | 10–15 € |

Ziel BOM Pocket-Gesamt < 50 € – bleibt unter Yangol-1-Klasse preislich,
und liefert zusätzlich RID-Decode + Vernetzung (die REB-Geräte stehen
lokal isoliert da).

## 7. Roadmap-Anschluss

- T13 (TESTROADMAP) = M2-Prototyp.
- NEU T14: 5,8-GHz-Modul-Bank (M3) – Banktest mit eigener Chupito+
  FPV-Sender: Alarm bei Video-Einschaltung, Reichweitenprofil.
- NEU T15: False-Positive-Kartographie (M4): Protokoll an 3 Orten
  (Wohnzimmer, Balkon Stadt, freies Feld) – Basis für Auto-Lern-
  Schwellwerte.
- Pflichtenheft nach T13/T14/T15 auf v1.0 ziehen (M/ W-Annahmen
  validiert).

## 8. Offene Punkte / Risiken

- 2,4-GHz-FHSS-Erkennung (W1) ist das physikalisch schwerste Stück;
  ggf. CC2500/CC1101-Prototyp statt ESP32-Bastelei.
- CESG/RED-Konformität eines DIY-Gehäuses klären, bevor "Produkt"
  gesagt wird (Empfang ist frei – Sender-/Bastelemissionen nicht).
- Export-Szenarien (K1) brauchen eigene Rechtsprüfung pro Land.
