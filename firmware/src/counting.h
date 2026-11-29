// Pure logic (no Arduino deps) so it can be unit-tested on a PC.
#pragma once
#include <cmath>
#include <cstdint>

namespace pillbox {

// ---- IMU stability gate ---------------------------------------------------
// Feed accelerometer samples (in g). Stable == level within maxTiltDeg of the calibrated flat
// pose AND |a| variance low over a window.
struct StabilityGate {
  static constexpr int kWindow = 16;
  float maxTiltDeg = 3.0f;
  float maxStdG = 0.01f;
  float flatX = 0, flatY = 0, flatZ = 1;  // calibrated gravity vector
  float mag_[kWindow] = {0};
  int n_ = 0, idx_ = 0;
  float lastX_ = 0, lastY_ = 0, lastZ_ = 1;

  void calibrateFlat(float x, float y, float z) { flatX = x; flatY = y; flatZ = z; }

  void push(float x, float y, float z) {
    float m = std::sqrt(x * x + y * y + z * z);
    mag_[idx_] = m;
    idx_ = (idx_ + 1) % kWindow;
    if (n_ < kWindow) n_++;
    lastX_ = x; lastY_ = y; lastZ_ = z;
  }

  float tiltDeg() const {
    float a = std::sqrt(lastX_ * lastX_ + lastY_ * lastY_ + lastZ_ * lastZ_);
    float b = std::sqrt(flatX * flatX + flatY * flatY + flatZ * flatZ);
    if (a < 1e-3f || b < 1e-3f) return 180.f;
    float c = (lastX_ * flatX + lastY_ * flatY + lastZ_ * flatZ) / (a * b);
    if (c > 1) c = 1;
    if (c < -1) c = -1;
    return std::acos(c) * 57.29578f;
  }

  bool stable() const {
    if (n_ < kWindow) return false;
    float mean = 0;
    for (int i = 0; i < kWindow; i++) mean += mag_[i];
    mean /= kWindow;
    float var = 0;
    for (int i = 0; i < kWindow; i++) var += (mag_[i] - mean) * (mag_[i] - mean);
    var /= kWindow;
    return std::sqrt(var) <= maxStdG && tiltDeg() <= maxTiltDeg;
  }
};

// ---- Per-compartment tablet counter ----------------------------------------
enum class Event : uint8_t { None, Removed, Added, Unstable, UnknownUnitWeight };

struct Compartment {
  float tareG = 0;           // empty-tray weight
  float unitWeightG = 0;     // set at fill: (total - tare) / loaded
  float lastStableG = 0;     // last accepted net weight
  int count = 0;             // estimated tablets
  float tolFrac = 0.35f;     // delta must be within +-35% of k*unit to be accepted
  bool hasBaseline = false;

  void fill(float totalG, int loaded) {
    lastStableG = totalG - tareG;
    count = loaded;
    unitWeightG = loaded > 0 ? lastStableG / loaded : 0;
    hasBaseline = true;
  }

  // Call with an averaged weight taken while the IMU gate is stable.
  // `tabletsChanged` receives signed change (negative = removed).
  Event update(float grossG, bool imuStable, int &tabletsChanged) {
    tabletsChanged = 0;
    if (!imuStable) return Event::Unstable;
    if (!hasBaseline || unitWeightG <= 0.01f) return Event::UnknownUnitWeight;
    float net = grossG - tareG;
    float delta = net - lastStableG;
    float k = std::round(std::fabs(delta) / unitWeightG);
    if (k < 1) {                  // below one tablet: drift/noise, track slowly
      return Event::None;
    }
    float expect = k * unitWeightG;
    if (std::fabs(std::fabs(delta) - expect) > tolFrac * unitWeightG) {
      return Event::Unstable;     // delta does not look like a whole number of tablets
    }
    int ik = static_cast<int>(k);
    lastStableG = net;
    if (delta < 0) { count -= ik; if (count < 0) count = 0; tabletsChanged = -ik; return Event::Removed; }
    count += ik; tabletsChanged = ik; return Event::Added;
  }

  // days of supply left given average tablets/day
  float daysLeft(float tabletsPerDay) const {
    return tabletsPerDay > 0 ? count / tabletsPerDay : 1e9f;
  }
};

// ---- Raw HX711 24-bit value -> signed ------------------------------------
inline int32_t hx711Sign24(uint32_t raw) {
  raw &= 0xFFFFFF;
  return (raw & 0x800000) ? static_cast<int32_t>(raw | 0xFF000000u) : static_cast<int32_t>(raw);
}

// ---- Decode the 74HC165-shifted HX711 array ------------------------------
// bytes[b] = byte read from ONE 74HC165 after clock pulse b (0..23); bit i = channel i of that chip.
inline void decodeChannels(const uint8_t bytes[24], int channels, int32_t out[]) {
  for (int ch = 0; ch < channels; ch++) {
    uint32_t v = 0;
    for (int b = 0; b < 24; b++) v = (v << 1) | ((bytes[b] >> ch) & 1u);
    out[ch] = hx711Sign24(v);
  }
}

}  // namespace pillbox
