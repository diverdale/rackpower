#!/usr/bin/env python3
"""Generate BOM CSV and Assembly/Qualification Markdown + PDF for RP-TRAIN-001 Rev A (portable)."""
import csv
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)

def usd(v, d=2):
    return "$" + format(v, f".{d}f")

BOM = [
    ("R1,R2,R9,R13,R14", 5, "1.0k 1%", "1206 (3216M)", "N/A (2-pad)", "YAGEO", "RC1206FR-071KL", "C131398",
     "DK: 311-1.00KFRCT-ND / Mouser: 603-RC1206FR-071KL (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/b426be3ce22c6de3e0c3a2248e49159e.pdf?productCode=C131398",
     "https://www.lcsc.com/product-detail/C131398.html", 0.0063, 100, "LCSC live IN STOCK (2.6M)"),
    ("R3,R4,R10", 3, "2.2k 1%", "0805 (2012M)", "N/A (2-pad)", "UNI-ROYAL", "0805W8F2201T5E", "C17520",
     "Alt YAGEO RC0805FR-072K2L (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C17520",
     "https://www.lcsc.com/product-detail/C17520.html", 0.0035, 100, "LCSC live IN STOCK (1.15M)"),
    ("R5,R6,R11", 3, "4.7k 1%", "0603 (1608M)", "N/A (2-pad)", "UNI-ROYAL", "0603WAF4701T5E", "C23162",
     "Alt YAGEO RC0603FR-074K7L (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23162",
     "https://www.lcsc.com/product-detail/C23162.html", 0.0014, 100, "LCSC live IN STOCK (8.6M)"),
    ("R7,R8,R12", 3, "10k 1%", "0402 (1005M)", "N/A (2-pad)", "YAGEO", "RC0402FR-0710KL", "C60490",
     "DK: 311-10.0KLRCT-ND / Mouser: 603-RC0402FR-0710KL (unverified live)",
     "https://www.lcsc.com/product-detail/C60490.html",
     "https://www.lcsc.com/product-detail/C60490.html", 0.0011, 100, "LCSC live IN STOCK (6.7M)"),
    ("R15", 1, "330R 1%", "0805 (2012M)", "N/A (2-pad)", "UNI-ROYAL", "0805W8F3300T5E", "C17630",
     "Alt YAGEO RC0805FR-07330RL (unverified live)",
     "https://www.lcsc.com/product-detail/C17630.html",
     "https://www.lcsc.com/product-detail/C17630.html", 0.0029, 100, "LCSC live IN STOCK (529k)"),
    ("D1", 1, "Green LED (2.0-2.4V, 20mA)", "0805 (2012M)", "N/A (2-pad)", "Lite-On", "LTST-C170KGKT", "C98221",
     "DK: 160-1415-1-ND / Mouser: 859-LTST-C170KGKT (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/df825b6c68a749899bf3cb9f98af74d4.pdf?productCode=C98221",
     "https://www.lcsc.com/product-detail/C98221.html", 0.0292, 20, "LCSC live IN STOCK (78k)"),
    ("Q1", 1, "NPN 40V 200mA", "SOT-23-3", "0.95 mm", "onsemi", "MMBT3904LT1G", "C81464",
     "DK: MMBT3904LT1GOSCT-ND / Mouser: 863-MMBT3904LT1G (unverified live)",
     "https://www.lcsc.com/product-detail/C81464.html",
     "https://www.lcsc.com/product-detail/C81464.html", 0.0164, 50, "LCSC live IN STOCK (897k)"),
    ("U1", 1, "Dual Inverter", "SOT-23-6", "0.95 mm", "Texas Instruments", "SN74LVC2G04DBVR", "C10428",
     "DK: 296-13008-1-ND / Mouser: 595-SN74LVC2G04DBVR (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/c2df964cf8094ec5845fe4bb581cbd1b.pdf?productCode=C10428",
     "https://www.lcsc.com/product-detail/C10428.html", 0.4946, 1, "LCSC live IN STOCK (61k)"),
    ("U2", 1, "Dual Op-Amp", "SOIC-8", "1.27 mm", "Texas Instruments", "LM358DR", "C5423",
     "DK: 296-1014-1-ND / Mouser: 595-LM358DR (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/15e76e5a54e249468598e3cd1deb82d5.pdf?productCode=C5423",
     "https://www.lcsc.com/product-detail/C5423.html", 0.0751, 5, "LCSC live IN STOCK (147k)"),
    ("U3", 1, "8-Bit Shift Register", "TSSOP-16", "0.65 mm", "Texas Instruments", "SN74HC595PWR", "C273642",
     "DK: 296-8306-1-ND / Mouser: 595-SN74HC595PWR (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/0990900c43d01216a3b6b6ae2ab79299.pdf?productCode=C273642",
     "https://www.lcsc.com/product-detail/C273642.html", 0.1240, 5, "LCSC live IN STOCK (150k)"),
    ("U4", 1, "8-Bit Shift Register (EP)", "QFN-16-1EP (3x3mm)", "0.50 mm", "HGSEMI", "HG74HC595LQ/TR", "C53200146",
     "Alt TI SN74HC595RGYR (VQFN-16, DK/Mouser unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/8638ce965478bbe5e3ba03af5dec27b7.pdf?productCode=C53200146",
     "https://www.lcsc.com/product-detail/C53200146.html", 0.1102, 5, "LCSC live IN STOCK (4.0k) + PDF verified"),
    ("J1", 1, "USB-C 16-Pin Receptacle", "USB-C 16P Top-Mnt", "0.50 mm", "Korean Hroparts Elec", "TYPE-C-31-M-12", "C165948",
     "LCSC primary (replaces OOS GCT USB4105-GF-A; drop-in 16P)",
     "https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948",
     "https://www.lcsc.com/product-detail/C165948.html", 0.1888, 5, "LCSC live IN STOCK (168k) + PDF verified"),
    ("J2", 1, "USB-C 24-Pin Vertical Receptacle", "USB-C 24P Vert SMD", "0.50 mm", "JAE Electronics", "DX07S024WJ3R400", "C5159529",
     "DK: 670-2950-1-ND / Mouser: 656-DX07S024WJ3R400 (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/dafcee1cb8ad2f8fab8951b2d6010141.pdf?productCode=C5159529",
     "https://www.lcsc.com/product-detail/C5159529.html", 1.8544, 1, "LCSC live IN STOCK (3,990) + JAE specs verified"),
    ("J3,J5", 2, "Pin Header 1x8 (cut 1x2 for J5)", "THT 2.54mm 1x8", "2.54 mm", "Ckmtw", "B-2100S08P-A110", "C124381",
     "Alt Amphenol 68001-208HLF / Wurth 61300811121 (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/219f7e7eb5f34457895b2c164313179f.pdf?productCode=C124381",
     "https://www.lcsc.com/product-detail/C124381.html", 0.0829, 5, "LCSC live IN STOCK (19k)"),
    ("J4", 1, "Pin Header 2x8 Male Straight", "THT 2.54mm 2x8", "2.54 mm", "hanxia", "HX PZ2.54-2x8P ZZ", "C32713281",
     "Alt Amphenol 67996-216HLF / Wurth 61301621121 (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/73407e13d344b06bc54df0358f55bff7.pdf?productCode=C32713281",
     "https://www.lcsc.com/product-detail/C32713281.html", 0.1257, 5, "LCSC live IN STOCK (5,405)"),
]

bom_csv = DOCS / "RP-TRAIN-001_BOM.csv"
tot_1 = tot_3 = tot_moq = 0.0
with open(bom_csv, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designators","Qty/Board","Value/Desc","Package","Pin Pitch","Manufacturer","MPN","LCSC PN","Mouser/DigiKey Ref","Datasheet URL","Supplier URL","Unit Price (USD)","1-Board Cost (USD)","3-Board Exact Cost (USD)","MOQ","3-Board MOQ Cost (USD)","Verification Status"])
    for row in BOM:
        refs, qty, val, pkg, pitch, mfr, mpn, lcsc, dkm, ds, sup, up, moq, ver = row
        c1 = qty * up; c3 = 3 * c1; c_moq = max(3 * qty, moq) * up
        tot_1 += c1; tot_3 += c3; tot_moq += c_moq
        w.writerow([refs, qty, val, pkg, pitch, mfr, mpn, lcsc, dkm, ds, sup, f"{up:.4f}", f"{c1:.4f}", f"{c3:.4f}", moq, f"{c_moq:.4f}", ver])
    w.writerow(["TOTAL (Components)", sum(r[1] for r in BOM), "", "", "", "", "", "", "", "", "", "", f"{tot_1:.2f}", f"{tot_3:.2f}", "", f"{tot_moq:.2f}", "All 15/15 lines IN STOCK at LCSC"])

osh_sq_in = (50.0 / 25.4) ** 2
osh_fab_3 = round(osh_sq_in * 5.00, 2)

md_lines = [
    "# RackPower RP-TRAIN-001 Rev A — Assembly & Qualification Guide",
    "**Project:** RP-TRAIN-001 | **Revision:** A (Review Round 1 Updates Applied) | **Sprint:** 000 — SMD Assembly Qualification",
    "**PCB:** 50.0 x 50.0 mm, 2-Layer FR4, 1.6 mm, 1 oz Cu, ENIG, OSH Park Purple Soldermask, White Silkscreen",
    "",
    "## 1. Bare-Board Pre-Assembly Qualification (UNPOWERED — Before Soldering)",
    "1. **Visual & Mechanical Inspection:** Verify ENIG gold finish, intact purple solder mask webs between 0.50 mm pitch pads (U4, J1, J2), and clean plating on J1/J2 shell slots and J3/J4/J5 THT holes.",
    "2. **Bare-Board Open Checks (Pass = OL / > 1 MOhm):** Measure across all adjacent TP pairs in Z3, Z4, Z5, Z8, Z9; Z1 series endpoints (R12, R34, R56, R78); Z6 endpoints (R13, R14); and J5 (+5V to GND). All must read **OL**.",
    "3. **Bare-Board Continuity Checks (Pass = < 1.0 Ohm):** U4 exposed pad (top) to TP_EP and B.Cu pour via center tented via; J1 shell tabs to U16_SHLD; J2 shell tabs to U24_SHLD.",
    "",
    "## 2. Assembly Notes & QFN-16 Anti-Wicking Design (P2-003)",
    "- **Assembly Sequence:** Lowest-profile SMD first (0402 -> 0603 -> 0805 -> 1206 -> QFN-16 U4 -> SOT-23/SOIC/TSSOP -> USB-C J1, J2), then THT headers (J3, J4, J5) last.",
    "- **QFN-16 (U4) Exposed Pad & Thermal Via (P2-003):** 1.70 x 1.70 mm EP uses **4 windowpane F.Paste apertures (0.63 x 0.63 mm = 54.9% coverage, within IPC-7525 50-80%)** framing a **single center 0.254 mm tented via** with 0.113 mm radial clearance from all paste apertures (reduces solder-wicking and voiding risk on an un-plugged 2-layer OSH Park board, though it does not guarantee complete elimination).",
    "- **J2 (JAE DX07S024WJ3R400) Vertical 24-Pin USB-C:** Both 12-pin rows (A1-A12 North, B12-B1 South) are exposed gull-wing SMT leads on F.Cu with 0.230 mm gaps for visual fillet inspection and clean rework.",
    "",
    "- **QFN-16 Post-Reflow Inspection Procedure (P2-007):** (1) Inspect all 16 perimeter fillets under 10-40x magnification for uniform wetting and absence of bridges; (2) check package standoff/coplanarity to rule out floating or tilt from excess EP paste; (3) inspect bottom-side center via exit for solder bleed-through or flux residue; (4) verify DMM ESD-clamp diode drop (0.45-0.75 V, Red=GND) on all 14 I/O pins and check TP_EP continuity.\n\n## 3. Assembled-Board Qualification (UNPOWERED — Resistance & Diode Mode)",
    "**Semiconductor Note (P2-003):** Populated ICs have internal ESD protection diodes (I/O to GND/VCC) and substrate junctions. Do NOT use low-ohm continuity buzzer across IC pins — use **Diode Mode** with known probe polarity.",
    "",
    "### 3.1 Passive & Thermal Zones (DMM Resistance Mode)",
    "| Zone | Test Points | Expected | Pass Criteria | Troubleshooting |",
    "| :--- | :--- | :---: | :---: | :--- |",
    "| Z1 1206 | R12_A to R12_B | **2.00 kOhm** | 1.96 - 2.04 kOhm (+/-2%) | OL = open/tombstone; ~1.0k = 1 shorted R; <10R = bridge |",
    "| Z1 0805 | R34_A to R34_B | **4.40 kOhm** | 4.31 - 4.49 kOhm (+/-2%) | Same as above (R3, R4) |",
    "| Z1 0603 | R56_A to R56_B | **9.40 kOhm** | 9.21 - 9.59 kOhm (+/-2%) | Same as above (R5, R6) |",
    "| Z1 0402 | R78_A to R78_B | **20.0 kOhm** | 19.6 - 20.4 kOhm (+/-2%) | Same as above (R7, R8) |",
    "| Z6 Direct | THM_PLANE to THM_R13 | **1.00 kOhm** | 0.98 - 1.02 kOhm (+/-2%) | OL = cold joint on heavy 1.2 mm Cu; increase iron tip mass |",
    "| Z6 Relief | THM_PLANE to THM_R14 | **1.00 kOhm** | 0.98 - 1.02 kOhm (+/-2%) | Compare wetting speed vs R13 for thermal recovery |",
    "",
    "### 3.2 Semiconductor Zones (DMM Diode Mode — Unpowered)",
    "| Zone / Part | Probe Polarity (Red -> Black) | Expected Diode Drop | Pass / Fail Criteria |",
    "| :--- | :--- | :---: | :--- |",
    "| Z3 Q1 (MMBT3904) | Red=B, Blk=E and Red=B, Blk=C | **0.55 - 0.75 V** | Reverse = OL; C-E both ways = OL. Fail: <0.10V (short) or OL fwd (open). |",
    "| Z3 U1 (SN74LVC2G04) | Red=GND(P2), Blk=I/O(P1,3,4,6) | **0.45 - 0.75 V** | All I/O clamp to GND; outputs P4/P6 clamp to VCC (P5); 5V-tol inputs P1/P3 OL to VCC. Adj pins never <50 Ohm. |",
    "| Z3 U2 (LM358DR) | J3 pins P1-P8 vs GND(P4) | **Record known-good baseline** | Bipolar input/bias currents vary by DMM. Verify zero adjacent shorts (<20 Ohm) and GND->VCC(P8) ~0.50-0.85V. |",
    "| Z4 U3 (SN74HC595PWR) | Red=GND(P8,J4.16), Blk=all I/O | **0.45 - 0.75 V** | All 14 I/O pins clamp to GND & VCC(P16,J4.1) -> proves every TSSOP lead soldered. Adj pins never <50 Ohm. |",
    "| Z5 U4 (HG74HC595LQ) | Red=GND(P8), Blk=all 14 I/O TPs | **0.45 - 0.75 V** | Proves hidden QFN perimeter lead continuity. Record TP_EP-to-GND baseline from known-good part. |",
    "",
    "## 4. USB-C Qualification Fixture & Pin-by-Pin Test Matrix (P1-001 — UNPOWERED)",
    "- **Commercial Fixture:** Passive **24-Pin Full-Pinout USB Type-C Male Breakout Board** (2.54 mm header pitch, all 24 pins A1-A12, B1-B12 + SHLD — e.g., **eLabGuy USB3.1-CM-CM-V1A** passive male-to-male 24-pin USB-C breakout kit — see docs/datasheets/eLabGuy_USB3.1-CM-CM-V1A_Rev1.1.pdf; est. ~$12-18 USD, live price/stock unverified as elabbay.com timed out).",
    "- **Fixture Assembly & Orientation (P1-004):** eLabGuy USB3.1-CM-CM-V1A ships unassembled (1x PCB, 2x USB-C male plugs, 2x 12-pin terminal blocks, 1x 24-pin 2.54mm header) and requires soldering at least one male plug and the 2x 12-pin headers. Because USB-C is reversible, mark Side A (A1.GND) on the fixture and insert with A1 aligned to U24_A1 (flipping 180 deg swaps Row A and Row B).\n- **Mandatory Pre-Test Fixture Check:** Measure the bare breakout plug with a DMM before testing RP-TRAIN-001 to document whether GND (A1/A12/B1/B12) or VBUS (A4/A9/B4/B9) are internally bused or if CC1 has an Rp/Rd resistor. Because RP-TRAIN-001 isolates every pad on-board, individual joint continuity still passes even if the plug buses GND/VBUS.",
    "- **Step A (Plug REMOVED — Short Detection):** Verify **OL (> 1 MOhm)** across all 11 adjacent TP pairs on J1 and all 22 adjacent TP pairs on J2 (A1-A2..A11-A12, B12-B11..B2-B1) plus SHLD to nearest pads.",
    "- **Step B (Plug INSERTED — Individual Continuity < 2.0 Ohm):**",
    "  - **J1 (16P HRO TYPE-C-31-M-12):** U16_GND_L<->A1/B12, U16_VBUS_L<->A4/B9, U16_SBU2<->B8, U16_CC1<->A5, U16_DN2<->B7, U16_DP1<->A6, U16_DN1<->A7, U16_DP2<->B6, U16_SBU1<->A8, U16_CC2<->B5, U16_VBUS_R<->A9/B4, U16_GND_R<->A12/B1, U16_SHLD<->Shell.",
    "  - **J2 (24P JAE DX07S024WJ3R400):** All 12 Row A TPs (U24_A1..U24_A12 <-> Plug A1..A12), all 12 Row B TPs (U24_B1..U24_B12 <-> Plug B1..B12), and U24_SHLD <-> Plug Shell.",
    "- **Ordinary USB-C Cable Limitations (Unpowered):** An ordinary USB 2.0 C-to-C cable CANNOT test SuperSpeed pairs (A2,A3,A10,A11,B2,B3,B10,B11) or SBU1/SBU2 (wires omitted), only tests one D+/D- side per orientation (requires flipping), and only passes one CC wire (the other terminates in VCONN/e-marker Ra). Full-featured USB 3.2/4 cables cross TX<->RX and SBU1<->SBU2 and still require a breakout at the far end.",
    "",
    "## 5. Optional Powered Functional Test (Zone Z7 — Independent 5.0 V DC LED Circuit)",
    "- Apply isolated **5.0 V DC** (20 mA current limit) to J5 (Pin 1 = +5V, Pin 2 = GND). R15 (330 Ohm 1%) + D1 (Green 0805 LED, Vf ~ 2.2 V) draws **~8.5 mA** (max 20 mA).",
    "",
    "## 6. Three-Board Cost Estimate (No Orders Placed)",
    f"- OSH Park 2-Layer Standard Fab (3 boards, {osh_sq_in:.3f} in2 @ $5.00/in2, free US shipping): **{usd(osh_fab_3)}**",
    f"- Components (15/15 lines live IN STOCK at LCSC, exact qty for 3 boards): **{usd(tot_3)}** ({usd(tot_1)}/board)",
    f"- Components (with LCSC MOQs, includes 100-pc passive strips for rework): **{usd(tot_moq)}**",
    f"- **Grand Total (3 Complete Boards, exact qty, excl. component shipping): {usd(osh_fab_3 + tot_3)}** ({usd((osh_fab_3 + tot_3)/3)}/board)",
    f"- **Grand Total (3 Complete Boards, with LCSC MOQs, excl. shipping): {usd(osh_fab_3 + tot_moq)}** ({usd((osh_fab_3 + tot_moq)/3)}/board)",
]
(DOCS / "RP-TRAIN-001_Assembly_and_Qualification.md").write_text("\n".join(md_lines) + "\n")

pdf_path = DOCS / "RP-TRAIN-001_Assembly_and_Qualification.pdf"
doc = SimpleDocTemplate(str(pdf_path), pagesize=letter, leftMargin=0.5*inch, rightMargin=0.5*inch, topMargin=0.5*inch, bottomMargin=0.5*inch)
styles = getSampleStyleSheet()
h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=13.5, textColor=colors.HexColor("#3E1F6B"), spaceAfter=3)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=10.5, textColor=colors.HexColor("#3E1F6B"), spaceBefore=7, spaceAfter=3)
body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=8.0, leading=10.5)
small = ParagraphStyle("Small", parent=styles["BodyText"], fontSize=6.8, leading=8.5)
story = [
    Paragraph("RACKPOWER LABS — RP-TRAIN-001 REV A (ROUND 1 UPDATED)", h1),
    Paragraph("<b>SMD Assembly Qualification PCB (Sprint 000) — Assembly, Qualification &amp; USB-C Test Guide</b><br/>50.0 x 50.0 mm | 2-Layer FR4 1.6 mm | 1 oz Cu | ENIG | OSH Park Purple | 2026-12-26", body),
    Paragraph("1. Bare-Board vs. Assembled-Board Qualification (Unpowered)", h2),
    Paragraph(
        "<b>Bare-Board (Pre-Soldering):</b> Verify OL (&gt;1 MOhm) across all adjacent TP pairs, Z1/Z6 endpoints, and J5; verify &lt;1.0 Ohm from U4 EP to TP_EP and J1/J2 shells to SHLD TPs.<br/>"
        "<b>Assembled Passives (Resistance Mode):</b> Z1 1206=<b>2.00k</b>, 0805=<b>4.40k</b>, 0603=<b>9.40k</b>, 0402=<b>20.0k</b> (+/-2%); Z6 R13 &amp; R14=<b>1.00k</b> (+/-2%).<br/>"
        "<b>Assembled ICs (Diode Mode — Accounts for ESD Clamps):</b> Q1 B-E &amp; B-C = <b>0.55-0.75V</b> (rev OL). U1/U3/U4 (CMOS): Red=GND, Blk=each I/O = <b>0.45-0.75V</b> (confirms every lead soldered; no adjacent pin &lt;50 Ohm). U2 (LM358 bipolar): record baseline from known-good board; verify zero adjacent shorts (&lt;20 Ohm) and GND-&gt;VCC junction 0.50-0.85V.<br/>"
        "<b>QFN-16 (U4) Anti-Wicking (P2-003):</b> 4x 0.63x0.63 mm windowpane F.Paste (54.9% coverage) + single center tented 0.254 mm via (0.113 mm clear of paste apertures).<br/>"
        "<b>Z7 Functional Test (Optional):</b> Apply isolated <b>5.0 V DC</b> to J5 (Pin 1=+5V, Pin 2=GND) -&gt; ~8.5 mA green LED.", body),
    Paragraph("2. USB-C Qualification Fixture (P1-001 — Unpowered)", h2),
    Paragraph(
        "<b>Recommended Fixture:</b> Passive 24-pin USB-C male breakout board (2.54 mm header, e.g. eLabGuy USB3.1-CM-CM-V1A kit — requires soldering 1-2 plugs + 2.54mm headers; est. ~$12-18 unverified). Pre-check fixture for internal GND/VBUS bus ties before testing.<br/>"
        "<b>Short Test (Plug Removed):</b> Verify OL (&gt;1 MOhm) across all 11 adjacent pairs on J1 and all 22 adjacent pairs on J2.<br/>"
        "<b>Continuity Test (Plug Inserted):</b> Verify &lt;2.0 Ohm from each TP to its matching plug pin (J1: 12 independent TPs + SHLD; J2: all 24 independent TPs A1-A12 &amp; B1-B12 + SHLD). Ordinary USB 2.0 cables cannot test SuperSpeed (A2,A3,A10,A11,B2,B3,B10,B11) or SBU1/2, and only pass one CC line.", body),
    Paragraph("3. Verified Bill of Materials &amp; 3-Board Cost Estimate (No Orders Placed)", h2),
]
bom_tbl = [["Ref", "Qty", "MPN (Manufacturer)", "Package", "LCSC", "Unit $", "3-Bd $"]]
for row in BOM:
    refs, qty, val, pkg, pitch, mfr, mpn, lcsc, dkm, ds, sup, up, moq, ver = row
    bom_tbl.append([refs, str(qty), f"{mpn} ({mfr})", pkg, lcsc, usd(up, 4), usd(3*qty*up)])
bom_tbl.append(["TOTAL", str(sum(r[1] for r in BOM)), "Components (15/15 IN STOCK at LCSC, exact qty x3)", "", "", "", usd(tot_3)])
bom_tbl.append(["FAB", "3", f"OSH Park 2L 50x50mm ({osh_sq_in:.3f} in2 @ $5/in2, free ship)", "FR4 1.6mm ENIG", "", "", usd(osh_fab_3)])
bom_tbl.append(["GRAND", "3", f"3 Complete Boards (exact qty; MOQ total = {usd(osh_fab_3 + tot_moq)})", "", "", "", usd(osh_fab_3 + tot_3)])
tb = Table([[Paragraph(c, small) for c in r] for r in bom_tbl], colWidths=[0.95*inch, 0.35*inch, 2.5*inch, 1.3*inch, 0.8*inch, 0.65*inch, 0.7*inch])
tb.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#3E1F6B")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("BACKGROUND",(0,-1),(-1,-1),colors.HexColor("#EDE7F6")),("GRID",(0,0),(-1,-1),0.35,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")]))
story.append(tb)
doc.build(story)
print(f"BOM CSV written: {bom_csv}")
print(f"1-bd: {usd(tot_1)} | 3-bd exact: {usd(tot_3)} | 3-bd MOQ: {usd(tot_moq)} | OSH Park x3: {usd(osh_fab_3)} | Grand exact: {usd(osh_fab_3+tot_3)} | Grand MOQ: {usd(osh_fab_3+tot_moq)}")
