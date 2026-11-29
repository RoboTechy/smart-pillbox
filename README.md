# Smart Modular Pillbox

Low-cost, modular pillbox for elderly users: counts tablets per compartment by weight,
reminds the patient, and alerts relatives (push via app, SMS via GSM) on missed doses / low supply.

- **Hub:** ESP32-C3 + GSM + DS3231 RTC + MPU6050 IMU + 18650 backup power.
- **Per compartment:** ~100 g load cell + HX711 + reed switch (lid) + WS2812 LED.
- **Sharing:** one shared HX711 PD_SCK; every HX711 DOUT goes into a 74HC165 shift-register chain;
  reed switches via PCF8574; LEDs daisy-chained. MCU pin use stays constant as modules are added.
- **No analog mux.** One HX711 per compartment (mux noise would break single-tablet resolution).

## Layout
| Path | Contents |
|---|---|
| `docs/handoff.md` | Original requirements, decisions, open risks |
| `docs/design_review.md`, `docs/plan.md` | Design check (findings, severity) and step-by-step plan with gates |
| `docs/schematic_reference.md` | Pin plan and connection notes (current design) |
| `hardware/hub_board_bom.csv` | Hub BOM |
| `hardware/gen_netlist.py`, `hardware/hub_board.net` | Netlist generator and its output (**not validated in KiCad**) |
| `firmware/` | PlatformIO ESP32-C3 firmware; `lib` logic is host-testable (`make -C firmware test`) |
| `app/` | Flutter skeleton + Firestore data model (not built/run yet) |

## Status
Nothing here has been run on hardware. Single-tablet accuracy must be validated on ONE compartment
with real tablets before building more. See `docs/handoff.md` section 15 for open risks.

## What exists / what's next
Done: pin plan (GPIO18/19 USB left free), BOM, netlist generator, host-tested counting/IMU-gate
logic (`make -C firmware test` passes), firmware skeleton, Flutter skeleton + data model.

Not done / unverified: netlist never opened in KiCad (pin names hand-typed; passives, GSM module,
power parts not in it); firmware never compiled for ESP32 or run on hardware; Flutter app never built;
no calibration persistence, RTC scheduler, reed/LED/buzzer, WiFi/MQTT, GSM SMS or OTA code yet;
GSM module not chosen (needs target network).
