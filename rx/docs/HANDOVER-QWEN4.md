# LibreRID – Sessions-Handover (Qwen4-Start, 07.12.2026)

Dies ist der kompakte Projektstand für eine neue Agent-Session.
Ausführlich: `PFLICHTENHEFT-RX.md`, `TESTROADMAP.md`, `PROJEKT.md`, `FELDBETRIEB-VPS.md`.

## Projekt-Kern
LibreRID = offene, zivile Drohnen-Erkennung ohne Hersteller-Cloud.
TX: ESP32 am INAV-FC sendet BLE Remote ID (BLE4+5 LR gleichzeitig) auf
TBS Chupito. RX: ESP32-S3 empfängt BLE-RID, meldet per MQTT→VPS→ntfy.
Repo: `~/CLI-Projekte/LibreRID` (GitHub public, main = `c17a536` + Blog-Repos separat).

## Live-Status (Stand 07.12.)
- Blog-Post 1 „LibreRID: Drohnen-Kennung ohne Hersteller-Cloud" live (korrigiert:
  RX zeichnet NICHTS auf, Kartenfoto = Dronetag Drone Scanner App).
- Blog-Post 2 „Der Remote-ID-Irrtum" So 06.12. abends live gegangen; Foto
  (Chupito+ESP32+iPhone mit ntfy-Pushes, ntfy-Topic gepixelt) als Hero.
  Polizei-Satz nach ChatGPT-Review entschärft. Repo: `WebSites/Hermann-Hohenberger-Blog`.
- LinkedIn-Post (54k+ Impressionen beim ersten) beantwortet: ESP32-Kommentar,
  Rechts-Einwand; Irrtum-Post-Text final abgestimmt (Link im ersten Kommentar).
- VPS: Docker `librerid-bridge` + `librerid-recorder` (SQLite, 90 d Retention),
  `export-sichten.sh --days N` → KML/GeoJSON/CSV. End-to-End getestet.
  VPS-Zugriff: Hermann führt Befehle selbst aus, IMMER 1 Befehl pro Nachricht.

## Was heute (06./07.12.) entstanden ist
- `rx/docs/PFLICHTENHEFT-RX.md` v0: MoSCoW M1–M10 / W1–W5 / K0–K3 / X1–X3.
  Benchmark = REB Guard Yangol 1 (Pocket-Detektor, 3 Bänder, ~500 m, 15 h).
  Non-Goals fix: X1 kein Jamming, X2 kein Payload-Decode, X3 keine Profile.
- M9 Peer-Warnung (Nachbarn/Buddies via ntfy-Abo/MQTT/HA).
- M10 Mesh = vorhandene „Meshtastic Hofer Land"-Kette
  (`~/CLI-Projekte/Meshtastic`): HL01 ThinkNode M6 Solar, HL02 Heltec V4.3
  MQTT-Gateway, Flugplatz-Sniffer (eigene PSK-Paket-Pipeline lora_send.c/
  mesh_packet.c = Blaupause). Kette: Ereignis→LoRa→HL02→docker01→ntfy.
- T14/T15/T16 in `rx/docs/TESTROADMAP.md` ergänzt (T13 = Sub-GHz-Frontend,
  Schlüsselstein Pocket-Frühwarnung).

## Beschaffungsstand
- 868-Frontend T13: V4-Board (ESP32-S3+SX1262) nur kaufen, wenn die
  Reserve-Schublade kein LoRa-Board hergibt. HL02 + Flugplatz-Sniffer sind
  V4.3, aber im produktiven Dienst.
- 5,8-GHz M3: RX5808A mit RSSI-Pin (AliExpress ~10 €, oder ImmersionRC
  RC832 s2 ~25 €). Amazon/megadron fallen aus (ausverkauft / kein DE-Versand).
- rapidFIRE-Goggle-Modul VORHANDEN: Referenz-/Übergangs-Spektralanalysator
  für manuelles T14/T15 (kein RSSI-Pin → kein Produktbauteil).
- Ticfox-Adapterplatinen: abgelehnt (Footprint passt nicht zu E22-Stempelkontakten).

## Wichtige Erkenntnisse & Regeln
- ESP32 allein kann KEIN 868 — immer SX12xx-Frontend nötig (V4-Board/E22).
- GX15/Chupito = TBS Crossfire 868 MHz (nicht ELRS). RF-Frontend v0 (2,4 GHz)
  ist dafür taub = bewusster Negativtest T2.
- Ehrlichkeit: RX meldet nur „Drohne erkannt" per ntfy; Routen-Aufzeichnung
  war Dronetag-App — niemals anders darstellen.
- Cherson-/Pocket-Frühwarn-Idee: im Startup-Trichter, nicht im Blog vermengen.
- ntfy-Topic-Rotation auf VPS steht als Empfehlung aus (war auf Fotos sichtbar,
  jetzt gepixelt; Topic = Passwort, Rotation ~2 min).
- Blog-Repo: NIEMALS pushen (origin=Template). Deploy nur nach Freigabe:
  `printf 'j\n' | ./scripts/deploy.sh`. Bild-Originale NIE unter public/
  (Fall 06.12.: ntfy-Topic-Leak, 2 min online, gefixt, Archiv: image-originals/).
- LinkedIn: keine Emojis.

## Nächste Schritte (priorisiert)
1. Schublade prüfen: drittes LoRa-Board vorhanden? Sonst V4 (~30 €) +
   RX5808A (AliExpress) bestellen.
2. T13-Skelett: RadioLib CAD-Sniffer auf SX1262 (V4-Board), GX15 als
   868-Impulsgeber am Schreibtisch.
3. T14 manuell schon jetzt machbar: rapidFIRE in Dominator-Brille,
   Chupito-Videosender, RSSI/Spektrum ablesen (Brillenmodell klären!).
4. T15 Rauschprofile (Zimmer/Balkon/Feld) → Auto-Schwellwerte M4.
5. T16 Meshtastic-Meldung: Flugplatz-Paket-Pipeline auf Sighting-Event
   adaptieren (nur Pseudonym + grobe Lage).
6. Wetterabhängig: Feldflug T5–T8 + Foto (Drohne+Tablet+Hermann mit GX15+Brille).
7. Optional Follow-up-LinkedIn-Post: Resonanz Irrtum-Artikel + Repo-Link.
