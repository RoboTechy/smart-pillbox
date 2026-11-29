#include <cassert>
#include <cstdio>
#include "../src/counting.h"
using namespace pillbox;

int main() {
  // sign extension
  assert(hx711Sign24(0x7FFFFF) == 8388607);
  assert(hx711Sign24(0x800000) == -8388608);
  assert(hx711Sign24(0xFFFFFF) == -1);

  // decode: channel 2 value = 0x000005, channel 0 = 0xFFFFFF (-1)
  uint8_t bytes[24] = {0};
  for (int b = 0; b < 24; b++) {
    bytes[b] |= (0xFFFFFFu >> (23 - b)) & 1u;       // ch0 all ones
    bytes[b] |= ((0x000005u >> (23 - b)) & 1u) << 2; // ch2 = 5
  }
  int32_t v[8];
  decodeChannels(bytes, 8, v);
  assert(v[0] == -1 && v[2] == 5 && v[1] == 0);

  // counting: 10 tablets of 0.5 g, tray 12 g
  Compartment c; c.tareG = 12.0f;
  c.fill(12.0f + 5.0f, 10);
  assert(std::fabs(c.unitWeightG - 0.5f) < 1e-4f);
  int d;
  assert(c.update(12.0f + 4.5f, true, d) == Event::Removed && d == -1 && c.count == 9);
  assert(c.update(12.0f + 4.5f + 0.1f, true, d) == Event::None);       // noise ignored
  assert(c.update(12.0f + 3.0f, false, d) == Event::Unstable && c.count == 9); // gated
  assert(c.update(12.0f + 3.5f, true, d) == Event::Removed && d == -2 && c.count == 7);
  assert(c.update(12.0f + 3.25f, true, d) == Event::Unstable && c.count == 7); // 0.25 g = half tablet
  assert(c.update(12.0f + 4.0f, true, d) == Event::Added && d == 1 && c.count == 8);

  // IMU gate
  StabilityGate g; g.calibrateFlat(0, 0, 1);
  for (int i = 0; i < 16; i++) g.push(0.001f * (i % 2), 0, 1.0f);
  assert(g.stable());
  for (int i = 0; i < 16; i++) g.push(0.0f, 0.5f, 0.87f);  // tilted ~30 deg
  assert(!g.stable());
  for (int i = 0; i < 16; i++) g.push(0, 0, i % 2 ? 1.3f : 0.7f);  // shaking
  assert(!g.stable());
  puts("all tests passed");
}
