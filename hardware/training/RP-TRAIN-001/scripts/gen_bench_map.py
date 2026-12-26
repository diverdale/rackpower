#!/usr/bin/env python3
"""Generate printable high-resolution Bench Qualification Map (Letter Landscape PDF + 300 DPI PNG) for RP-TRAIN-001 Rev A."""
import json
from pathlib import Path
import pcbnew
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
board = pcbnew.LoadBoard(str(ROOT / "kicad" / "RP-TRAIN-001.kicad_pcb"))
manifest = json.loads((ROOT / "kicad" / "net_manifest.json").read_text())

pdf_out = ROOT / "docs" / "RP-TRAIN-001_Bench_Map.pdf"
W_PT, H_PT = landscape(letter) # 792 x 612 pt
c = canvas.Canvas(str(pdf_out), pagesize=landscape(letter))

# Header bar
c.setFillColor(colors.HexColor("#3E1F6B"))
c.rect(0, H_PT - 38, W_PT, 38, fill=1, stroke=0)
c.setFillColor(colors.white)
c.setFont("Helvetica-Bold", 12)
c.drawString(18, H_PT - 16, "RACKPOWER LABS  |  RP-TRAIN-001 REV A — BENCH QUALIFICATION & TEST-POINT MAP")
c.setFont("Helvetica", 8.0)
c.drawString(18, H_PT - 30, "Sprint 000  |  50x50 mm 2-Layer FR4 ENIG  |  Printable Bench Reference (UNPOWERED except Z7 5.0V LED)")

# PCB Map area (left 540 pt, 50x50 mm scaled at 10.4 pt/mm = 520 x 520 pt!)
SC = 10.2
OX = 22.0
OY = 38.0 # bottom of 50mm board -> top is OY + 50*SC = 548 pt (under 574 pt header!)
def bx(x_mm): return OX + x_mm * SC
def by(y_mm): return OY + (50.0 - y_mm) * SC # KiCad Y down -> PDF Y up

# Board background
c.setFillColor(colors.HexColor("#F8F6FC"))
c.setStrokeColor(colors.HexColor("#3E1F6B"))
c.setLineWidth(1.5)
c.rect(bx(0), by(50), 50 * SC, 50 * SC, fill=1, stroke=1)

# Zone separator lines
c.setStrokeColor(colors.HexColor("#B8A8D4"))
c.setLineWidth(0.7)
for yy in (7.6, 21.8, 35.8):
    c.line(bx(1.0), by(yy), bx(49.0), by(yy))

# Draw J2 keepout rule area
j2 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J2")
jx, jy = pcbnew.ToMM(j2.GetPosition().x), pcbnew.ToMM(j2.GetPosition().y)
c.setFillColor(colors.HexColor("#E8F5E9"))
c.setStrokeColor(colors.HexColor("#2E7D32"))
c.setLineWidth(0.8)
c.rect(bx(jx - 3.20), by(jy + 0.95), 6.40 * SC, 1.90 * SC, fill=1, stroke=1)

# Draw Z6 thermal plane
c.setFillColor(colors.HexColor("#EFE6FF"))
c.setStrokeColor(colors.HexColor("#7E57C2"))
c.rect(bx(34.8), by(16.0), 6.2 * SC, 5.6 * SC, fill=1, stroke=1)

# Draw F.Cu & B.Cu tracks faintly for orientation
for t in board.GetTracks():
    if isinstance(t, pcbnew.PCB_VIA): continue
    s, e = t.GetStart(), t.GetEnd()
    c.setStrokeColor(colors.HexColor("#D8C080") if t.GetLayer() == pcbnew.F_Cu else colors.HexColor("#B3D4FC"))
    c.setLineWidth(max(0.5, pcbnew.ToMM(t.GetWidth()) * SC * 0.6))
    c.line(bx(pcbnew.ToMM(s.x)), by(pcbnew.ToMM(s.y)), bx(pcbnew.ToMM(e.x)), by(pcbnew.ToMM(e.y)))

# Draw all footprints & pads
for fp in board.GetFootprints():
    ref = fp.GetReference()
    fx, fy = pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y)
    is_tp = ref.startswith("TP")
    for p in fp.Pads():
        px0, py0 = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
        sx, sy = pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y)
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            c.setFillColor(colors.HexColor("#CFD8DC")); c.setStrokeColor(colors.HexColor("#455A64")); c.setLineWidth(0.5)
            c.circle(bx(px0), by(py0), (sx/2)*SC, fill=1, stroke=1)
        elif is_tp:
            c.setFillColor(colors.HexColor("#FFD54F")); c.setStrokeColor(colors.HexColor("#795548")); c.setLineWidth(0.6)
            c.circle(bx(px0), by(py0), 0.55 * SC, fill=1, stroke=1)
        else:
            c.setFillColor(colors.HexColor("#FFE082")); c.setStrokeColor(colors.HexColor("#8D6E63")); c.setLineWidth(0.4)
            c.rect(bx(px0 - sx/2), by(py0 + sy/2), sx * SC, sy * SC, fill=1, stroke=1)
    # Label refdes & TP net names cleanly
    if is_tp:
        net = manifest["components"][ref]["value"]
        short_net = net.replace("U24_", "").replace("U16_", "").replace("QFN_", "Q").replace("U1_", "").replace("Q1_", "").replace("THM_", "")
        c.setFillColor(colors.HexColor("#1A1A1A"))
        c.setFont("Helvetica-Bold", 4.3)
        c.drawCentredString(bx(fx), by(fy) - 1.5, ref)
        c.setFillColor(colors.HexColor("#3E1F6B"))
        c.setFont("Helvetica", 4.2)
        dy_lbl = 6.2 if fy < 40.0 else -9.0
        c.drawCentredString(bx(fx), by(fy) + dy_lbl, short_net)
    elif not ref.startswith("H"):
        c.setFillColor(colors.HexColor("#B71C1C"))
        c.setFont("Helvetica-Bold", 6.2)
        c.drawCentredString(bx(fx), by(fy) + 1.5, ref)

# Explicit pin-1 / polarity / USB-C contact annotations
c.setFillColor(colors.HexColor("#0D47A1"))
c.setFont("Helvetica-Bold", 5.5)
c.drawString(bx(34.5), by(21.2), "J5: P1=+5V  P2=GND")
c.drawString(bx(44.8), by(21.2), "D1: K(-) left | A(+) right")
c.drawString(bx(1.5), by(35.3), "J3 (U2 SOIC-8): P1..P8 L->R")
c.drawString(bx(23.0), by(35.5), "J4 (U3 TSSOP-16): Even(top)=U3.1-8 | Odd(bot)=U3.16-9")
c.drawString(bx(5.8), by(45.5), "J1 (HRO 16P): A1/B12..B1/A12 L->R | PCB Edge y=50")
c.drawString(bx(26.0), by(44.0), "J2 (JAE 24P): Top=A1..A12 | Bot=B12..B1 (KEEPOUT green)")

# Right-side Qualification Reference Table (x = 548..778 pt)
RX = 546
c.setFillColor(colors.HexColor("#3E1F6B"))
c.setFont("Helvetica-Bold", 9.5)
c.drawString(RX, H_PT - 55, "ZONE DMM QUALIFICATION KEY")

rows = [
    ("Z1 PASSIVES (Resistance, +/-2%)", [
        "1206 (R1+R2): R12_A to R12_B = 2.00 kOhm",
        "0805 (R3+R4): R34_A to R34_B = 4.40 kOhm",
        "0603 (R5+R6): R56_A to R56_B = 9.40 kOhm",
        "0402 (R7+R8): R78_A to R78_B = 20.0 kOhm",
    ]),
    ("Z2 REWORK (Sacrificial)", [
        "R9 (1206), R10 (0805), R11 (0603), R12 (0402)",
        "Intentionally isolated pads (8 NC pads).",
    ]),
    ("Z6 THERMAL (Resistance, +/-2%)", [
        "R13 (direct 1.2mm Cu): PLANE-R13 = 1.00 kOhm",
        "R14 (0.25mm relief):   PLANE-R14 = 1.00 kOhm",
    ]),
    ("Z7 5V LED (Optional Powered Test)", [
        "Apply isolated 5.0V DC (20mA lim) to J5:",
        "Pin 1 = +5V, Pin 2 = GND -> ~8.5 mA green LED.",
    ]),
    ("Z3 SOT/SOIC (Diode Mode, Unpowered)", [
        "Q1 (MMBT3904): Red=B->E & B->C: 0.55-0.75V",
        "U1 (74LVC2G04): Red=P2(GND)->I/O: 0.45-0.75V",
        "U2 (LM358 on J3 P1-8): Record known-good;",
        "  verify no adj <20R & P4(GND)->P8(VCC) ~0.6V.",
    ]),
    ("Z4 TSSOP-16 (U3 on J4 2x8 Header)", [
        "Red=J4.16(P8 GND) -> all 14 I/O: 0.45-0.75V",
        "Even J4.2..16 = U3.1..8; Odd J4.1..15 = U3.16..9",
    ]),
    ("Z5 QFN-16 (U4 + Center Tented Via)", [
        "Red=Q8(GND) -> all 14 I/O TPs: 0.45-0.75V",
        "EP: 54.9% windowpane paste + center via -> TP_EP",
    ]),
    ("Z8 USB-C 16P (J1) & Z9 USB-C 24P (J2)", [
        "Plug REMOVED: all adj TP pairs = OL (>1 MOhm)",
        "Plug INSERTED (eLabGuy USB3.1-CM-CM-V1A):",
        "  Each TP <-> matching plug pin < 2.0 Ohm.",
        "  J1: 12 TPs + SHLD | J2: A1-12, B1-12 + SHLD",
    ]),
]

yy = H_PT - 72
for title, lines in rows:
    c.setFillColor(colors.HexColor("#3E1F6B"))
    c.setFont("Helvetica-Bold", 7.6)
    c.drawString(RX, yy, title)
    yy -= 10.5
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 6.8)
    for ln in lines:
        c.drawString(RX + 4, yy, ln)
        yy -= 9.2
    yy -= 4.5

c.showPage()
c.save()
print("Saved", pdf_out)
