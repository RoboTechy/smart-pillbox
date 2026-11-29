#!/usr/bin/env python3
"""Generate hub_board.net (legacy KiCad netlist) from a pin table.

NOT validated in KiCad. Pin names below are hand-typed from memory of the parts and
MUST be checked against datasheets (see docs/schematic_reference.md [VERIFY]).
Usage: python3 gen_netlist.py > hub_board.net
"""
import re

# ref -> (value, footprint)
PARTS = {
    "U1": ("ESP32-C3-MINI-1", "RF_Module:ESP32-C3-MINI-1"),
    "U3": ("DS3231SN", "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm"),
    "U4": ("MPU-6050", "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm"),
    "U5": ("PCF8574", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"),
    "U6": ("PCF8574", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"),
    "U7": ("74HC165", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"),
    "U8": ("74HC165", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"),
    "U9": ("MCP73831", "Package_TO_SOT_SMD:SOT-23-5"),
    "U10": ("ME6211C33", "Package_TO_SOT_SMD:SOT-23-5"),
    "Q1": ("MMBT3904", "Package_TO_SOT_SMD:SOT-23"),
    "BZ1": ("Buzzer", "Buzzer_Beeper:Buzzer_12x9.5RM7.6"),
}
for i in range(16):
    PARTS[f"J{i+2}"] = ("JST-PH-5", "Connector_JST:JST_PH_B5B-PH-K_1x05_P2.00mm_Vertical")

nets = {}
def net(name, *pins):
    nets.setdefault(name, []).extend(pins)

# --- power
for ref, p in [("U3", "VCC"), ("U4", "VDD"), ("U5", "VCC"), ("U6", "VCC"), ("U7", "VCC"), ("U8", "VCC"), ("U1", "3V3")]:
    net("+3V3", (ref, p))
net("+3V3", ("U10", "VOUT"))
net("GND", ("U8", "SER"), ("U7", "CLK INH"), ("U8", "CLK INH"))
for ref, p in [("U3", "GND"), ("U4", "GND"), ("U5", "GND"), ("U6", "GND"), ("U7", "GND"), ("U8", "GND"), ("U1", "GND"), ("U10", "GND"), ("U9", "VSS")]:
    net("GND", (ref, p))
net("VBAT", ("U9", "VBAT"), ("U10", "VIN"))  # + battery + GSM supply via D1/D2 OR; see schematic_reference.md

# --- I2C
net("I2C_SCL", ("U1", "IO6"), ("U3", "SCL"), ("U4", "SCL"), ("U5", "SCL"), ("U6", "SCL"))
net("I2C_SDA", ("U1", "IO7"), ("U3", "SDA"), ("U4", "SDA"), ("U5", "SDA"), ("U6", "SDA"))
# --- HX711 array readout
net("HX_SCK", ("U1", "IO4"), *[(f"J{i+2}", "SCK") for i in range(16)])
net("HC165_LOAD", ("U1", "IO5"), ("U7", "SH/LD"), ("U8", "SH/LD"))
net("HC165_CLK", ("U1", "IO3"), ("U7", "CLK"), ("U8", "CLK"))
net("HC165_CHAIN", ("U8", "QH"), ("U7", "SER"))      # U8 -> U7 serial chain
net("HC165_QH", ("U1", "IO1"), ("U7", "QH"))
for i in range(16):
    chip, pin = ("U7", "ABCDEFGH"[i % 8]) if i < 8 else ("U8", "ABCDEFGH"[i % 8])
    net(f"HX_DOUT{i}", (chip, pin), (f"J{i+2}", "DOUT"))
# --- reeds
for i in range(15):
    chip = "U5" if i < 8 else "U6"
    net(f"REED{i}", (chip, f"P{i % 8}"), (f"J{i+2}", "REED"))
net("GSM_PWRKEY", ("U6", "P7"))
# --- misc
net("LED_DATA", ("U1", "IO0"))
net("GSM_TXD", ("U1", "IO21"))
net("GSM_RXD", ("U1", "IO20"))
net("BUZZER", ("U1", "IO10"), ("Q1", "B"))
net("USB_DN", ("U1", "IO18"))
net("USB_DP", ("U1", "IO19"))
for i in range(16):
    net("+3V3", (f"J{i+2}", "VCC"))
    net("GND", (f"J{i+2}", "GND"))

def esc(s): return '"%s"' % s
out = ["(export (version D)", "  (design (source gen_netlist.py))", "  (components"]
for ref, (val, fp) in PARTS.items():
    out.append(f"    (comp (ref {ref}) (value {esc(val)}) (footprint {esc(fp)}))")
out.append("  )")
out.append("  (nets")
for code, (name, pins) in enumerate(sorted(nets.items()), 1):
    out.append(f"    (net (code {code}) (name {esc(name)})")
    seen = set()
    for ref, pin in pins:
        if (ref, pin) in seen: continue
        seen.add((ref, pin))
        out.append(f"      (node (ref {ref}) (pin {esc(pin)}))")
    out.append("    )")
out.append("  )")
out.append(")")
print("\n".join(out))
