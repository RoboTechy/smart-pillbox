// All pin numbers and tunables in one place.
// Avoided on purpose: GPIO8/9/10 (strapping/boot-related) and GPIO18/19 (native USB D-/D+).
#pragma once

// Breadboard wiring: ESP32-C3 dev board <-> HX711 breakout
constexpr int PIN_HX_DOUT = 4;   // HX711 DOUT -> GPIO4
constexpr int PIN_HX_SCK  = 5;   // HX711 PD_SCK -> GPIO5

// Measurement
constexpr int   BURST_SAMPLES   = 16;     // samples per reading
constexpr float OUTLIER_K       = 3.0f;   // reject |x - median| > K * 1.4826 * MAD
constexpr float MIN_SIGMA_COUNTS = 50.0f; // floor on the rejection window (ADC counts) so a very quiet burst doesn't reject everything
constexpr uint32_t HX_READY_TIMEOUT_MS = 500;  // ~12.5 ms/sample at 80 SPS; generous margin

// NVS (Preferences) namespace and keys for calibration
#define NVS_NAMESPACE "scale0"
