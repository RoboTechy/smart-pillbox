// Smart pillbox hub firmware - weight pipeline with IMU gating.
// UNTESTED ON HARDWARE. Logic in counting.h is unit-tested on host (make -C firmware test).
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include "pins.h"
#include "counting.h"

using namespace pillbox;

static Adafruit_MPU6050 imu;
static StabilityGate gate;
static Compartment slots[MAX_SLOTS];
static bool slotPresent[MAX_SLOTS];

// Latch all HC165 inputs, then shift one byte per chip (2 chips = 16 inputs).
static uint16_t readHc165() {
  digitalWrite(PIN_HC165_LOAD, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_HC165_LOAD, HIGH);
  uint16_t v = 0;
  for (int i = 0; i < 16; i++) {
    v = (v << 1) | digitalRead(PIN_HC165_QH);
    digitalWrite(PIN_HC165_CLK, HIGH);
    delayMicroseconds(1);
    digitalWrite(PIN_HC165_CLK, LOW);
  }
  return v;  // chain U7.QH -> MCU: first byte out is U7 (slots 0-7, H first), then U8 (slots 8-15).
}

// Bit of slot i within the 16-bit value from readHc165().
static inline bool slotBit(uint16_t in, int i) {
  return i < 8 ? (in >> (8 + i)) & 1 : (in >> (i - 8)) & 1;
}

// Read one 24-bit sample from every HX711 in lockstep. Returns false on timeout.
static bool readAllHx711(int32_t out[MAX_SLOTS]) {
  uint32_t t0 = millis();
  // Ready when DOUT of all populated channels is low. Unpopulated pins idle high.
  while (true) {
    uint16_t in = readHc165();
    bool allReady = true;
    for (int i = 0; i < MAX_SLOTS; i++)
      if (slotPresent[i] && slotBit(in, i)) allReady = false;
    if (allReady) break;
    if (millis() - t0 > 200) return false;
  }
  uint8_t b0[24], b1[24];
  noInterrupts();
  for (int b = 0; b < 25; b++) {
    digitalWrite(PIN_HX_SCK, HIGH);       // keep high time < 60 us or HX711 powers down
    delayMicroseconds(1);
    digitalWrite(PIN_HX_SCK, LOW);
    delayMicroseconds(1);
    if (b < 24) {
      // hold SCK low (data valid) while latching/reading all channels
      uint16_t in = readHc165();
      b0[b] = in >> 8; b1[b] = in & 0xFF;
    }
  }
  interrupts();
  decodeChannels(b0, 8, out);
  decodeChannels(b1, MAX_SLOTS - 8, out + 8);
  return true;
}

// Average N stable samples; abort if the IMU reports instability.
static bool readStableWeights(float rawAvg[MAX_SLOTS], int n = 10) {
  double acc[MAX_SLOTS] = {0};
  for (int s = 0; s < n; s++) {
    sensors_event_t a, g, t;
    imu.getEvent(&a, &g, &t);
    gate.push(a.acceleration.x / 9.80665f, a.acceleration.y / 9.80665f, a.acceleration.z / 9.80665f);
    int32_t v[MAX_SLOTS];
    if (!readAllHx711(v)) return false;
    for (int i = 0; i < MAX_SLOTS; i++) acc[i] += v[i];
  }
  if (!gate.stable()) return false;
  for (int i = 0; i < MAX_SLOTS; i++) rawAvg[i] = acc[i] / n;
  return true;
}

// Per-slot calibration: grams = (raw - offset) / scale. Persist in NVS (TODO).
static float offsetRaw[MAX_SLOTS], scaleRawPerG[MAX_SLOTS];
static float toGrams(int i, float raw) { return (raw - offsetRaw[i]) / scaleRawPerG[i]; }

void setup() {
  Serial.begin(115200);
  Wire.begin(PIN_SDA, PIN_SCL);
  pinMode(PIN_HX_SCK, OUTPUT); digitalWrite(PIN_HX_SCK, LOW);
  pinMode(PIN_HC165_LOAD, OUTPUT); digitalWrite(PIN_HC165_LOAD, HIGH);
  pinMode(PIN_HC165_CLK, OUTPUT);
  pinMode(PIN_HC165_QH, INPUT);
  if (!imu.begin(0x69)) Serial.println("MPU6050 not found");   // AD0 high
  slotPresent[0] = true;                                       // TODO: auto-detect / from config
  for (int i = 0; i < MAX_SLOTS; i++) { scaleRawPerG[i] = 1000.f; }  // TODO: calibrate
  // TODO: RTC scheduler, reed switch events (PCF8574), WS2812 LEDs, buzzer, WiFi/MQTT, GSM SMS, OTA.
}

void loop() {
  float raw[MAX_SLOTS];
  if (readStableWeights(raw)) {
    for (int i = 0; i < MAX_SLOTS; i++) {
      if (!slotPresent[i]) continue;
      int d;
      Event e = slots[i].update(toGrams(i, raw[i]), true, d);
      if (e == Event::Removed || e == Event::Added)
        Serial.printf("slot %d: %+d tablets, count=%d\n", i, d, slots[i].count);
    }
  } else {
    // Unstable window: never raise a low-supply alert from this reading.
  }
  delay(500);
}
