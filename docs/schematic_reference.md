# Hub schematic reference (per-compartment HX711 + 74HC165)

## ESP32-C3 pin plan
Strapping pins GPIO2, GPIO8, GPIO9 are unused. **GPIO18/19 (native USB D-/D+) are left free**, so
flashing and logging use USB-Serial/JTAG; no UART0 header is needed. (Earlier draft used 18/19
for LED/SCK; that is dropped.)

| Net | GPIO | Notes |
|---|---|---|
| I2C_SCL / I2C_SDA | 6 / 7 | RTC, IMU, PCF8574 x2; 4.7k pull-ups |
| GSM_TXD (MCU->module RX) / GSM_RXD | 21 / 20 | UART0 (console is on USB) |
| HX_SCK | 4 | Shared PD_SCK to all HX711 |
| HC165_LOAD (SH/LD) | 5 | Latches all DOUT lines |
| HC165_CLK | 3 | Shift clock |
| HC165_QH | 1 | Serial out of chain |
| LED_DATA | 0 | WS2812 chain (use a 74AHCT1G125 or 330R + level check; 3.3 V data on a 5 V LED is marginal) |
| BUZZER | 10 | Piezo via transistor. **Conflict:** project rule is to avoid GPIO8/9/10; reassign in Step 6 (the per-module 74HC165 topology frees the PCF8574s/pins) |
| EN | EN | 10k pull-up to 3V3, 1uF to GND |

GSM_PWRKEY is on PCF8574 #2 pin P7 (saves a GPIO). Reed inputs: PCF8574 #1 P0-P7 = slots 0-7,
#2 P0-P6 = slots 8-14 (15 reeds; slot 15 is not available unless a third expander is added -
**choose cap: 15 or add expander**). Reed switches pull to GND; PCF8574 has weak pull-ups.

## Reading the HX711 array (firmware does this)
All HX711 share PD_SCK, so they convert in lockstep. When all DOUT are low (ready), for each of
24+1 SCK pulses: pulse HC165_LOAD low->high (latch DOUT lines), then clock out 8 bits per chip.
Bit i of each byte = that clock's data bit for channel i. 25th pulse selects Channel A, gain 128.
The 74HC165 inputs have pull-downs-by-design: unpopulated channels must be tied to **high** (DOUT
idle) via 10k so they read "not ready" and are skipped.
Keep SCK pulse high time < 50 us (HX711 enters power-down above ~60 us).

## Power
5 V in -> MCP73831 -> 18650 (VBAT). VBAT/5V diode-OR -> ME6211 3V3 (logic).
GSM module powered **directly from VBAT** with >=470 uF bulk + 100 nF at the module; do not use the LDO.
HX711 AVDD: 3.3 V is fine (use 3.3 V excitation; lower full-scale but quiet). **[VERIFY]** supply vs. load-cell sensitivity.

## [VERIFY] list
HX711 SOP-16 pinout, ESP32-C3-MINI-1 pin numbers, GSM module pinout/antenna keep-out, MPU6050 QFN
pinout, PCF8574 address straps (#1 = 0x20, #2 = 0x21), MPU6050 = 0x68, DS3231 = 0x68 (**conflict**:
tie MPU6050 AD0 high -> 0x69).
