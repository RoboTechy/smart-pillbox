# Handoff (condensed from the original project handoff)

## Hard requirements
- 1-20 tablets/compartment (~20-30 g max); must resolve a **single tablet < 1 g** (0.2-0.8 g).
- WiFi (cloud/app) + GSM (SMS fallback); phone app with trends and relative alerts.
- Affordable, modular (add compartments), smallest practical PCB.

## Key decisions
- Weight-based counting: unit weight = net weight / tablets loaded at fill; later drops / unit weight.
  Estimate only; **reed switch "lid opened" is the reliable adherence signal.**
- ~100 g load cell + **one HX711 per compartment**. **No shared analog mux** (noise).
- Digital sharing only: shared PD_SCK, DOUT via 74HC165 chain, reeds via PCF8574, WS2812 daisy chain.
- IMU (MPU6050) gating: accept weight only when level (few degrees) and still (300-500 ms); never
  send an out-of-medication SMS from an unstable reading.
- WiFi primary; GSM = SMS-only safety net; 18650 backup. GSM powered from battery rail, not the LDO.
- Hub (~35x45 mm, 2-layer) + small per-compartment sensor boards (~15x20 mm) over JST-PH.
- Backend: Firebase (Firestore + FCM) or Supabase; Flutter app, patient + caregiver roles.

## Cost (estimates; only HX711 and load-cell prices were checked on live listings)
Hub ~ $30 fixed, ~ $4 per module -> ~ $46 (4 slots), ~ $62 (8), ~ $78 (12), ~ $94 (16) single units.

## Open questions / risks
1. Portable or stationary box?  2. Target country / 2G sunset -> GSM module (Air780E is probably
LTE Cat.1, NOT 2G - verify; SIM800L is 2G; SIM7000 is LTE-M/NB-IoT).  3. Channel cap (this repo:
15 via 2x PCF8574; add a third expander for 16).  4. Single-tablet accuracy unproven until tested
with real tablets.  5. Mechanics: load-cell mounting, side loads/overload, snap-in modules.
6. Reminder/tracking aid, not a medical device; avoid false alarms.  7. GSM antenna keep-out.
8. Privacy of health data (encryption, sharing between patient and relatives).

## Build order
1. MVP: 1-2 compartments, ESP32 + load cell + HX711 + buzzer, WiFi push; validate counting + gating.
2. GSM fallback + relative dashboard.  3. Scale to full channel count, trends, supply prediction.
4. KiCad hub + sensor boards.  5. Enclosure and snap-in mechanics.
