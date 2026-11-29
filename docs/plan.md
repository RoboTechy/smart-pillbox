# Project plan (small steps)

Each step has a deliverable and an acceptance check. Do not start a phase before its gate passes.
`[ ]` = not started. Owner defaults to you; "Claude" marks work I can do in a session.

## Phase 0 - Decisions (blocks later work)
- [ ] 0.1 Target country + mobile network -> GSM module (2G SIM800L-class vs LTE-M/NB-IoT SIM7000-class vs Cat.1). *Accept:* module + SIM plan named.
- [ ] 0.2 Stationary or portable box? *Accept:* written answer (sets IMU/shock requirements).
- [ ] 0.3 Topology: hub star (current) vs per-module 74HC165 daisy chain (recommended, finding #1). *Accept:* one chosen, connector pinout written in `docs/schematic_reference.md`.
- [ ] 0.4 Max slots (15/16/unlimited-by-firmware) and tablet types (size, weight, shape). *Accept:* list of 3-5 real tablets with weights.
- [ ] 0.5 Backend: Firebase vs Supabase. *Accept:* chosen, with a free-tier check.

## Phase 1 - Single-channel proof on the bench (no PCB)  **GATE: counting works**
- [ ] 1.1 Order: ESP32-C3 dev board, 100 g load cell, HX711 breakout, MPU6050 breakout, a known calibration weight (e.g. a 5 g coin/ 20 g weight), real tablets.
- [ ] 1.2 Breadboard ESP32 + HX711 + cell; print raw values over USB serial (Claude: sketch).
- [ ] 1.3 Calibrate offset and scale. *Accept:* known weight reads within 0.05 g.
- [ ] 1.4 Noise: 1000 samples at 10 SPS and 80 SPS. *Accept:* record sigma (g) for each rate.
- [ ] 1.5 Tablet test: load 10-20 tablets, remove one at a time, 10 trials. *Accept:* each step separated from the previous by >= 5 sigma.
- [ ] 1.6 Drift: 1 h and 24 h with a fixed load. *Accept:* drift < 0.1 g/h or a compensation need is documented.
- [ ] 1.7 Tilt/shake with the IMU gate. *Accept:* no false events in 20 bump trials; tilt error matches cos(theta).
- [ ] 1.8 Decision: go / change cell / limit to bigger tablets. Stop here if it fails.

## Phase 2 - Firmware core (host-tested first)
- [ ] 2.1 Drift-tracking baseline + tests (finding #3). *Accept:* simulated drift of 1 g over 8 h produces zero events.
- [ ] 2.2 Lid-event state machine: reed open -> wait -> close -> settle -> compare before/after. *Accept:* tests for normal, bumped, double-open, lid left open.
- [ ] 2.3 Calibration storage in NVS (per slot offset/scale/unit weight).
- [ ] 2.4 Scheduler: RTC dose times, reminder, escalation windows (LED+buzzer -> push -> SMS). *Accept:* time-travel unit tests.
- [ ] 2.5 Alert rules: missed dose, low supply, de-duplication, never from unstable data.
- [ ] 2.6 Offline ring buffer for readings; sync on reconnect.
- [ ] 2.7 CI: GitHub Actions runs `make -C firmware test` and a PlatformIO build.

## Phase 3 - Multi-channel electronics proof
- [ ] 3.1 Breadboard 2-3 channels with the chosen readout (74HC165). *Accept:* all channels read correctly.
- [ ] 3.2 Check crosstalk/noise vs 1 channel. *Accept:* sigma within 20 % of single-channel.
- [ ] 3.3 Sensor-rail power gating; measure current awake/asleep. *Accept:* sleep < ~2 mA.
- [ ] 3.4 Battery backup bench: charger, protection, brown-out behaviour.

## Phase 4 - Connectivity
- [ ] 4.1 WiFi + HTTPS/MQTT publish to backend. 4.2 Provisioning (BLE or SoftAP). 4.3 GSM bench: AT commands, send SMS, measure peak current. 4.4 Failover (WiFi down -> SMS). 4.5 OTA update. *Accept for each:* demonstrated on the bench with a log.

## Phase 5 - App
- [ ] 5.1 Backend project + security rules. 5.2 Auth + device pairing. 5.3 Patient screen (large text, "I took it"). 5.4 Setup flow with calibration and tablet count. 5.5 Caregiver dashboard. 5.6 Push notifications. 5.7 Trends + "runs out in N days". *Accept:* each screen works against the real backend with test data.

## Phase 6 - PCB
- [ ] 6.1 Schematic in KiCad from the netlist; fix pin/footprint names. 6.2 Datasheet verification pass (HX711, ESP32-C3-MINI-1, GSM module, MPU6050, antenna keep-out). 6.3 ERC clean. 6.4 Hub layout (analog front end, RF keep-out). 6.5 Sensor board. 6.6 DRC + peer review. 6.7 Order prototypes. 6.8 Bring-up checklist. *Accept:* boards power up, read one slot end-to-end.

## Phase 7 - Mechanical
- [ ] 7.1 Tray + load-cell mount. 7.2 Lid that never loads the cell. 7.3 Overload/side-load stops. 7.4 Enclosure, feet. 7.5 Snap-in module and cable routing. *Accept:* repeat phase 1.5-1.7 on the real mechanics.

## Phase 8 - Integration and validation
- [ ] 8.1 End-to-end week-long run. 8.2 False-alarm test (bumps, lid open/close, power cut). 8.3 Usability with elderly users. 8.4 Safety/disclaimer wording (aid, not a medical device). 8.5 Re-quote BOM and cost at 1 / 50 / 100 units.
