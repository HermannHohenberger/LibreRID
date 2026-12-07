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
- M8: **Externe Antennen anschließbar** (Reichweiten-Modul): jede
  RF-Stufe (868 und 5,8 GHz) geführt auf Buchse im Gehäuse
  (SMA-U.FL-Pigtail), Antennen tauschbar: Peitsche (Standard) →
  Rundstrahl 5 dBi oder Richtung (Patch/Yagi) bei Bedarf. Kein
  Umbau, kein Öffnen. Vorbild: Yangol 1 mit abnehmbaren SMA-
  Antennen. Antennen selbst sind Zubehör, nicht BOM-Pflicht.
  Synergie: W4 (Peilmodus) braucht genau diese Buchsen.
- M9: **Peer-Warnung**: Sightings-Ereignisse gehen zusätzlich an
  definierte Empfänger (Nachbarn/Peers) – über bestehende Kanäle:
  teilbare ntfy-Abos, MQTT-Topic-Freigaben, Home-Assistant-Webhook.
  Datenschutz-Regel: weitergegeben werden nur Pseudonym + Zeit +
  RSSI/ungefähre Position, NIE Identitäten von Piloten; Retention
  wie auf dem VPS (90 d, Zweckbindung).
- M10: **Mesh-Knoten (Meshtastic-Betrieb)**: Der RX wird Absender im
  vorhandenen „Meshtastic Hofer Land"-Netz (Projekt
  `~/CLI-Projekte/Meshtastic`): HL01 = ThinkNode M6 Solar-Aussen,
  HL02 = Heltec V4.3 MQTT-Gateway, Flugplatz-Sniffer = bewaehrter
  Referenz-Absender. Zielkette wie im Anwesenheits-PRD:
  Ereignis -> LoRa privater Kanal -> HL02 -> docker01 -> ntfy.
  Firmware-seitig als Wiederverwendung der Flugplatz-Paket-Pipeline
  (lora_send.c/mesh_packet.c: eigene Meshtastic-Pakete mit PSK,
  ohne vollen Client-Stack). Vorbedingung M6-Log + freie UART/LoRa.

### W – Wunsch
- W1: 2,4-GHz-Breitband-RSSI mit FHSS-Erkennung (ELRS-Hopping-Muster
  ≠ WiFi-Muster); Reduktion der städtischen False-Positives.
- W2: Multi-RX-Betriebsart (MESH, Protokoll v1) → Kreuzpeilung
  grob (RSSI-Korrelation zweier Knoten).
- W3: Anbindung an Dashboard (E3) mit Live-Karte.
- W4: Kompass/Peilmodus (Richtantenne Yagi manuell schwenken,
  RSSI-Ton wie RDF-Standard).
- W5: **Behoerden-Meldeassistent**: aus einem Sighting erzeugt der RX
  einen vorformulierten Melde-Text (Zeit, Pseudonym, Ort, RSSI) zum
  bewussten Versand durch den Menschen (Polizei 110 NOTruf bleibt
  Sache des Nutzers; Modellfliegerverein/Platzwart/HBC per
  Mail-Vorlage).
  Grundsaetzlich KEIN automatisierter Versand an Behoerden –
  Falschalarmrisiko + rechtliche Verantwortung bleibt beim Menschen.

### K – Kann / Zurückgestellt
- K0: **Natives LoRa-Mesh** (eigener Flooding-Stack auf SX1262 ohne
  Meshtastic): zurueckgestellt – Meshtastic-Bruecke (M10) liefert den
  Nutzen frueher; eigener Stack nur, wenn Abhaengigkeit zum Problem
  wird. Duty-Cycle 868 (1 %) erlaubt ohnehin nur wenige Pakete/h.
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

## 6. Hardware-Auswahl (konkretisiert 06.12.2026, Einkaufsliste)

| Baustein | Zweck | Auswahl | Preis ca. |
|---|---|---|---|
| ESP32-S3 (IST) | RID-Decoder, Logik, WLAN/MQTT | vorhanden | 0 € |
| **ESP32-LoRa-V4-Board (ESP32-S3+SX1262, 868/915 vereinheitlicht)** | M2-Bank-Test T13: Sensorstufe mit OLED+RP-SMA, Events per UART an den bestehenden RX; Antennenbuchse = M8 gratis; kein Löten. **Vorhanden: HL02 (Heltec V4.3, laeuft als Meshtastic-MQTT-Gateway) und Flugplatz-Sniffer (V4.3) – beide im produktiven Dienst. Erst Reserve-Schublade pruefen, sonst bestellliste: diymore Amazon.de 29,98 € / hexaspot.com.** | ~30 € falls keine Reserve | 0–30 € |
| *Später (v1-PCB):* **EBYTE E22-900M22S** (SX1262) | M2-Integration auf eigener Platine (Modul ~3 € AliExpress); Adapterplatine braucht es NIE: Modul kommt direkt aufs PCB. Ticfox-Universaladapter passen NICHT (Modul = 22 Stempelkontakt-Pads ringsum, nicht 12-polig 3-reihig) | Datenblatt-geprüft 06.12. | ~3 € |
| IPEX-Antenne 868 MHz | M2-Modul hat U.FL | — | 3 € |
| **RX5808A-Modul mit RSSI-Pin** | M3: 5,8 GHz; **analoger RSSI-Ausgang 0–3,3 V direkt an ESP32-ADC**, Kanalscan per SPI (rx5808-pro-Diversity-Bibliothek bewährt). Kauf: Amazon.de zeitweise ausverkauft -> **AliExpress „RX5808A" (liefert DE, ~10 €, 2–3 Wo.)**; Premium-Alternative: ImmersionRC RC832 s2 mit RSSI-Ausgang (~25 €). −90 dBm typ. | AliExpress/FPV-Händler | 10–25 € |
| 5,8-GHz-Dipol U.FL/SMA | M3-Antenne | — | 5 € |
| **Vorhanden: rapidFIRE-Goggle-Modul** | Überbrückung T14/T15 MANUELL: eingebauter Spektralanalysator + Band-Scan + RSSI, hostbar in Fat-Shark-Dominator-brille. Kein RSSI-Pin/keine dokumentierte serielle Schnittstelle -> NICHT als M3-Bauteil geeignet, wohl aber als Referenz-/Debug-Empfänger (Gegenprüfung wie OpenDroneID-Geiger) | im Besitz | 0 € |
| Piezo, LEDs, LiPo, USB-C | M4–M7 | — | 10–15 € |

BOM Pocket-Gesamt: **~25–45 €** (Ziel < 50 € bleibt) + M8-Zubehör:
2x U.FL-auf-SMA-Pigtail mit Gehäuse-Durchführung (~6 €, damit die
Antennenbuchsen-Anforderung M8 ab Module-Bestückung mitgedacht ist).
Bewusst NICHT: ganz billige 8-Kanal-RX5808-Klone ohne RSSI-Pad;
E22P-Varianten mit 22–30-dBm-PA (Sendeleistung brauchen wir nicht,
Empfang zählt). Aufbau T13: **Heltec-V3-Referenzboard** statt
Adapterplatine (Entscheidung revidiert 06.12., nachdem der Ticfox-
Set-Footprint als unpassend geprüft war: 3-reihige 12-Pin-Adapter
passen nicht zum randständigen 22-Pad-Stempelkontakt-Footprint des
E22; E22-Modul direkt aufs v1-PCB).

## 7. Roadmap-Anschluss

- T13 (TESTROADMAP) = M2-Prototyp.
- NEU T14: 5,8-GHz-Modul-Bank (M3) – Banktest mit eigener Chupito+
  FPV-Sender: Alarm bei Video-Einschaltung, Reichweitenprofil.
- NEU T15: False-Positive-Kartographie (M4): Protokoll an 3 Orten
  (Wohnzimmer, Balkon Stadt, freies Feld) – Basis für Auto-Lern-
  Schwellwerte.
- NEU T16: **Meshtastic-Bruecke (Banktest, M10)**: RX-Event als
  Kurztext per USB-Serial an Meshtastic-Node; Reichweite +
  Flooding-Verhalten im echten Mesh testen (nur mit eigenen Nodes!).
- Pflichtenheft nach T13/T14/T15 auf v1.0 ziehen (M/ W-Annahmen
  validiert).

## 8. Offene Punkte / Risiken

- **Entscheidung 06.12.2026:** W1 (2,4-GHz-FHSS-Erkennung) bleibt
  WUNSCH, kein Prioritäts-Experiment. M2+M3 werden beschafft.
  T13-Aufbau: **ESP32-LoRa-V4-Board (868, diymore)** als Referenz-
  Sensorstufe (Adapterplatine revidiert – Ticfox-Footprint unpassend,
  siehe §6; V4.3-Revision beim Händler erfragen).
  M8 Antennenbuchse ergänzt (Reichweiten-Modul per Antennentausch).
- **Entscheidung 06.12.2026 (Abend):** Peermeldung + Mesh-Knoten
  werden Anforderungen (M9/M10, Behoerden-Meldeassistent W5).
  Architektur: Meshtastic-BRUECKE statt eigener LoRa-Mesh-Stack
  (K0) – wiederverwendbarer Stack, Community-Mesh, Verschluesselung gratis.
- 2,4-GHz-FHSS-Erkennung (W1) ist das physikalisch schwerste Stück;
  ggf. CC2500/CC1101-Prototyp statt ESP32-Bastelei.
- CE/RED-Konformität eines DIY-Gehäuses klären, bevor "Produkt"
  gesagt wird (Empfang ist frei – Sender-/Bastelemissionen nicht).
- Export-Szenarien (K1) brauchen eigene Rechtsprüfung pro Land.
