#include <cassert>
#include <cmath>
#include <cstdio>
#include <random>
#include "../src/filter.h"
#include "../src/commands.h"
using namespace pillbox;

int main() {
  // robustMean: clean data
  int32_t a[16]; for (int i = 0; i < 16; i++) a[i] = 100000 + (i % 3) * 10;
  BurstStats s = robustMean(a, 16, 3.0f, 50.0f);
  assert(s.used == 16 && std::fabs(s.mean - 100010.0f) < 5);

  // one big spike (bump) is rejected, mean stays put
  a[7] = 400000;
  s = robustMean(a, 16, 3.0f, 50.0f);
  assert(s.used == 15 && std::fabs(s.mean - 100010.0f) < 10);

  // two-sided spikes
  a[3] = -250000;
  s = robustMean(a, 16, 3.0f, 50.0f);
  assert(s.used == 14 && std::fabs(s.mean - 100010.0f) < 10);

  // gaussian noise: nothing rejected except a few tails, mean close
  std::mt19937 g(1); std::normal_distribution<float> nd(0, 200);
  int32_t b[16]; for (int i = 0; i < 16; i++) b[i] = 50000 + int32_t(nd(g));
  s = robustMean(b, 16, 3.0f, 50.0f);
  assert(s.used >= 14 && std::fabs(s.mean - 50000) < 300);

  // identical samples (MAD = 0): floor keeps all
  int32_t c[16]; for (int i = 0; i < 16; i++) c[i] = 777;
  s = robustMean(c, 16, 3.0f, 50.0f);
  assert(s.used == 16 && s.mean == 777.0f && s.sd == 0.0f);

  // bad n
  assert(robustMean(c, 0, 3.0f, 50.0f).used == 0);

  // calibration math: 1000 counts/g, offset 5000
  Calibration cal; cal.offsetCounts = 5000; cal.countsPerGram = 1000;
  assert(cal.valid() && std::fabs(cal.toGrams(5500) - 0.5f) < 1e-6f);
  Calibration none; assert(!none.valid());

  // sign extension
  assert(hx711Sign24(0x7FFFFF) == 8388607 && hx711Sign24(0x800000) == -8388608 && hx711Sign24(0xFFFFFF) == -1);

  // commands
  assert(parseCommand("tare").cmd == Cmd::Tare);
  assert(parseCommand("  read  ").cmd == Cmd::Read);
  assert(parseCommand("help").cmd == Cmd::Help);
  ParsedCmd p = parseCommand("calibrate 20.5");
  assert(p.cmd == Cmd::Calibrate && std::fabs(p.arg - 20.5f) < 1e-6f);
  assert(parseCommand("calibrate").cmd == Cmd::Bad);
  assert(parseCommand("calibrate abc").cmd == Cmd::Bad);
  assert(parseCommand("calibrate -5").cmd == Cmd::Bad);
  assert(parseCommand("fly").cmd == Cmd::Bad);
  assert(parseCommand("").cmd == Cmd::None);
  puts("step1 tests passed");
}
