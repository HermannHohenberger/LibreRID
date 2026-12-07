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
| T2 | Nur GX15 an (Copter TX aus) | **NICHTS erwartet** – Crossfire funkt 868 MHz, das 2,4-GHz-Frontend ist dafür taub | Nützlicher Negativtest: belegt die echte Bandlücke v0 |
| T3 | Beide an (Normalbetrieb) | `seen`/`fix` garantiert; RF allenfalls durch BLE-Selbststrahlung | Kein RF durch Crossfire – Zuordnung ohnehin unzulässig |
| T4 | Alles aus | Keine neuen Meldungen; `rf end` falls noch offen | Grundrauschen-Check: RF darf nicht dauerhaft anschlagen |

**Wissensstand 2026-12-05:** GX15 + Chupito = TBS Crossfire auf **868 MHz**.
Das RF-Frontend v0 (E280-2G4T12S) misst nur 2,4 GHz. Die eigene Fernsteuerung
ist für v0 also blind – bewusst so dokumentiert, nicht als Bug.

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
- [ ] T13: **868-MHz-Frontend** (Sub-GHz, z. B. SX1276/RFM868 als RSSI-Stufe):
      Crossfire ist in der FPV-Langszene verbreitet – ohne Sub-GHz bleibt die
      "unfreundliche" Halfte der Anlagen unsichtbar. Kandidat fur v1-Hardware.
      **Hochgestuft 2026-12-05:** nicht nur v1-Feature, sondern Schlusselstein des
      Pocket-Frühwarn-Gedankens (Sensor extern + Handy als Anzeige) –
      Begründung + Marktumfeld: Startup `docs/IDEEN-LANGE-LISTE.md`,
      Eintrag "Cherson-Test". Anforderungen: `docs/PFLICHTENHEFT-RX.md`.
- [ ] T14: **5,8-GHz-RSSI-Bank** (RX5808-Klon, Kanalscan + RSSI): Video-
      Downlink-Alarm (Pflichtenheft M3), Reichweitenprofil mit eigenem Sender.
- [ ] T15: **False-Positive-Kartographie** nach T13/T14: Rauschprofile an
      3 Orten (Zimmer / Balkon / Feld) als Basis fur Auto-Schwellwerte (M4).
- [ ] T16: **Meshtastic-Meldung** (M10): RX-Event per LoRa auf den
      privaten Kanal funken (Flugplatz-Paket-Pipeline als Blaupause),
      Empfang ueber HL02 -> docker01 -> ntfy pruefen. Datenschutz:
      nur Pseudonym + grobe Lage.
- [ ] T12: Funkloch-Verhalten: RX ohne Hotspot -> Zwischenspeichern? (heute: Meldungen fallen weg)

## Phase 4 – Produktisierung RX (nach Datenernte, Entscheidung E3)

- [ ] Live-Dashboard (Leaflet) auf VPS, liest SQLite
- [ ] Mehrere RX-Knoten (Mesh-Frage, Empfänger-ID ist schon jetzt in jeder Meldung)
- [ ] Alarm-Regeln (z. B. fremde ID länger als X über Grundstück)

## Offene Fragen an die Feldpraxis

1. Wie hoch ist die RF-Trefferrate bei echtem Flugbetrieb (ELRS-Hopping vs. Einkanal-RSSI)?
   Achtung: eigene Anlage ist Crossfire/868 -> fur RF-Treffer brauchte ein Testflug
   einen ELRS-Copter (2,4 GHz) als Besucher.
2. Liefert der fix-Strom aus der Luft genug Punkte für lesbare Tracks oder braucht
   `FIX_PUSH_S`/`FIX_MOVE_M` für Recording (statt Push) eine eigene, engere Spur?
3. Batterielaufzeit RX am Feldtag ohne Strom?
