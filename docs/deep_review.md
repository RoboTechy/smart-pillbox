# Deep review: components, 0.01 g weighing, cheaper/optimized options

Status of facts: **[S]** = from a source I looked up (linked at the bottom), **[E]** = my estimate,
**[V]** = from memory, verify before relying on it. Nothing here was tested on hardware.

## 1. Component list (current baseline design)

### Hub (once)
| Part | Role | Est. cost | Notes / change? |
|---|---|---|---|
| ESP32-C3-MINI-1 | MCU, WiFi, BLE | $2-3 [E] | Keep. |
| GSM module (TBD) | SMS fallback | $3-15 + SIM fee [E] | **Biggest optional cost.** Make it an add-on (see 4.3). |
| DS3231 RTC + CR1220 | Timekeeping | $1.5 [E] | Can drop: ESP32 internal RTC + SNTP, kept alive by the backup cell. |
| MPU6050 | Tilt/shake gate | $1-2 [E] | Keep the function; use a smaller accelerometer (LIS2DH12-class [V]) to save area/power. Needed for sub-0.01 g work (section 2.4). |
| 2x PCF8574 + 2x 74HC165 | Reed + HX711 DOUT readout | ~$1.6 [E] | **Move to per-module 74HC165** (design_review #1); hub then needs none of these. |
| MCP73831, ME6211, 18650 + holder | Charge, 3V3, backup | $2.6 [E] | Add cell protection, sensor-rail load switch (design_review #2, #4). |
| Buzzer, USB-C, ESD, passives | | ~$2 [E] | |
| PCB, enclosure | | ~$17 [E] | Enclosure is the least certain number. |

### Per compartment module
| Part | Role | Est. cost | Notes |
|---|---|---|---|
| Load cell, ~100 g (TAL221-class) | Weight | $1.8-3 | Datasheet-class sensitivity is **0.6 mV/V for 100-200 g** [S, third-party listing]; I had assumed 1 mV/V. Signal is 40 % smaller than I planned for. |
| HX711 (bare chip) | 24-bit ADC | $0.15-0.3 | Datasheet noise 50 nV rms @ 10 SPS, 90 nV @ 80 SPS (gain 128) [S]. |
| Reed switch | Lid open | $0.2 [E] | |
| WS2812 LED | Slot indicator | $0.15 [E] | |
| 74HC165 (proposed) | Chain DOUT + reed | $0.15 [E] | Replaces hub star wiring. |
| Connector + PCB | | $0.5-0.8 [E] | |

Per-slot total about $3-4.5. The load cell is ~65 % of that.

## 2. Weighing one pill: what 0.01 g really takes

### 2.1 What is "enough"?
A decision between "N" and "N-1" tablets compares two weighings, so the noise of the difference is
sqrt(2) x sigma. To make a wrong call rare, aim for sqrt(2) x sigma <= tablet_mass / 6.
| Tablet mass | Needed sigma per reading |
|---|---|
| 0.5 g | ~0.06 g |
| 0.2 g | ~0.02 g |
| 0.1 g (small tablets such as thyroid/digoxin-sized [V]) | ~0.012 g |
| 0.01 g (a 10 mg minitablet) | ~0.001 g |
So **resolving 0.01 g steps is plausible; counting a 10 mg pill is not realistic** with a $3 cell
(see 2.3). Tablets of 0.1 g and up are the sensible floor. Please tell me the real tablets
(weight, size); that sets the whole design.

### 2.2 Noise budget on paper (ADC noise only)
sigma_g = noise / sqrt(N) / (sensitivity x excitation / full-scale). Ideal, no supply/mechanical noise:
| Cell | Excitation | HX711 10 SPS, N=16 | HX711 80 SPS, N=16 | HX711 10 SPS, N=50 |
|---|---|---|---|---|
| 100 g, 0.6 mV/V | 3.3 V | 0.0006 g | 0.0011 g | 0.0004 g |
| 100 g, 0.6 mV/V | 5 V | 0.0004 g | 0.0008 g | 0.0002 g |
| 500 g, 0.7 mV/V | 3.3 V | 0.0027 g | 0.0049 g | 0.0015 g |
| 1 kg, 1.0 mV/V | 3.3 V | 0.0038 g | 0.0068 g | 0.0021 g |
Conclusion: on paper the ADC is **not** the limit at 0.01 g, even for a 1 kg cell. Cheap breakouts
are commonly several times (up to ~10x [V]) noisier than the chip, so measure (Step 1) before believing it.

### 2.3 What actually limits 0.01 g
1. **Drift (zero temperature coefficient, creep).** Slow, tens of mg over minutes-hours for cheap cells
   [V]. Defeat it by **differential** weighing (before vs after a short event), never absolute weight.
   The earlier baseline-never-updated bug (design_review #3) must be fixed for this reason.
2. **Tilt change on the tray weight.** Tray/tare mass x (1-cos(angle change)): 10 g tare -> 1.5 mg per 1 deg,
   13.7 mg per 3 deg. So for 0.01 g work the IMU must hold the pose to about 1 deg, not 3 deg, and tray
   mass should stay small.
3. **Hand/lid forces and vibration.** The box must be still, lid not resting on the cell, no hand on it.
4. **Tablets themselves.** Weight spread between tablets (a few %, e.g. 5 mg on a 0.1 g tablet) and
   moisture uptake (hygroscopic tablets change by tenths of a % over hours [V]) set a floor near
   0.005-0.01 g for 20-tablet loads.
5. **Excitation/supply noise, air currents, static.**
So a realistic target is **sigma of about 0.01-0.03 g per differential reading**, enough for tablets
>= ~0.1-0.2 g. For a 10 mg pill you would need a lab-grade scale.

### 2.4 Ways to push resolution without extra cost
- **Measure on events, not continuously.** After the lid closes and the IMU says still, average a long
  window (e.g. 50-100 samples at 10 SPS = 5-10 s). 10 SPS is lower-noise than 80 SPS, and the time is free
  because the user takes one dose a day. The earlier "16 samples at 80 SPS" spec is a poor choice.
- **5 V excitation** gives 1.5x signal vs 3.3 V (HX711 on a clean 5 V; check AVDD limits [V]).
- **Light tray, right-sized cell.** Cell range should be tray + 20 x tablet mass, not far above. 100 g
  is the floor for cheap cells I found; smaller ranges cost much more.
- **Separate analog supply** (low-noise LDO + RC) and a star ground; short cell wires.
- **Better ADC only if needed**: TI ADS1231 35 nV and ADS1232 17 nV @ 10 SPS vs HX711 50 nV [S] (about
  1.4-3x lower noise) at several times the price; keep as a 1-channel "high-precision" option.

## 3. Design check: what to change

| Area | Current | Change | Effect |
|---|---|---|---|
| Sampling | 16 x 80 SPS bursts, continuous | Event-driven, 10 SPS, 50-100 samples, only when lid closed + still | Lower noise, big power saving, no load-switch drama |
| Readout topology | Hub star, 16 JST | Per-module 74HC165, one daisy-chain connector | Hub shrinks, truly modular, ~$0.15/slot |
| Baseline | fixed | Differential + slow drift tracking | Required for <0.05 g |
| IMU tolerance | 3 deg | 1 deg for small-tablet mode | See 2.3(2) |
| RTC | DS3231 | Internal RTC + SNTP (+ cell) | -$1.5, -1 part |
| GSM | Always on the hub | Optional add-on module | -$5..15 + SIM fee for most users |
| Power | 18650, MCP73831 | Protected cell + path/OR, sensor rail gating | Safety, battery life |
| Cell choice | 1 mV/V assumed | Use 0.6 mV/V in all budgets; test 2-3 cell models | |

## 4. Cheaper / more optimized architectures

### 4.1 Tier 0: lid-event only (no weighing) - cheapest
Reed switch + LED per slot; count decreases by the scheduled dose on each "lid opened + confirmed" event
(app "I took it"). ~$0.5/slot. Cannot verify the number actually taken, but handles reminders and
missed-dose detection. Weighing becomes an **upgrade module** (modularity!).

### 4.2 Tier 1: one platform scale for the whole box, attribute by lid
Only one lid is open at a time, so the weight change during that open/close cycle belongs to that
compartment. One cell for all, ~$1.5-3 total. But: cell range must cover the whole box (0.5-1 kg),
resolution is noise-limited around 0.004 g ideal, realistically ~0.05 g or worse, and hand pressure
during the cycle ruins it. Plausibly good for tablets >= ~0.3 g only. Worth one bench test because
it removes the per-slot cell cost. **Not** suitable for small tablets.

### 4.3 Tier 2: per-slot cell (current), optimized as in section 3
Needed for tablets under ~0.3 g. ~$3-4.5/slot.

### 4.4 Optional: GSM
For most homes WiFi + app push is enough. SMS fallback could also be delivered by a cloud SMS API
over WiFi (pay-per-message), and by the patient's phone over BLE. Offer a GSM add-on later.

### 4.5 Not recommended
- Camera counting (stacked tablets, lighting, ML effort).
- Shared analog mux (breaks the hard requirement).
- Other low-cost ADCs: CS1237 (any-GPIO data pin [S]) and NAU7802 (fixed I2C address, cannot share a
  bus without a mux [V]) have no verified noise advantage here; anecdotal reports favor NAU7802 over
  cheap HX711 boards [S]. Compare on the bench if the HX711 disappoints.

## 5. Recommended path
1. Tell me the real tablets (weights). Choose Tier 1 vs Tier 2 from that.
2. Step 1 bench test with the **event-driven** protocol: tare window, add/remove tablets, 5-10 s averages
   at 10 SPS, record sigma per reading and drift per hour. Add 5 V excitation and cell model as
   experiments. Change `BURST_SAMPLES`/rate accordingly (firmware change pending).
3. Only then decide topology/PCB. Re-quote the BOM with the winning tier.

## Sources
- [HX711 noise-free resolution tests (Arduino forum)](https://forum.arduino.cc/t/hx711-noise-free-resolution-tests/351959) - HX711 50 nV @10 SPS / 90 nV @80 SPS quoted from the AVIA datasheet; a conflicting 40 uV figure appears there too (likely a transcription error).
- [TI ADS1231 datasheet](https://www.ti.com/lit/gpn/ads1231), [ADS1232](https://www.ti.com/lit/gpn/ADS1232) - noise 35 nV / 17 nV @ 10 SPS, gain 128.
- [TAL221 100 g at SparkFun](https://www.sparkfun.com/mini-load-cell-100g-straight-bar-tal221.html), [TAL221 spec table (ksensors, third-party)](https://ksensors.co.kr/en/product/ht-sensor-tal221-miniature-load-cell/) - 0.6 +/- 0.15 mV/V for 100-200 g; bridge resistance not found. Verify against the manufacturer datasheet.
- [SparkFun forum: load cell accuracy](https://community.sparkfun.com/t/best-practices-for-improving-load-cell-accuracy-in-industrial-weighing-applications/69323), [ESP component cs123x](https://components.espressif.com/components/fmazz97/cs123x/versions/2.0.4/readme) - qualitative HX711/NAU7802/CS1237 remarks.
