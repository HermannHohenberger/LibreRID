// LibreRID-RX Konfiguration – hier SSID/Passwort/MQTT eintragen.
// Hinweis Feldeinsatz: Der RX verbindet sich in den Handy-Hotspot (Betriebsfall A).
// Zu Hause: Heim-WLAN. Es werden bis zu drei Netze der Reihe nach probiert.
#pragma once

#define RX_NAME "s3-01"  // Empfänger-Kennung in allen MQTT-Events

// ---- Netze (Reihenfolge = Priorität) ----
static const char *WIFI_SSIDS[] = {
    "HEIMWLAN-SSID",      // zu Hause
    "HANDY-HOTSPOT-SSID", // Flugplatz / Feld
};
static const char *WIFI_PASSES[] = {
    "HEIMWLAN-PASSWORT",
    "HOTSPOT-PASSWORT",
};
constexpr int WIFI_NETWORKS =
    sizeof(WIFI_SSIDS) / sizeof(WIFI_SSIDS[0]);

// ---- MQTT ----
#define MQTT_HOST "192.168.4.100" // Mosquitto auf dem HomeLab
#define MQTT_PORT 1883
#define MQTT_USER ""              // leer = anonym
#define MQTT_PASS ""
#define MQTT_TOPIC_PREFIX "librerid/" // Thema: librerid/<RX_NAME>

// ---- Verhalten ----
#define PUBLISH_FIX_INTERVAL_MS 1000  // Lage-Fix je Drohne max. 1x/s
#define TABLE_EXPIRY_MS (60 * 1000)   // Eintrag gilt als verschwunden
#define HEARTBEAT_INTERVAL_MS (30 * 1000)
#define SCAN_REPORT_INTERVAL_MS (10 * 1000) // serieller Status, wenn Ruhe ist

// ---- RF-Frontend v0 (E280-2G4T12S, RSSI-Modus) ----
#define RF_ENABLE 1
#define RF_PIN_M0 15              // M0 -> 3V3-Pegel (Modus 101)
#define RF_PIN_M1 16              // M1 -> GND-Pegel
#define RF_PIN_M2 7               // M2 -> 3V3-Pegel
#define RF_PIN_UART_RX 18         // ESP RX <- Modul TXD
#define RF_PIN_UART_TX 17         // ESP TX -> Modul RXD
#define RF_SPIKE_DBM -60          // Treberschwelle (Floor ~ -105…-110)
#define RF_WINDOW_MS 10000        // Trefferfenster
#define RF_HITS_MIN 2             // davon >= in Fenster => rf-Event
#define RF_HOLD_MS 30000          // Event zu, wenn so lange kein Treffer
