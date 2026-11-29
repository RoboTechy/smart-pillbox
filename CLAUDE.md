# CLAUDE.md - Smart Modular Pillbox

## Project
Low-cost, modular, multi-compartment pillbox for elderly users. Counts tablets per compartment by
weight, reminds the patient (LED + buzzer), and alerts relatives (app push via WiFi, SMS via GSM) on
missed doses and low supply. A phone app records usage and trends. Affordable, modular (add
compartments), smallest practical PCB.

Architecture: hub (ESP32-C3, GSM, RTC, IMU, battery backup) + per-compartment modules
(~100 g load cell + HX711 + reed switch on the lid + WS2812 LED). WiFi is primary (cloud ->
Flutter app); GSM is an SMS-only safety net. Backend: Firebase or Supabase (undecided).

## Hard requirements (do not weaken without asking)
- **Single-tablet resolution < 1 g** (typically 0.2-0.8 g); if a single tablet can't be resolved,
  counting fails. Per-compartment load 1-20 tablets, about 20-30 g max.
- **One HX711 per compartment.** Only digital sharing (shared SCK, DOUT readout via shift register).
- **No shared analog mux** (switch resistance / charge injection add noise).
- **IMU gating**: accept a weight only when level (within a few degrees of calibrated flat) and
  still (low acceleration variance) for ~400 ms. Never send a low-supply/missed-dose alert from an
  unstable reading.
- Reed switch "lid opened" is the reliable adherence signal; weight count is an estimate.
- This is a reminder/tracking aid, not a medical device.

## Open issues (original handoff section 15, plus review findings)
1. Portable, or does the box stay on a flat surface?
2. Target country and network status (2G sunset) -> GSM module. Air780E is probably LTE Cat.1, not 2G.
3. Max channel count (this repo's draft: 15; 16 needs a third expander or per-module shift registers).
4. Single-tablet accuracy is unproven until tested with real tablets on real hardware.
5. Mechanical design: cell mount, side-load/overload stops, lid must not load the cell, snap-in modules.
6. Missed-dose alerts must avoid false alarms from unstable readings.
7. GSM antenna placement / RF keep-out.
8. Privacy: health data, relative phone numbers; auth + Firestore rules.
See `docs/design_review.md` for the second-pass findings (hub connector count, power gating,
zero-drift bug, battery protection) and `docs/plan.md` for the step plan.

## Working agreements
- **Ask before choosing hardware** (GSM module depends on the user's country/network). Do not write
  GSM code until the module and network are chosen.
- Commit after each step and explain the changes. Keep this file updated with decisions.
- Step 6 (PCB) only after Step 1 proves single-tablet counting on the bench.
- Verify datasheet facts and cite sources; mark anything unverified `[VERIFY]`.
- Unverified things must be reported as unverified (nothing here has run on hardware yet).

## Layout
`firmware/` PlatformIO ESP32-C3 (Arduino) | `app/` Flutter | `hardware/` BOM, netlist generator |
`docs/` handoff, schematic reference, design_review, deep_review (components, 0.01 g analysis, options), plan.

## Decisions log
- Budgets must use TAL221-class sensitivity 0.6 mV/V (not 1 mV/V). Prefer event-driven 10 SPS long-window averaging over 80 SPS bursts (see `docs/deep_review.md`).
- Real tablet weights are needed to pick Tier 1 (single platform) vs Tier 2 (per-slot cell).
- (none final yet) GSM module: TBD. Backend: TBD. Channel cap: TBD.
- GPIO8/9/10 (strapping-adjacent) and GPIO18/19 (USB) are avoided in `firmware/src/config.h`.

## Status
- Step 0 done (repo, folders, this file).
- Step 1 (one-channel bench firmware): code written; pure logic host-tested (`make -C firmware test` passes);
  **not compiled for ESP32** (toolchain download blocked in the cloud sandbox) and **not run on hardware**.
  Go/no-go test with real tablets still pending - run `pio run -t upload` locally.
- Pin conflict to resolve in Step 6: buzzer on GPIO10 in the array draft vs the rule to avoid GPIO8/9/10.
- Earlier drafts (counting/IMU-gate logic, 74HC165 array read, Flutter skeleton, netlist generator)
  exist but are unverified; array draft lives in `firmware/draft/`.
