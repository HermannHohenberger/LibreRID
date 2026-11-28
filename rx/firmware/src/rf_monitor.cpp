#include "rf_monitor.h"
#include "config.h"

// Messwerte Bring-up 2026-11-27 (TESTPROTOKOLL): Floor −105…−110 dBm,
// ELRS-Peaks bis −51, DSMX bis −68, T-FHSS bis −59 (seltener).
// Schwelle −90 = >15 dB Abstand zum Floor; Fenster 10 s, 2 Treffer
// (T-FHSS sendet ~10x dünner als ELRS, siehe Protokoll).

#ifndef RF_ENABLE
#define RF_ENABLE 1
#endif

#if RF_ENABLE

#ifndef RF_SPIKE_DBM
//重要: eigene ESP-WiFi-TX saturiert den Nachbarn (+30 Rohwerte gemessen).
// Schwelle muss ueber der realen Sender-Saette liegen (Desk: GX15 -51,
// DSMX -68, T-FHSS -59) und unter Selbst-Sättigung. -65 = Kompromiss;
// echte Trennung kommt spaeter via raeumlicher Entkopplung (Koax/Kabel).
#define RF_SPIKE_DBM -60
#endif
#ifndef RF_SAT_DBM
// Naefelder-Selbststoerung (ESP-WiFi direkt am Modul) saturiert bis ~0 dBm.
// Signale ueber dieser Obergrenze sind physikalisch nur Eigeneinstrahlung.
#define RF_SAT_DBM -25
#endif
#ifndef RF_WINDOW_MS
#define RF_WINDOW_MS 10000
#endif
#ifndef RF_HITS_MIN
#define RF_HITS_MIN 2
#endif
#ifndef RF_HOLD_MS
#define RF_HOLD_MS 30000  // Event bleibt offen, solange 30 s nachtrefft
#endif

static RfEmitFn s_emit = nullptr;
static uint32_t s_bytes = 0, s_spikes = 0, s_events = 0;
static int8_t s_floor = 0;  // langsamem Mindestwert (2-Punkt-EWMA genügt hier)
static int8_t s_recent_max = -128;  // höchster Messwert seit letzter Diag-Ausgabe

// Ring mit Spike-Zeitstempeln fürs rollende Fenster.
static uint32_t s_ring[64];
static int s_ring_n = 0;
static uint32_t s_ring_i = 0;

// Aktueller (offener) Event-Zustand.
static bool s_active = false;
static bool s_ev_open_announced = false;
static uint32_t s_ev_start = 0, s_ev_last = 0;
static uint32_t s_ev_hits = 0;
static int8_t s_ev_max = 127;  // "bester" (höchster) RSSI im Event

static void push_hit(uint32_t now) {
    s_ring[s_ring_i] = now;
    s_ring_i = (s_ring_i + 1) % 64;
    if (s_ring_n < 64) s_ring_n++;
}

static int hits_in_window(uint32_t now) {
    int n = 0;
    for (int i = 0; i < s_ring_n; i++)
        if (now - s_ring[i] <= RF_WINDOW_MS) n++;
    return n;
}

static void emit_event(const char *ev, uint32_t now) {
    char buf[224];
    snprintf(buf, sizeof(buf),
             "{\"t\":\"rf\",\"rx\":\"%s\",\"ev\":\"%s\",\"hits\":%lu,"
             "\"rssi\":%d,\"floor\":%d,\"win_ms\":%d,\"up_ms\":%lu}",
             RX_NAME, ev, (unsigned long)s_ev_hits, (int)s_ev_max,
             (int)s_floor, RF_WINDOW_MS,
             (unsigned long)(s_active ? now - s_ev_start : 0));
    if (s_emit) s_emit(buf);
}

void rf_init(RfEmitFn emit) {
    s_emit = emit;
    pinMode(RF_PIN_M0, OUTPUT);
    pinMode(RF_PIN_M1, OUTPUT);
    pinMode(RF_PIN_M2, OUTPUT);
    // RSSI-Modus: M2=1, M1=0, M0=1 — wird beim Power-on gelesen, daher
    // einmal explizit setzen (Modul hängt evtl. schon an Strom).
    digitalWrite(RF_PIN_M2, HIGH);
    digitalWrite(RF_PIN_M1, LOW);
    digitalWrite(RF_PIN_M0, HIGH);
    Serial1.begin(9600, SERIAL_8N1, RF_PIN_UART_RX, RF_PIN_UART_TX);
    Serial.println("rf: E280 RSSI-Modus aktiv (M=101, 9600 8N1)");
}

void rf_update() {
    uint32_t now = millis();

    while (Serial1.available()) {
        int8_t dbm = (int8_t)Serial1.read();
        s_bytes++;
        if (dbm > s_recent_max) s_recent_max = dbm;
        // Framing-Muell beim Boot (<= -120 oder >= 0) nie in die Statistik.
        if (dbm > -120 && dbm < 0) {
            if (dbm < s_floor || s_floor == 0) s_floor = dbm;
            else if (dbm > s_floor + 2 && s_bytes % 100 == 0) s_floor = dbm;
        }

        // Hit = hoeher als Schwelle, aber unterhalb der Selbst-SAettigung
        // (Rohwert >= 0 = uebersteuert, meist eigene ESP-WiFi-TX in Nachbarschaft).
        if (dbm > RF_SPIKE_DBM && dbm < RF_SAT_DBM) {
            s_spikes++;
            push_hit(now);
            if (!s_active && hits_in_window(now) >= RF_HITS_MIN) {
                s_active = true;
                s_ev_start = now;
                s_ev_hits = 0;
                s_ev_max = -128;
                s_ev_open_announced = false;
            }
            if (s_active && dbm < 0) {  // Rohwerte >= 0 = Selbst-Saettigung,
                s_ev_last = now;        // zaehlen nicht als Treffer/Hold
                s_ev_hits++;
                if (dbm > s_ev_max) s_ev_max = dbm;
                // "start" je Event nur einmal, dann bis zum "end" Ruhe
                // (Push-Throttling passiert zusätzlich auf der VPS-Brücke).
                if (!s_ev_open_announced) {
                    s_ev_open_announced = true;
                    emit_event("start", now);
                }
            }
        }
    }

    if (s_active && now - s_ev_last > RF_HOLD_MS) {
        emit_event("end", now);
        s_active = false;
        s_events++;
    }
}

uint32_t rf_event_count() { return s_events; }

// Diagnosezeile für main.cpp (10-s-Takt dort).
extern void rf_diag() {
    Serial.printf("[rf] bytes=%lu spikes=%lu events=%lu floor=%d recent_max=%d "
                  "active=%d hits_win=%d\n",
                  (unsigned long)s_bytes, (unsigned long)s_spikes,
                  (unsigned long)s_events, (int)s_floor, (int)s_recent_max,
                  (int)s_active, hits_in_window(millis()));
    s_recent_max = -128;
}

#else  // RF_ENABLE == 0

void rf_init(RfEmitFn emit) { (void)emit; }
void rf_update() {}
uint32_t rf_event_count() { return 0; }
void rf_diag() {}

#endif
