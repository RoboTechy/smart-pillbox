#!/usr/bin/env python3
"""Builds component_list.html from the table below. Then render with: node render_pdf.js"""
# (part, role, qty_basic, qty_complete, unit_lo, unit_hi, note)
# Prices are rough single-unit estimates in USD, NOT quotes. "L" = checked against live listings in the original handoff.
HUB = [
 ("ESP32-C3-MINI-1", "MCU, WiFi, BLE", 1, 1, 2.0, 3.0, ""),
 ("GSM module (TBD)", "SMS fallback", 0, 1, 3.0, 15.0, "Module depends on your country/network. Air780E is probably LTE Cat.1, not 2G [VERIFY]. Plus SIM fee."),
 ("SIM holder + GSM antenna", "Needed with the GSM module", 0, 1, 1.0, 2.0, ""),
 ("Accelerometer (LIS2DH12-class or MPU6050)", "Level + still gate for weighing", 1, 1, 1.0, 2.0, "Can be omitted in the basic (lid-only) box"),
 ("RTC: DS3231M, or ESP32 internal RTC + SNTP", "Time through power loss", 1, 1, 0.0, 1.5, "Internal RTC costs nothing"),
 ("18650 cell + holder", "Backup power", 1, 1, 2.0, 4.0, ""),
 ("Battery protection (DW01 + FS8205 class)", "Over-discharge / short protection", 1, 1, 0.3, 0.5, "Missing in first draft"),
 ("Li-ion charger (MCP73831 or power-path IC)", "Charging", 1, 1, 0.3, 1.5, ""),
 ("3.3 V LDO (ME6211 class)", "Logic supply", 1, 1, 0.3, 0.3, ""),
 ("Sensor-rail load switch", "Power-gates load cells + HX711s", 0, 1, 0.3, 0.5, "Needed only with weighing"),
 ("Buzzer", "Audible reminder", 1, 1, 0.3, 0.5, ""),
 ("Speaker + small amplifier", "Spoken prompts", 0, 1, 1.0, 3.0, "Optional"),
 ("Display (e-ink or OLED)", "Today's doses", 0, 1, 3.0, 8.0, "Optional"),
 ("Big tactile button", "'I took it'", 1, 1, 0.5, 1.0, ""),
 ("USB-C connector + ESD protection", "5 V input, flashing", 1, 1, 0.5, 1.0, "USB data pins GPIO18/19 left free for flashing"),
 ("Hub PCB (2-layer, small batch)", "", 1, 1, 3.0, 7.0, "Size depends on topology decision"),
 ("Passives, connectors, wiring", "", 1, 1, 2.0, 3.0, ""),
]
CELL = [  # per dose cell, x28
 ("Reed switch", "Lid open / closed", 28, 28, 0.2, 0.2, ""),
 ("Small magnet", "Sits in the lid", 28, 28, 0.1, 0.1, ""),
 ("WS2812-class LED", "Amber / green / red state", 28, 28, 0.15, 0.2, "Power from battery rail, low brightness"),
 ("74HC165 shift register", "Joins this cell to the daisy chain", 28, 28, 0.15, 0.15, "Proposed per-module topology"),
 ("Cell connector (daisy chain)", "Bus: SCK, LOAD, CLK, SER, LED, 3V3, GND", 28, 28, 0.3, 0.3, ""),
 ("Cell PCB", "", 28, 28, 0.3, 0.8, ""),
 ("Load cell, ~100 g class", "Optional: empty vs. not empty", 0, 28, 1.8, 3.0, "Price class checked on listings (L). TAL221-class is 0.6 mV/V; unproven for single pills"),
 ("HX711 (bare chip)", "24-bit ADC for the load cell", 0, 28, 0.15, 0.3, "Price class checked on listings (L). 50 nV @ 10 SPS per datasheet quote"),
 ("Cell body + lid (3D printed / molded)", "", 28, 28, 0.5, 1.5, "Estimate; mechanics not designed yet"),
]
BIN = [  # stock bins, x4
 ("Load cell, ~500 g class", "Coarse stock weight", 0, 4, 2.0, 5.0, ""),
 ("HX711 (bare chip)", "24-bit ADC", 0, 4, 0.15, 0.3, ""),
 ("IR reflective sensor", "Low-level detection", 0, 4, 0.3, 0.5, ""),
 ("Bin + bin connector + PCB", "", 0, 4, 1.0, 2.0, ""),
]
OTHER = [
 ("Enclosure (3D printed / laser cut)", "", 1, 1, 10.0, 25.0, "Least certain number"),
 ("Non-slip feet, screws, harnesses", "", 1, 1, 1.0, 3.0, ""),
]
SECTIONS = [("A. Hub (once)", HUB), ("B. Dose cells (28 in the full box)", CELL), ("C. Stock bins (4, complete box only)", BIN), ("D. Enclosure and hardware", OTHER)]

def money(x): return f"${x:,.2f}".replace(".00", "") if x == int(x) else f"${x:,.2f}"
def rng(lo, hi): return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"

def totals(col):
    lo = hi = 0.0
    for _, rows in SECTIONS:
        for r in rows:
            q = r[col]; lo += q * r[4]; hi += q * r[5]
    return lo, hi

rows_html = ""
for title, rows in SECTIONS:
    rows_html += f'<tr class="sec"><td colspan="7">{title}</td></tr>'
    for part, role, qb, qc, lo, hi, note in rows:
        rows_html += ("<tr>"
            f"<td class='p'>{part}<div class='r'>{role}</div></td>"
            f"<td class='n'>{qb or '-'}</td><td class='n'>{qc or '-'}</td>"
            f"<td class='n'>{rng(lo, hi)}</td>"
            f"<td class='n'>{rng(qb*lo, qb*hi) if qb else '-'}</td><td class='n'>{rng(qc*lo, qc*hi) if qc else '-'}</td>"
            f"<td class='t'>{note}</td></tr>")
bl, bh = totals(2); cl, ch = totals(3)
HTML = f"""<!doctype html><html><head><meta charset="utf-8"><title>Smart Pillbox - Component List</title><style>
@page {{ size: A4 landscape; margin: 14mm 12mm; }}
body {{ font: 9.5pt/1.35 'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif; color: #14202b; margin: 0; }}
h1 {{ font-size: 20pt; margin: 0 0 2mm; }} .sub {{ color: #566678; margin: 0 0 5mm; max-width: 230mm; }}
table {{ width: 100%; border-collapse: collapse; }}
th {{ text-align: left; font-size: 8pt; text-transform: uppercase; letter-spacing: .05em; color: #566678; border-bottom: 1.5px solid #14202b; padding: 1.5mm 2mm; }}
th.n, td.n {{ text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }}
td {{ padding: 1.4mm 2mm; border-bottom: .5px solid #d3dbe4; vertical-align: top; }}
td.p {{ font-weight: 600; width: 62mm; }} .r {{ font-weight: 400; color: #566678; font-size: 8.3pt; }}
td.t {{ color: #3a4a5a; font-size: 8.3pt; width: 62mm; }}
tr.sec td {{ background: #e9eff4; font-weight: 600; padding: 2mm; border-bottom: 1px solid #b9c5d0; }}
tr {{ break-inside: avoid; }}
tr.tot td {{ font-weight: 700; border-top: 1.5px solid #14202b; border-bottom: none; padding-top: 2.5mm; }}
.box {{ border: 1px solid #d3dbe4; border-radius: 3mm; padding: 3mm 4mm; margin-top: 5mm; font-size: 8.8pt; break-inside: avoid; }}
.box b {{ font-weight: 600; }} ul {{ margin: 1mm 0 0 4mm; padding: 0; }}
</style></head><body>
<h1>Smart Modular Pillbox: component list</h1>
<p class="sub">Two versions of the one-cell-per-dose box. <b>Basic</b> counts lid openings only (reed switch, LED, buzzer). <b>Complete</b> adds a load cell per dose cell, four stock bins, GSM, display and speaker. Cost is shown for reference only.</p>
<table>
<tr><th>Component</th><th class="n">Qty basic</th><th class="n">Qty complete</th><th class="n">Unit (est.)</th><th class="n">Basic total</th><th class="n">Complete total</th><th>Notes</th></tr>
{rows_html}
<tr class="tot"><td>Estimated total (single units)</td><td></td><td></td><td></td><td class="n">{rng(bl, bh)}</td><td class="n">{rng(cl, ch)}</td><td></td></tr>
</table>
<div class="box"><b>How to read the numbers.</b>
<ul>
<li>Prices are rough single-unit estimates in USD, not quotes. Only the HX711 and load-cell price classes were checked on live listings (marked L); everything else is an estimate to re-quote before ordering.</li>
<li>The GSM module is not chosen. It depends on your country and network, and it carries a SIM fee on top of the part cost.</li>
<li>The load cells and HX711s in the complete box are unproven for single-pill sensing. They depend on your pill-weight test. The basic box does not need them.</li>
<li>The per-cell 74HC165 chain is the recommended topology but not yet decided. The earlier hub-star design needs different hub parts and a larger hub PCB.</li>
<li>Mechanics (cells, lids, load-cell mounts) are not designed, so the plastic and enclosure lines are the least certain.</li>
</ul></div>
</body></html>"""
open("component_list.html", "w", encoding="utf-8").write(HTML)
print("basic", rng(bl, bh), "complete", rng(cl, ch))
