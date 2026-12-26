#!/usr/bin/env python3
"""Generate BOM CSV, Assembly/Qualification/Review Markdown + PDF, and Complete ZIP for RP-TRAIN-001 Rev A."""
import csv, os, zipfile
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = "/workspace/rackpower-rp-train-001"
DOCS = os.path.join(ROOT, "docs")

def usd(v, d=2):
    return "$" + format(v, f".{d}f")

BOM = [
    ("R1,R2,R9,R13,R14", 5, "1.0k 1%", "1206 (3216M)", "N/A (2-pad)", "YAGEO", "RC1206FR-071KL", "C131398",
     "DK: 311-1.00KFRCT-ND (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/b426be3ce22c6de3e0c3a2248e49159e.pdf?productCode=C131398",
     "https://www.lcsc.com/product-detail/C131398.html", 0.0063, 100, "LCSC live verified (stk 2.6M)"),
    ("R3,R4,R10", 3, "2.2k 1%", "0805 (2012M)", "N/A (2-pad)", "UNI-ROYAL", "0805W8F2201T5E", "C17520",
     "N/A (LCSC primary)",
     "https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C17520",
     "https://www.lcsc.com/product-detail/C17520.html", 0.0035, 100, "LCSC live verified (stk 1.15M)"),
    ("R5,R6,R11", 3, "4.7k 1%", "0603 (1608M)", "N/A (2-pad)", "UNI-ROYAL", "0603WAF4701T5E", "C23162",
     "N/A (LCSC primary)",
     "https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23162",
     "https://www.lcsc.com/product-detail/C23162.html", 0.0014, 100, "LCSC live verified (stk 8.6M)"),
    ("R7,R8,R12", 3, "10k 1%", "0402 (1005M)", "N/A (2-pad)", "YAGEO", "RC0402FR-0710KL", "C60490",
     "DK: 311-10.0KLRCT-ND (unverified live)",
     "https://www.lcsc.com/product-detail/C60490.html",
     "https://www.lcsc.com/product-detail/C60490.html", 0.0011, 100, "LCSC live verified (stk 6.7M)"),
    ("R15", 1, "330R 1%", "0805 (2012M)", "N/A (2-pad)", "UNI-ROYAL", "0805W8F3300T5E", "C17630",
     "N/A (LCSC primary)",
     "https://www.lcsc.com/product-detail/C17630.html",
     "https://www.lcsc.com/product-detail/C17630.html", 0.0029, 100, "LCSC live verified (stk 529k)"),
    ("D1", 1, "Green LED (2.0-2.4V, 20mA)", "0805 (2012M)", "N/A (2-pad)", "Lite-On", "LTST-C170KGKT", "C98221",
     "DK: 160-1415-1-ND (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/df825b6c68a749899bf3cb9f98af74d4.pdf?productCode=C98221",
     "https://www.lcsc.com/product-detail/C98221.html", 0.0292, 20, "LCSC live verified (stk 78k)"),
    ("Q1", 1, "NPN 40V 200mA", "SOT-23-3", "0.95 mm", "onsemi", "MMBT3904LT1G", "C81464",
     "DK: MMBT3904LT1GOSCT-ND (unverified live)",
     "https://www.lcsc.com/product-detail/C81464.html",
     "https://www.lcsc.com/product-detail/C81464.html", 0.0164, 50, "LCSC live verified (stk 897k)"),
    ("U1", 1, "Dual Inverter", "SOT-23-6", "0.95 mm", "Texas Instruments", "SN74LVC2G04DBVR", "C10428",
     "DK: 296-13008-1-ND (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/c2df964cf8094ec5845fe4bb581cbd1b.pdf?productCode=C10428",
     "https://www.lcsc.com/product-detail/C10428.html", 0.4946, 1, "LCSC live verified (stk 61k)"),
    ("U2", 1, "Dual Op-Amp", "SOIC-8", "1.27 mm", "Texas Instruments", "LM358DR", "C5423",
     "DK: 296-1014-1-ND (unverified live)",
     "https://datasheet.lcsc.com/datasheet/pdf/15e76e5a54e249468598e3cd1deb82d5.pdf?productCode=C5423",
     "https://www.lcsc.com/product-detail/C5423.html", 0.0751, 5, "LCSC live verified (stk 147k)"),
    ("U3", 1, "8-Bit Shift Register", "TSSOP-16", "0.65 mm", "Texas Instruments", "SN74HC595PWR", "C273642",
     "DK: 296-8306-1-ND (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/0990900c43d01216a3b6b6ae2ab79299.pdf?productCode=C273642",
     "https://www.lcsc.com/product-detail/C273642.html", 0.1240, 5, "LCSC live verified (stk 150k)"),
    ("U4", 1, "8-Bit Shift Register (EP)", "QFN-16-1EP (3x3mm)", "0.50 mm", "HGSEMI", "HG74HC595LQ/TR", "C53200146",
     "N/A (LCSC primary; alt TI SN74HC595RGYR)",
     "https://datasheet.lcsc.com/datasheet/pdf/8638ce965478bbe5e3ba03af5dec27b7.pdf?productCode=C53200146",
     "https://www.lcsc.com/product-detail/C53200146.html", 0.1102, 5, "LCSC live + PDF verified (stk 4.0k)"),
    ("J1", 1, "USB-C 16-Pin Receptacle", "USB-C 16P Top-Mnt", "0.50 mm", "GCT", "USB4105-GF-A", "C3020560",
     "DK: 2073-USB4105-GF-ACT-ND (URL verified; LCSC stk=0)",
     "https://gct.co/files/drawings/usb4105.pdf",
     "https://www.digikey.com/en/products/detail/gct/USB4105-GF-A/11198441", 1.0825, 1, "GCT PDF verified; LCSC price ref ($1.08), order via DK/Mouser"),
    ("J2", 1, "USB-C 24-Pin Receptacle", "USB-C 24P RA SMD", "0.50 mm (0.25 stag)", "Amphenol ICC", "12401610E4#2A", "C5119948",
     "DK: 609-5256-1-ND (URL verified; price unverified)",
     "https://datasheet.lcsc.com/datasheet/pdf/b1ec14dc96d45375194e8528d21b1863.pdf?productCode=C5119948",
     "https://www.lcsc.com/product-detail/C5119948.html", 1.3537, 1, "LCSC live + Amphenol PDF verified (stk 3.5k)"),
    ("J3,J5", 2, "Pin Header 1x8 (cut 1x2 for J5)", "THT 2.54mm", "2.54 mm", "Ckmtw", "B-2100S08P-A110", "C124381",
     "Generic 2.54mm 1x8 breakaway header",
     "https://datasheet.lcsc.com/datasheet/pdf/219f7e7eb5f34457895b2c164313179f.pdf?productCode=C124381",
     "https://www.lcsc.com/product-detail/C124381.html", 0.0829, 5, "LCSC live verified (stk 19k)"),
    ("J4", 1, "Pin Header 2x8 (std 2x8 or 2x 1x8)", "THT 2.54mm 2x8", "2.54 mm", "BXCONN / Generic", "2.54mm 2x8 Male Header (ref PZ-2.54-2*05-8.5-ZZ)", "C53207330*",
     "Generic 2.54mm 2x8 breakaway header",
     "https://datasheet.lcsc.com/datasheet/pdf/8a4a0644a8908531dcae8ec9e8827573.pdf?productCode=C53207330",
     "https://www.lcsc.com/product-detail/C53207330.html", 0.1000, 10, "Est. $0.10/ea (C53207330 is 2x5 @ $0.05; use std 2x8 or 2x C124381)"),
]

bom_csv = os.path.join(DOCS, "RP-TRAIN-001_BOM.csv")
tot_1 = tot_3 = tot_moq = 0.0
with open(bom_csv, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designators","Qty/Board","Value/Desc","Package","Pin Pitch","Manufacturer","MPN","LCSC PN","DigiKey/Mouser Ref","Datasheet URL","Supplier URL","Unit Price (USD)","1-Board Cost (USD)","3-Board Exact Cost (USD)","MOQ","3-Board MOQ Cost (USD)","Verification Status"])
    for row in BOM:
        refs, qty, val, pkg, pitch, mfr, mpn, lcsc, dkm, ds, sup, up, moq, ver = row
        c1 = qty * up; c3 = 3 * c1; c_moq = max(3 * qty, moq) * up
        tot_1 += c1; tot_3 += c3; tot_moq += c_moq
        w.writerow([refs, qty, val, pkg, pitch, mfr, mpn, lcsc, dkm, ds, sup, f"{up:.4f}", f"{c1:.4f}", f"{c3:.4f}", moq, f"{c_moq:.4f}", ver])
    w.writerow(["TOTAL (Components)", sum(r[1] for r in BOM), "", "", "", "", "", "", "", "", "", "", f"{tot_1:.2f}", f"{tot_3:.2f}", "", f"{tot_moq:.2f}", ""])

osh_sq_in = (50.0 / 25.4) ** 2
osh_fab_3 = round(osh_sq_in * 5.00, 2)

md_lines = [
    "# RackPower RP-TRAIN-001 Rev A — SMD Qualification PCB",
    "**Project:** RP-TRAIN-001 | **Revision:** A | **Sprint:** 000 — SMD Assembly Qualification",
    "**Organization:** RackPower Labs | **Date:** 2026-12-26",
    "**PCB Spec:** 50.0 x 50.0 mm (1.0 mm corner chamfers), 2-Layer FR4, 1.6 mm, 1 oz Cu, ENIG, OSH Park Purple Soldermask, White Silkscreen",
    "",
    "## 1. Zone Architecture & DMM Verification Structures",
    "| Zone | Components | Expected DMM Qualification Reading |",
    "| :--- | :--- | :--- |",
    "| **Z1 Passives** | R1-R2 (1206 1.0k), R3-R4 (0805 2.2k), R5-R6 (0603 4.7k), R7-R8 (0402 10k) | Series pairs: 1206 = **2.00 kOhm**, 0805 = **4.40 kOhm**, 0603 = **9.40 kOhm**, 0402 = **20.0 kOhm** (+/-2%) |",
    "| **Z2 Rework** | R9 (1206), R10 (0805), R11 (0603), R12 (0402) | Isolated sacrificial footprints for repeated iron/hot-air removal & replacement |",
    "| **Z3 SOT/SOIC** | Q1 (SOT-23-3), U1 (SOT-23-6), U2 (SOIC-8) + J3 (1x8 2.54mm THT) | Q1 diode 0.55-0.75V (B-E, B-C); U1 (6 TPs) & U2 (J3 1..8) 1:1 pin breakout, no adjacent shorts |",
    "| **Z4 TSSOP-16** | U3 (SN74HC595PWR, 0.65mm) + J4 (2x8 2.54mm THT) | U3.1-8 -> J4 even pins (2,4..16); U3.16-9 -> J4 odd pins (1,3..15) |",
    "| **Z5 QFN-16** | U4 (HG74HC595LQ, 3x3mm 0.50mm, 1.7mm EP) + 17 TPs | 16 radial TPs + 4 thermal vias to B.Cu pour + dedicated TP_EP |",
    "| **Z6 Thermal** | 6.2x5.6 mm dual-layer stitched Cu plane + R13, R14 (1206 1.0k) | R13.1 direct 1.2mm heavy Cu; R14.1 0.25mm thermal relief; both **1.00 kOhm** (+/-2%) |",
    "| **Z7 5V LED** | J5 (1x2 THT), R15 (0805 330R), D1 (0805 Green LED) | Independent **5.0 V DC** on J5 (Pin 1 = +5V, Pin 2 = GND) -> **~8.5 mA** (max 20 mA) |",
    "| **Z8 USB-C 16P** | J1 (GCT USB4105-GF-A) + 13 TPs | 12 independent pad TPs + SHLD; verify continuity/shorts via mating USB-C breakout plug |",
    "| **Z9 USB-C 24P** | J2 (Amphenol 12401610E4#2A, CircularHoles) + 25 TPs | All 24 pins (A1-A12 on F.Cu, B1-B12 via B.Cu) + SHLD individually broken out |",
    "",
    "## 2. Footprint Verification vs. Manufacturer Mechanical Drawings",
    "- **J1 GCT USB4105-GF-A (Rev B4, 18/12/23):** 8x 0.30x1.15 mm signal pads (0.50 mm pitch, 3.50 mm span), 4x 0.60x1.15 mm power/GND pads (4.80/6.40 mm span), 4x 0.60x1.70/1.40 mm PTH slots (pad 1.00x2.10/1.80, span 8.64 mm), 2x 0.65 mm NPTH (span 5.78 mm) -> **100% EXACT MATCH** to KiCad footprint.",
    "- **J2 Amphenol 12401610E4#2A (Rev C, 10/10/18):** 24x 0.30x0.70 mm pads (0.50 mm pitch, 5.50 mm span, 0.25 mm row stagger) -> **EXACT MATCH**. Standard 0.50x1.10 mm shell slots violate OSH Park's 20 mil (0.508 mm) minimum slot width -> **RESOLVED** using KiCad's CircularHoles variant (4x 1.10 mm PTH, 1.40 mm pad, 0.15 mm = 5.9 mil annular ring >= 5 mil).",
    "- **U4 HGSEMI HG74HC595LQ/TR (V1.4, 2026-09):** 3.00x3.00 mm body, 0.50 mm pitch, lead 0.18-0.30x0.25-0.45 mm, EP 1.45-1.85 mm -> **MATCH** to QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm (0.250x0.825 mm pads, 0.250 mm gap, 1.70 mm EP with 0.200 mm gap).",
    "",
    "## 3. OSH Park 2-Layer DFM Compliance",
    "- Trace/Space: 0.160 mm min trace, 0.1524 mm min clearance (OSH Park min 6 mil = 0.1524 mm) — **PASS**",
    "- Drill / Annular Ring: 0.254 mm min via drill, 0.51 mm pad -> 0.128 mm AR (OSH Park min 10 mil drill / 5 mil AR) — **PASS**",
    "- Copper-to-Edge: >= 0.46 mm (OSH Park min 15 mil = 0.381 mm) — **PASS**",
    "- Solder Mask: 0.040 mm (1.57 mil) expansion -> 0.120 mm (4.72 mil) web across 0.200 mm pad gaps (OSH Park min 4 mil web) — **PASS**",
    "- Silkscreen: KiCad native >= 1.0 mm / 0.15 mm stroke; Rajdhani vector polygons min stem 0.174 mm (6.85 mil >= 5 mil) — **PASS**",
    "- Slots: J1 0.600 mm (23.6 mil >= 20 mil); J2 converted to circular PTH — **PASS**",
    "",
    "## 4. Three-Board Cost Estimate (No Orders Placed)",
    f"- OSH Park 2-Layer Standard Fab (3 boards, 50x50mm = {osh_sq_in:.3f} in2 @ $5.00/in2, free US shipping): **{usd(osh_fab_3)}**",
    f"- Components (exact qty for 3 boards, LCSC live pricing): **{usd(tot_3)}** ({usd(tot_1)}/board)",
    f"- Components (with LCSC MOQs, includes 100-pc passive strips for rework): **{usd(tot_moq)}**",
    f"- **Total (3 Complete Boards, exact qty, excl. component shipping): {usd(osh_fab_3 + tot_3)}** ({usd((osh_fab_3 + tot_3)/3)}/board)",
    f"- **Total (3 Complete Boards, with LCSC MOQs, excl. shipping): {usd(osh_fab_3 + tot_moq)}**",
    "",
    "## 5. Independent Engineering Review",
    "### Executed Tests",
    "- KiCad 9 ERC (severity-all): **0 Errors, 0 Warnings**",
    "- KiCad 9 DRC (severity-all): **0 Violations, 0 Unconnected Pads, 0 Footprint Errors**",
    "- Programmatic Schematic-to-PCB Netlist Parity: **105/105 components, 106/106 nets, 0 mismatches**",
    "- Gerbers (9 layers) + Excellon drill + F.Paste stencil exported and re-imported via gerbv (renders/gerbv_top_check.png)",
    "- High-res 3D raytraced renders (top, bottom, angled) inspected for purple mask, gold ENIG pads, Rajdhani vector silkscreen, and label legibility",
    "- Official manufacturer PDFs visually verified for J1 (GCT), J2 (Amphenol), and U4 (HGSEMI)",
    "- Live LCSC API queries for all 15 BOM items (2026-12-26)",
    "",
    "### Manual Checks Performed",
    "- Verified Rajdhani vector polygon stroke widths (>= 0.174 mm), solder mask web (>= 4.72 mil), USB-C front edge alignment, copper-to-edge clearance (>= 0.46 mm), and zero adjacent-pin shorts.",
    "",
    "### Assumptions",
    "- Unpowered coupon (IC pins modeled as passive in RP.kicad_sym); J5 LED circuit independently powered at 5.0 V DC only.",
    "- Row B vias under Amphenol J2 are tented with solder mask on both sides.",
    "- OSH Park pricing based on published $5.00/in2 2-layer standard rate.",
    "",
    "### Outstanding Issues / Pre-Fab Sign-Off",
    "1. GCT USB4105-GF-A is 0 stock at LCSC (C3020560) — source 3 pcs from DigiKey/Mouser or substitute HRO TYPE-C-31-M-12 (C165948, 168k in stock, $0.19) with matching KiCad footprint.",
    "2. Amphenol J2 drawing marks a hatched keepout under the connector shell; Row B vias are tented — verify intact mask during rework or use 4-layer / vertical JAE DX07S024WJ1R350 if zero vias under shell are required.",
    "3. J4 uses any standard 2.54 mm 2x8 male header (or two 1x8 C124381 headers).",
    "4. DigiKey/Mouser product pages returned HTTP 403; DigiKey PNs are cross-references with unverified live pricing.",
]
with open(os.path.join(DOCS, "RP-TRAIN-001_Assembly_and_Qualification.md"), "w") as f:
    f.write("\n".join(md_lines) + "\n")

pdf_path = os.path.join(DOCS, "RP-TRAIN-001_Assembly_and_Qualification.pdf")
doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=0.55*inch, rightMargin=0.55*inch, topMargin=0.55*inch, bottomMargin=0.55*inch)
styles = getSampleStyleSheet()
h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=14, textColor=colors.HexColor("#3E1F6B"), spaceAfter=4)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11, textColor=colors.HexColor("#3E1F6B"), spaceBefore=8, spaceAfter=3)
body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=8.3, leading=11)
small = ParagraphStyle("Small", parent=styles["BodyText"], fontSize=7.1, leading=9.0)

story = [
    Paragraph("RACKPOWER LABS — RP-TRAIN-001 REV A", h1),
    Paragraph("<b>SMD Assembly Qualification PCB (Sprint 000) — Assembly, Qualification &amp; Engineering Review</b><br/>50.0 x 50.0 mm | 2-Layer FR4 1.6 mm | 1 oz Cu | ENIG | OSH Park Purple Soldermask | 2026-12-26", body),
    Spacer(1, 6),
    Paragraph("1. Zone Architecture &amp; DMM Qualification Matrix", h2),
]
zone_data = [
    ["Zone", "Components", "Expected DMM Qualification Reading"],
    ["Z1 Passives", "R1-R2 (1206), R3-R4 (0805), R5-R6 (0603), R7-R8 (0402)", "Series pairs: 2.00k / 4.40k / 9.40k / 20.0k (+/-2%)"],
    ["Z2 Rework", "R9 (1206), R10 (0805), R11 (0603), R12 (0402)", "Isolated sacrificial pads for repeated iron/hot-air rework"],
    ["Z3 SOT/SOIC", "Q1 (SOT-23-3), U1 (SOT-23-6), U2 (SOIC-8) + J3 (1x8)", "Q1 diode 0.55-0.75V; U1/U2 1:1 pin breakout, no adj. shorts"],
    ["Z4 TSSOP-16", "U3 (SN74HC595PWR, 0.65mm) + J4 (2x8 THT)", "U3.1-8 -> J4 even (2..16); U3.16-9 -> J4 odd (1..15)"],
    ["Z5 QFN-16", "U4 (HG74HC595LQ, 3x3mm 0.50mm) + 17 TPs", "16 radial TPs + 4 thermal vias to B.Cu pour + TP_EP"],
    ["Z6 Thermal", "6.2x5.6mm dual-layer stitched Cu + R13, R14 (1206 1k)", "R13 direct 1.2mm Cu, R14 0.25mm relief; both 1.00k (+/-2%)"],
    ["Z7 5V LED", "J5 (1x2), R15 (330R 0805), D1 (Green 0805 LED)", "Independent 5.0V DC on J5 (+5V pin 1) -> ~8.5 mA"],
    ["Z8 USB-C 16P", "J1 (GCT USB4105-GF-A) + 13 TPs", "12 independent pad TPs + SHLD; verify w/ breakout plug"],
    ["Z9 USB-C 24P", "J2 (Amphenol 12401610E4#2A, CircularHoles) + 25 TPs", "All 24 pins (A1-A12 F.Cu, B1-B12 B.Cu) + SHLD"],
]
t = Table([[Paragraph(c, small) for c in r] for r in zone_data], colWidths=[0.95*inch, 2.65*inch, 3.8*inch])
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#3E1F6B")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("GRID", (0,0), (-1,-1), 0.35, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.whitesmoke, colors.white]),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
]))
story += [t, Spacer(1, 6), Paragraph("2. Bill of Materials &amp; 3-Board Cost Estimate (No Orders Placed)", h2)]

bom_tbl = [["Ref", "Qty", "MPN (Manufacturer)", "Package", "LCSC", "Unit $", "3-Bd $"]]
for row in BOM:
    refs, qty, val, pkg, pitch, mfr, mpn, lcsc, dkm, ds, sup, up, moq, ver = row
    bom_tbl.append([refs, str(qty), f"{mpn} ({mfr})", pkg, lcsc, usd(up, 4), usd(3*qty*up)])
bom_tbl.append(["TOTAL", str(sum(r[1] for r in BOM)), "Components (exact qty for 3 boards)", "", "", "", usd(tot_3)])
bom_tbl.append(["FAB", "3", f"OSH Park 2L 50x50mm ({osh_sq_in:.3f} in2 @ $5/in2)", "FR4 1.6mm ENIG", "", "", usd(osh_fab_3)])
bom_tbl.append(["GRAND", "3", "3 Complete Boards (exact qty, excl. comp shipping)", "", "", "", usd(osh_fab_3 + tot_3)])

tb2 = Table([[Paragraph(c, small) for c in r] for r in bom_tbl], colWidths=[0.95*inch, 0.35*inch, 2.35*inch, 1.3*inch, 0.75*inch, 0.65*inch, 0.7*inch])
tb2.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#3E1F6B")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("BACKGROUND", (0,-1), (-1,-1), colors.HexColor("#EDE7F6")),
    ("GRID", (0,0), (-1,-1), 0.35, colors.grey),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
]))
story += [tb2, Spacer(1, 6), Paragraph("3. Verification &amp; Independent Engineering Review", h2)]
story.append(Paragraph(
    "<b>Executed Tests:</b> ERC = 0 errors, 0 warnings; DRC = 0 violations, 0 unconnected pads; "
    "Netlist parity = 105/105 components, 106/106 nets, 0 mismatches; "
    "Gerbers (9 layers) + Excellon drill + F.Paste stencil exported and re-imported via gerbv; "
    "Top/Bottom/Angled purple/ENIG 3D renders inspected; GCT USB4105-GF-A, Amphenol 12401610E4#2A, and HGSEMI HG74HC595LQ/TR footprints verified against downloaded manufacturer PDFs.<br/><br/>"
    "<b>DFM Highlights:</b> Amphenol 12401610E4#2A standard 0.50 mm slots fall below OSH Park's 20 mil (0.508 mm) slot min — resolved via CircularHoles (1.10 mm PTH, 5.9 mil AR). "
    "Solder mask expansion set to 0.040 mm (1.57 mil) -> 0.120 mm (4.72 mil) mask web across 0.200 mm pad gaps.<br/><br/>"
    "<b>Outstanding Pre-Fab Items:</b> (1) GCT USB4105-GF-A is 0 stock at LCSC — source via DigiKey/Mouser or substitute HRO TYPE-C-31-M-12. "
    "(2) Amphenol J2 Row B vias are tented under shell keepout; confirm intact mask or use 4L/vertical JAE DX07S024WJ1R350 if zero vias under shell required. "
    "(3) Use standard 2.54 mm 2x8 male header for J4. (4) DigiKey/Mouser live prices not scraped (HTTP 403).", body))
doc.build(story)

zip_path = os.path.join(ROOT, "RP-TRAIN-001_RevA_Complete.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for folder in ["kicad", "gerbers", "renders", "docs", "scripts"]:
        fdir = os.path.join(ROOT, folder)
        for dirpath, _, filenames in os.walk(fdir):
            for fn in sorted(filenames):
                if folder == "docs" and fn.endswith(".png") and "datasheets" in dirpath:
                    continue
                if fn == "test_coords.py":
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                zf.write(full, os.path.join("RP-TRAIN-001_RevA", rel))

print("BOM CSV:", bom_csv)
print("1-board components:", usd(tot_1), "| 3-board exact:", usd(tot_3), "| 3-board MOQ:", usd(tot_moq))
print("OSH Park 3 boards:", usd(osh_fab_3), "| Grand 3-board exact:", usd(osh_fab_3 + tot_3), "| Grand MOQ:", usd(osh_fab_3 + tot_moq))
print("ZIP:", zip_path, f"({os.path.getsize(zip_path)/1024:.1f} KB)")
