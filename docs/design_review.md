# Design review (second pass)

Severity: **A** = fix before ordering any PCB, **B** = fix before a real prototype, **C** = note / low risk.
Items marked [VERIFY] are from memory and not checked against a datasheet.

## Findings

| # | Sev | Finding | Why it matters | Proposed fix |
|---|---|---|---|---|
| 1 | A | **Hub size vs connector count.** The hub is ~35x45 mm but has 16 five-pin JST ports in a star (each module needs its own DOUT and REED wire). 16 JST-PH are roughly 6x8 mm each. | The "smallest PCB" claim is inconsistent with the topology. | Decide topology (plan step 0.3). Recommended: a **per-module 74HC165** that captures that module's DOUT + reed (+ spare bits) and cascades to the next module. The bus is then SCK, LOAD, CLK, SER, LED, VCC, GND on one 8-10 pin daisy-chain connector, and unlimited-ish slots. It moves ~$0.15 per slot onto the module and removes the hub 165/PCF8574s. |
| 2 | A | **No power gating.** Every bridge draws current continuously (about 3 mA for 1 kohm, about 10 mA for 350 ohm [VERIFY cell resistance]), plus ~1.5 mA per HX711. For 15 slots that is roughly 70-170 mA on the 3.3 V rail. | A 2500 mAh cell would last about a day on backup, and the cells heat slightly (drift). | Add a **sensor-rail load switch** (or use the shared-SCK power-down: SCK high >60 us powers down all HX711s, but the bridges still draw). Wake, wait ~400-500 ms for settling, read, sleep. |
| 3 | A | **Zero drift causes false events (bug in my `counting.h`).** Changes under 0.5 tablet are ignored but the baseline is never updated, so slow drift accumulates until it rounds to "1 tablet removed". | Cheap cells drift (temperature, creep). This produces a false "removed" or "added", and eventually a false low-supply SMS. | Slow baseline tracking when |delta| < ~0.3 unit weight, and a drift-rate limit. Add host tests with simulated drift (plan step 2.1). |
| 4 | A | **Battery system is incomplete.** No cell protection (over-discharge/short), MCP73831 is not a power-path charger (system load during charge can confuse termination), and the GSM rail has no supply if the cell is absent/dead. | Safety (18650s) and reliability. | Protected cell or DW01+FS8205, or a power-path charger (e.g. BQ24074-class [VERIFY]). Decide what happens with no battery. |
| 5 | B | **HX711s convert asynchronously** (each has its own oscillator) but share SCK. My read loop waits for all populated channels to be ready, which is workable, but at 10 SPS a read that straddles a conversion may be dropped. 10 averaged samples take ~1 s at 10 SPS, not "under 0.5 s". Noise is also worse at 80 SPS. | Timing, resolution claims. | Measure on hardware (plan 1.5, 3.3). Use RATE=10 SPS unless noise at 80 SPS is acceptable; read right after all-ready; discard a sample if any channel is not ready. |
| 6 | B | **Mechanics are unspecified and decide accuracy**: lid must not rest on the cell, side-load and overload stops, tray mass, creep. | Loads outside the sensing axis and lid pressure look like tablet changes. | Plan phase 7; validate on the bench rig in phase 1 first. |
| 7 | B | **BOM is incomplete, so cost is understated**: SIM holder, GSM antenna, USB-C and ESD, battery protection, load switch, sensor-board PCBs (x N), harnesses, load-cell mounts, tray. Enclosure at $10 for 8-16 slots is optimistic. | Affordability is a core requirement. | Re-quote after topology and mechanics are fixed (plan 8.6). |
| 8 | B | **Cloud security and privacy**: no auth/rules design; phone numbers and health data stored. | Health-adjacent personal data. | Firebase security rules + per-device auth, minimal data, encryption in transit; plan step 5.1/5.2. |
| 9 | B | **Unit-weight calibration relies on the user's tablet count** at fill. | A wrong count at setup skews every later count. | Offer "weigh one tablet" and a confirm step; show estimated count and let the user correct it. |
| 10 | C | PCF8574 INT is not routed, so reed events cannot wake the MCU from sleep (needed if deep sleep is used on battery). | Power. | Route INT to a free GPIO (or use the per-module chain's change detection). |
| 11 | C | DS3231SN is a big SOIC-16W. | Board area. | DS3231M (SOIC-8) or a small RTC (RV-3028/PCF8563 class [VERIFY]). |
| 12 | C | UART0 (GPIO20/21) outputs ROM boot logs at power-up into the GSM module. | Harmless noise usually. | Keep GSM PWRKEY off until boot ends; or move GSM to UART1 on other pins. |
| 13 | C | WS2812 on a 5 V rail needs a level shifter; 15 LEDs at full white is ~0.9 A. | Brownouts and marginal data levels. | Power LEDs from VBAT (3.0-4.2 V) with data at 3.3 V, low brightness, only lit at dose time. |
| 14 | C | Half-tablets or splits show as unstable; very small tablets (< ~0.15 g) will not resolve. | Edge cases. | App-level "I took half" action; document minimum tablet weight. |
| 15 | C | Missed-dose alerts must never fire from an unstable read (already a rule). | False alarms. | Keep as a tested firmware invariant. |

## Checked and still OK
- No analog mux; one HX711 per slot.
- IMU gate at 3 deg limits cos-tilt error to ~0.14 %.
- ESP32-C3 pin plan: no strapping pins (2, 8, 9), USB pins (18/19) left free.
- I2C address clash (MPU6050 vs DS3231 at 0x68) is solved by tying AD0 high (0x69).
- Resolution budget looks plausible on paper: a ~1 mV/V cell at 3.3 V gives ~33 uV per gram, against HX711 noise in the tens of nV. **Unproven until phase 1.**

## Not covered
The netlist and firmware are unverified against datasheets and hardware. Cost numbers other than the HX711 and load cell are estimates.
