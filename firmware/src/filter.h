// Pure, hardware-free signal processing (unit-tested on the host).
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace pillbox {

struct BurstStats {
  float mean = 0;      // mean of accepted samples (ADC counts)
  float sd = 0;        // standard deviation of accepted samples (counts)
  int used = 0;        // accepted samples
  int total = 0;       // samples supplied
};

// Median of n values (copy; n <= 64).
inline float medianOf(const int32_t *v, int n) {
  int32_t t[64];
  for (int i = 0; i < n; i++) t[i] = v[i];
  std::sort(t, t + n);
  return (n & 1) ? float(t[n / 2]) : 0.5f * (float(t[n / 2 - 1]) + float(t[n / 2]));
}

// Reject outliers using median/MAD, then average the rest.
// `k`: window half-width in robust sigmas; `minSigma`: floor for the robust sigma (counts).
inline BurstStats robustMean(const int32_t *v, int n, float k, float minSigma) {
  BurstStats s;
  s.total = n;
  if (n <= 0 || n > 64) return s;
  float med = medianOf(v, n);
  int32_t dev[64];
  for (int i = 0; i < n; i++) dev[i] = int32_t(std::fabs(float(v[i]) - med));
  float mad = medianOf(dev, n);
  float sigma = std::max(1.4826f * mad, minSigma);
  double acc = 0;
  int used = 0;
  for (int i = 0; i < n; i++)
    if (std::fabs(float(v[i]) - med) <= k * sigma) { acc += v[i]; used++; }
  if (used == 0) { s.mean = med; s.used = 0; return s; }
  s.mean = float(acc / used);
  s.used = used;
  double var = 0;
  for (int i = 0; i < n; i++)
    if (std::fabs(float(v[i]) - med) <= k * sigma) var += (v[i] - s.mean) * (v[i] - s.mean);
  s.sd = used > 1 ? float(std::sqrt(var / (used - 1))) : 0.f;
  return s;
}

// Sign-extend a raw 24-bit HX711 value.
inline int32_t hx711Sign24(uint32_t raw) {
  raw &= 0xFFFFFFu;
  return (raw & 0x800000u) ? int32_t(raw | 0xFF000000u) : int32_t(raw);
}

struct Calibration {
  float offsetCounts = 0;   // raw counts at zero load (tare)
  float countsPerGram = 0;  // 0 = not calibrated
  bool valid() const { return countsPerGram != 0.f; }
  float toGrams(float counts) const { return (counts - offsetCounts) / countsPerGram; }
};

}  // namespace pillbox
