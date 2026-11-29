#!/usr/bin/env python3
"""Builds concepts.html (inline SVG figures + small interactive grid). Run: python3 build.py"""
import math

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")

MARK = lambda i: f'<defs><marker id="ar-{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>'

def txt(x, y, s, cls="svg-t", anchor="start"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{esc(s)}</text>'

def box(x, y, w, h, title, sub="", cls="f-surface", extra=""):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{cls} s-ink {extra}"/>'
    if sub:
        out += txt(x + w/2, y + h/2 - 3, title, "svg-t svg-b", "middle")
        out += txt(x + w/2, y + h/2 + 14, sub, "svg-s", "middle")
    else:
        out += txt(x + w/2, y + h/2 + 4, title, "svg-t svg-b", "middle")
    return out

def arrow(pts, i, cls="s-ink"):
    p = " ".join(f"{a},{b}" for a, b in pts)
    return f'<polyline points="{p}" fill="none" class="{cls}" stroke-width="1.6" marker-end="url(#ar-{i})"/>'

# ---------------- Figure A: one cell, cross-section ----------------
def fig_a():
    s = ['<svg viewBox="0 -30 680 330" role="img" aria-label="Side view of one dose cell: hinged lid with an LED and a magnet, a reed switch in the wall, two pills inside, and an optional load cell under the floor" class="fig">', MARK("a")]
    # cell body
    s.append('<rect x="190" y="130" width="220" height="100" class="f-surface s-ink" stroke-width="1.6"/>')
    # pills
    s.append('<ellipse cx="250" cy="216" rx="17" ry="7" class="f-pill s-ink"/>')
    s.append('<ellipse cx="292" cy="216" rx="17" ry="7" class="f-pill s-ink"/>')
    # lid closed
    s.append('<rect x="184" y="114" width="232" height="16" rx="2" class="f-lid s-ink" stroke-width="1.6"/>')
    # LED + rays
    s.append('<circle cx="226" cy="122" r="5" class="f-due"/>')
    for dx, dy in [(-10, -8), (0, -12), (10, -8)]:
        s.append(f'<line x1="{226+dx*0.6}" y1="{122+dy*0.6}" x2="{226+dx*1.3}" y2="{122+dy*1.3}" class="s-due" stroke-width="1.6"/>')
    # magnet + reed
    s.append('<rect x="388" y="118" width="22" height="12" class="f-accent s-ink"/>')
    s.append('<rect x="388" y="136" width="22" height="9" class="f-reed s-ink"/>')
    # hinge and open lid
    s.append('<circle cx="184" cy="114" r="4" class="f-ink"/>')
    s.append('<line x1="184" y1="114" x2="385" y2="-2" class="s-ink" stroke-width="9" stroke-dasharray="7 5" opacity=".35"/>')
    s.append(txt(345, 44, "lid open at 30°", "svg-s"))
    # load cell
    s.append('<rect x="210" y="238" width="180" height="14" rx="2" class="s-ink f-none" stroke-width="1.4" stroke-dasharray="5 4"/>')
    s.append('<line x1="230" y1="230" x2="230" y2="238" class="s-ink"/><line x1="370" y1="230" x2="370" y2="238" class="s-ink"/>')
    # labels left
    s.append(txt(170, 125, "LED on the lid", "svg-t", "end")); s.append(txt(170, 141, "amber = take now", "svg-s", "end"))
    s.append('<line x1="174" y1="122" x2="219" y2="122" class="s-line"/>')
    s.append(txt(170, 216, "pills for ONE dose", "svg-t", "end")); s.append('<line x1="174" y1="214" x2="231" y2="214" class="s-line"/>')
    # labels right
    s.append(txt(424, 124, "magnet in the lid", "svg-t")); s.append('<line x1="412" y1="124" x2="422" y2="124" class="s-line"/>')
    s.append(txt(424, 144, "reed switch in the wall", "svg-t")); s.append('<line x1="412" y1="141" x2="422" y2="141" class="s-line"/>')
    s.append(txt(424, 160, "closed = magnet next to it", "svg-s"))
    s.append(txt(424, 175, "open = switch opens, event logged", "svg-s"))
    s.append(txt(424, 252, "load cell (optional)", "svg-t")); s.append('<line x1="392" y1="246" x2="422" y2="248" class="s-line"/>')
    s.append(txt(424, 267, "checks empty vs. not empty", "svg-s"))
    s.append('</svg>')
    return "".join(s)

# ---------------- Figure B: dose cycle ----------------
def fig_b():
    s = ['<svg viewBox="0 0 800 270" role="img" aria-label="Life of one dose: scheduled, due, opened, taken; if not opened in the window it becomes missed, and can still be opened late" class="fig">', MARK("b")]
    s.append(box(10, 40, 150, 58, "Scheduled", "LED off"))
    s.append(box(230, 40, 150, 58, "Due", "LED amber + buzzer", extra="n-due"))
    s.append(box(450, 40, 150, 58, "Opened", "reed opens, time logged"))
    s.append(box(650, 40, 140, 58, "Taken", "LED green, app told", extra="n-ok"))
    s.append(box(230, 170, 150, 58, "Missed", "push to relatives", extra="n-miss"))
    s.append(txt(305, 248, "SMS if WiFi is down", "svg-s", "middle"))
    s.append(arrow([(160, 69), (228, 69)], "b")); s.append(txt(194, 60, "dose time", "svg-s", "middle"))
    s.append(arrow([(380, 69), (448, 69)], "b")); s.append(txt(414, 60, "lid lifted", "svg-s", "middle"))
    s.append(arrow([(600, 69), (648, 69)], "b")); s.append(txt(624, 60, "closed", "svg-s", "middle"))
    s.append(arrow([(305, 98), (305, 168)], "b")); s.append(txt(313, 138, "no open within 30 min", "svg-s"))
    s.append(arrow([(380, 199), (525, 199), (525, 100)], "b")); s.append(txt(533, 160, "opened late", "svg-s"))
    s.append('</svg>')
    return "".join(s)

# ---------------- Figure D: system of the most complete box ----------------
def fig_d():
    s = ['<svg viewBox="0 0 920 570" role="img" aria-label="System diagram of the most complete box: a chain of 28 dose cells and 4 stock bins feeding a hub with ESP32, RTC, IMU, GSM, buzzer, display and battery; the hub talks WiFi to the cloud and apps, and SMS to a relative" class="fig">', MARK("d")]
    s.append('<rect x="8" y="8" width="650" height="550" rx="10" class="f-none s-line" stroke-width="1.4" stroke-dasharray="6 5"/>')
    s.append(txt(22, 30, "Inside the box", "svg-s"))
    # chain
    for i, (y, t) in enumerate([(50, "Dose cell 1"), (140, "Dose cell 2"), (250, "Dose cell 28")]):
        s.append(box(30, y, 230, 66, t, "reed · LED · load cell + HX711 · 74HC165"))
    s.append(txt(145, 226, "· · ·   25 more cells", "svg-s", "middle"))
    s.append(arrow([(145, 116), (145, 138)], "d")); s.append(txt(155, 131, "daisy chain", "svg-s")); s.append(arrow([(145, 234), (145, 248)], "d"))
    s.append(box(30, 350, 230, 66, "Stock bins 1 to 4", "load cell + HX711 · low-level IR"))
    s.append(arrow([(145, 316), (145, 348)], "d"))
    s.append('<rect x="30" y="440" width="230" height="90" rx="6" class="f-pill s-ink"/>')
    s.append(txt(145, 468, "Shared bus wires", "svg-t svg-b", "middle"))
    s.append(txt(145, 490, "SCK · LOAD · CLK · SER", "svg-s", "middle"))
    s.append(txt(145, 508, "LED data · 3V3 · GND", "svg-s", "middle"))
    # hub
    s.append('<rect x="320" y="50" width="310" height="440" rx="8" class="f-surface s-ink" stroke-width="1.8"/>')
    s.append(txt(475, 74, "Hub PCB", "svg-t svg-b", "middle"))
    rows = [("ESP32-C3", "WiFi + BLE, schedule, counting"), ("RTC", "time through power loss"), ("IMU", "level + still gate for weighing"),
            ("GSM module", "SMS fallback"), ("Buzzer + speaker", "reminders, spoken prompts"), ("Display + big button", "today's doses, 'I took it'"),
            ("Battery + charger + protection", "keeps reminders alive in a power cut")]
    for i, (a, b) in enumerate(rows):
        y = 90 + i * 56
        s.append(f'<rect x="338" y="{y}" width="274" height="46" rx="5" class="f-lid s-line"/>')
        s.append(txt(350, y + 20, a, "svg-t svg-b")); s.append(txt(350, y + 37, b, "svg-s"))
    s.append(arrow([(262, 170), (318, 170)], "d")); s.append(txt(290, 160, "bus", "svg-s", "middle"))
    # power in
    s.append(box(320, 515, 310, 34, "USB-C 5 V in", "", "f-pill"))
    s.append(arrow([(475, 515), (475, 492)], "d"))
    # outside
    s.append(box(700, 70, 200, 60, "Cloud", "database + push service"))
    s.append(box(700, 220, 200, 60, "Phone apps", "patient + relatives"))
    s.append(box(700, 420, 200, 60, "Relative's phone", "receives SMS"))
    s.append(arrow([(612, 100), (698, 100)], "d")); s.append(txt(680, 88, "WiFi", "svg-s", "middle"))
    s.append(txt(680, 118, "events", "svg-s", "middle"))
    s.append(arrow([(800, 130), (800, 218)], "d")); s.append(txt(808, 178, "push, schedule edits", "svg-s"))
    s.append(arrow([(612, 270), (680, 270), (680, 450), (698, 450)], "d")); s.append(txt(688, 372, "SMS", "svg-s"))
    s.append('</svg>')
    return "".join(s)

# ---------------- Figure E: isometric concept picture ----------------
S = 1.45; C = math.sqrt(3) / 2
Wd, Dp, H = 330, 200, 60
OX, OY = 398 + 0, 134 + 40
def P(x, y, z): return (OX + (x - y) * C * S, OY + (x + y) * 0.5 * S - z * S)
def poly(pts, cls, extra=""):
    return f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" class="{cls}" {extra}/>'
def prism(x0, y0, x1, y1, z0, z1, ct, cl, cr, sw="s-edge"):
    out = poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], cr + " " + sw)
    out += poly([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], cl + " " + sw)
    out += poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], ct + " " + sw)
    return out
def ring(cx, cy, z, r, cls, n=14):
    return poly([P(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z) for k in range(n)], cls)
def plane_x(y, z, xw=None): return P(Wd if xw is None else xw, y, z)

def fig_e():
    s = ['<svg viewBox="0 0 960 600" role="img" aria-label="Concept picture of the finished box: a weekly grid of 28 small lids with an LED on each, day labels on the front edge, and a display, button, speaker and USB-C port on the short side" class="fig">']
    # shadow
    cx, cy = P(Wd / 2, Dp / 2, 0)
    s.append(f'<ellipse cx="{cx:.0f}" cy="{cy+34:.0f}" rx="300" ry="46" class="f-shadow"/>')
    s.append(prism(0, 0, Wd, Dp, 0, H, "f-btop", "f-bleft", "f-bright"))
    pitch_x, pitch_y, lw, ld = 43, 44, 36, 36
    x0, y0 = (Wd - 7 * pitch_x) / 2 + 3, 14
    state = {}
    for c in range(7):
        for r in range(4):
            state[(c, r)] = "off"
    for c, r in [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 3), (2, 0)]: state[(c, r)] = "ok"
    state[(1, 2)] = "miss"; state[(2, 1)] = "due"
    # draw back to front: larger x+y later
    order = sorted([(c, r) for c in range(7) for r in range(4)], key=lambda t: t[0] + t[1])
    leds = []
    for c, r in order:
        xa, ya = x0 + c * pitch_x, y0 + r * pitch_y
        s.append(prism(xa, ya, xa + lw, ya + ld, H, H + 4, "f-ltop", "f-lleft", "f-lright", "s-edge-thin"))
        # grip notch + LED near front edge of lid
        s.append(poly([P(xa + 8, ya + ld - 9, H + 4), P(xa + lw - 8, ya + ld - 9, H + 4), P(xa + lw - 8, ya + ld - 6, H + 4), P(xa + 8, ya + ld - 6, H + 4)], "f-grip"))
        st = state[(c, r)]
        s.append(ring(xa + lw / 2, ya + 12, H + 4, 4.6, {"ok": "f-ok", "due": "f-due", "miss": "f-miss", "off": "f-ledoff"}[st]))
    # day labels on long front face
    for c, d in enumerate(["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]):
        px, py = P(x0 + c * pitch_x + lw / 2, Dp, H - 14)
        s.append(f'<text transform="translate({px:.1f},{py:.1f}) skewY(30)" class="face-t" text-anchor="middle">{d}</text>')
    # right (short) face: display, button, speaker, usb
    disp = [plane_x(40, 44), plane_x(140, 44), plane_x(140, 18), plane_x(40, 18)]
    s.append(poly(disp, "f-screen s-edge-thin"))
    tx, ty = plane_x(132, 33)
    s.append(f'<text transform="translate({tx:.1f},{ty:.1f}) skewY(-30)" class="face-d">WED  19:00</text>')
    tx, ty = plane_x(132, 24)
    s.append(f'<text transform="translate({tx:.1f},{ty:.1f}) skewY(-30)" class="face-d2">take 2 pills</text>')
    # big button
    bpts = [plane_x(168 + 11 * math.cos(2 * math.pi * k / 16), 31 + 11 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    s.append(poly(bpts, "f-ok s-edge-thin"))
    # speaker slits
    for k in range(4):
        a, b = plane_x(46 + k * 9, 8), plane_x(46 + k * 9, 14)
        s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" class="s-slit"/>')
    u = [plane_x(150, 9), plane_x(172, 9), plane_x(172, 14), plane_x(150, 14)]
    s.append(poly(u, "f-ledoff s-edge-thin"))
    # callouts (point -> label)
    def callout(pt, tx_, ty_, lines, side):
        w = 190
        ex = tx_ + w if side == "L" else tx_
        o = f'<line x1="{pt[0]:.1f}" y1="{pt[1]:.1f}" x2="{ex}" y2="{ty_}" class="s-line"/>'
        o += f'<line x1="{tx_}" y1="{ty_}" x2="{tx_+w}" y2="{ty_}" class="s-line"/>'
        o += f'<circle cx="{pt[0]:.1f}" cy="{pt[1]:.1f}" r="3" class="f-ink"/>'
        for i, l in enumerate(lines):
            o += txt(tx_, ty_ - 22 + i * 16, l, "svg-t svg-b" if i == 0 else "svg-s", "start")
        return o
    lid = P(x0 + 4 * pitch_x + lw / 2, y0 + 1 * pitch_y + ld / 2, H + 4)
    s.append(callout(lid, 730, 70, ["28 lids, one per dose", "7 days x 4 times a day"], "R"))
    led = P(x0 + 2 * pitch_x + lw / 2, y0 + 1 * pitch_y + 12, H + 4)
    s.append(callout(led, 20, 70, ["LED on each lid", "amber = take this one now"], "L"))
    dl = P(x0 + 0 * pitch_x + lw / 2, Dp, H - 30)
    s.append(callout(dl, 20, 470, ["Day labels", "on the front edge"], "L"))
    ds = plane_x(86, 44)
    s.append(callout(ds, 740, 300, ["Display + big green button", "today's doses, 'I took it'"], "R"))
    sp = plane_x(56, 12)
    s.append(callout(sp, 790, 440, ["Speaker + USB-C", "reminders, power"], "R"))
    base = P(Wd * 0.45, Dp, 14)
    s.append(callout(base, 20, 575, ["Base holds the hub", "WiFi, GSM, RTC, battery, IMU"], "L"))
    s.append('</svg>')
    return "".join(s)

TEMPLATE = open("template.html", encoding="utf-8").read()
html = (TEMPLATE.replace("{{FIG_A}}", fig_a()).replace("{{FIG_B}}", fig_b())
        .replace("{{FIG_D}}", fig_d()).replace("{{FIG_E}}", fig_e()))
open("concepts.html", "w", encoding="utf-8").write(html)
print("wrote concepts.html", len(html), "bytes")
