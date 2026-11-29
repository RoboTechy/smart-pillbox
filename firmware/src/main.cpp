// Step 1: one-compartment bench firmware. UNTESTED ON HARDWARE.
// Serial commands (115200): tare | calibrate <known_weight_g> | read | help
#include <Arduino.h>
#include <Preferences.h>
#include "config.h"
#include "filter.h"
#include "commands.h"
#include "hx711.h"

using namespace pillbox;

static Hx711 hx(PIN_HX_DOUT, PIN_HX_SCK);
static Preferences prefs;
static Calibration cal;

// One burst: BURST_SAMPLES readings, outliers rejected, mean returned.
static bool readBurst(BurstStats &s) {
  int32_t v[BURST_SAMPLES];
  hx.readRaw(v[0], HX_READY_TIMEOUT_MS);   // discard first sample after a gap (stale)
  for (int i = 0; i < BURST_SAMPLES; i++)
    if (!hx.readRaw(v[i], HX_READY_TIMEOUT_MS)) { Serial.println("ERR: HX711 timeout (wiring? RATE pin?)"); return false; }
  s = robustMean(v, BURST_SAMPLES, OUTLIER_K, MIN_SIGMA_COUNTS);
  return true;
}

static void loadCal() {
  prefs.begin(NVS_NAMESPACE, true);
  cal.offsetCounts = prefs.getFloat("offset", 0.f);
  cal.countsPerGram = prefs.getFloat("cpg", 0.f);
  prefs.end();
}
static void saveCal() {
  prefs.begin(NVS_NAMESPACE, false);
  prefs.putFloat("offset", cal.offsetCounts);
  prefs.putFloat("cpg", cal.countsPerGram);
  prefs.end();
}

static void doRead() {
  BurstStats s;
  if (!readBurst(s)) return;
  if (!cal.valid()) { Serial.printf("raw %.1f counts (sd %.1f, %d/%d) - not calibrated\n", s.mean, s.sd, s.used, s.total); return; }
  Serial.printf("%.2f g  (sd %.2f g, %d/%d samples)\n", cal.toGrams(s.mean), s.sd / fabsf(cal.countsPerGram), s.used, s.total);
}

static void handle(const char *line) {
  ParsedCmd p = parseCommand(line);
  BurstStats s;
  switch (p.cmd) {
    case Cmd::None: break;
    case Cmd::Tare:
      if (readBurst(s)) { cal.offsetCounts = s.mean; saveCal(); Serial.printf("tare ok, offset %.1f counts\n", s.mean); }
      break;
    case Cmd::Calibrate:
      if (readBurst(s)) {
        float d = s.mean - cal.offsetCounts;
        if (fabsf(d) < 100.f) { Serial.println("ERR: no load detected; tare empty, then place the known weight"); break; }
        cal.countsPerGram = d / p.arg; saveCal();
        Serial.printf("calibrated: %.3f counts/g\n", cal.countsPerGram);
      }
      break;
    case Cmd::Read: doRead(); break;
    case Cmd::Help: Serial.println("commands: tare | calibrate <known_weight_g> | read"); break;
    case Cmd::Bad: Serial.println("ERR: unknown/invalid command (try: help)"); break;
  }
}

void setup() {
  Serial.begin(115200);
  delay(500);
  hx.begin();
  loadCal();
  Serial.println(cal.valid() ? "calibration loaded from NVS" : "not calibrated: run tare, then calibrate <g>");
  Serial.println("commands: tare | calibrate <known_weight_g> | read");
}

void loop() {
  static char buf[48];
  static int n = 0;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') { buf[n] = 0; if (n) handle(buf); n = 0; }
    else if (n < int(sizeof(buf)) - 1) buf[n++] = c;
  }
}
