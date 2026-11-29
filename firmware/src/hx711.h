// Minimal bit-banged HX711 driver (channel A, gain 128).
#pragma once
#include <Arduino.h>
#include "filter.h"

class Hx711 {
 public:
  Hx711(int doutPin, int sckPin) : dout_(doutPin), sck_(sckPin) {}
  void begin() {
    pinMode(sck_, OUTPUT);
    digitalWrite(sck_, LOW);   // SCK low = chip awake
    pinMode(dout_, INPUT);
  }
  // Waits for data-ready (DOUT low), reads one 24-bit sample. false on timeout.
  bool readRaw(int32_t &out, uint32_t timeoutMs) {
    uint32_t t0 = millis();
    while (digitalRead(dout_) == HIGH) {
      if (millis() - t0 > timeoutMs) return false;
      delayMicroseconds(100);
    }
    uint32_t v = 0;
    noInterrupts();                       // SCK high > ~60 us would power the chip down
    for (int i = 0; i < 24; i++) {
      digitalWrite(sck_, HIGH);
      delayMicroseconds(1);
      v = (v << 1) | (digitalRead(dout_) ? 1u : 0u);
      digitalWrite(sck_, LOW);
      delayMicroseconds(1);
    }
    digitalWrite(sck_, HIGH);             // 25th pulse: next conversion = channel A, gain 128
    delayMicroseconds(1);
    digitalWrite(sck_, LOW);
    interrupts();
    out = pillbox::hx711Sign24(v);
    return true;
  }
 private:
  int dout_, sck_;
};
