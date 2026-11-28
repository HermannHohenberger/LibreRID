// RF-Frontend v0: E280-2G4T12S im RSSI-Modus als RC-Link-Energiemelder.
// Das Modul liefert 1 Byte/100 ms (signed dBm) bei 9600 Baud. Wir zählen
// Spikes über einer Schwelle und melden bei Trefferdichte ein rf-Event
// (start/end) per Callback — Dekodierung findet nicht statt (legal by design).
#pragma once
#include <Arduino.h>

// Emit-Signatur wie main.cpp: übernimmt serielle JSON-Zeile + MQTT.
typedef void (*RfEmitFn)(const char *json);

void rf_init(RfEmitFn emit);
void rf_update();            // nicht-blockierend, in jedem loop()-Durchlauf
uint32_t rf_event_count();   // abgeschlossene rf-Events seit Boot (für hb)
