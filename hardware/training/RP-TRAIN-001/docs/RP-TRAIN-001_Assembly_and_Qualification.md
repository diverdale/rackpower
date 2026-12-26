# RackPower RP-TRAIN-001 Rev A — SMD Qualification PCB

**Project:** RP-TRAIN-001 | **Revision:** A | **Sprint:** 000 — SMD Assembly Qualification
**Organization:** RackPower Labs | **Date:** 2026-12-26
**PCB Spec:** 50.0 x 50.0 mm (1.0 mm corner chamfers), 2-Layer FR4, 1.6 mm, 1 oz Cu, ENIG, OSH Park Purple Soldermask, White Silkscreen

## 1. Zone Architecture & DMM Verification Structures

| Zone | Components | Expected DMM Qualification Reading |
| :--- | :--- | :--- |
| **Z1 Passives** | R1-R2 (1206 1.0k), R3-R4 (0805 2.2k), R5-R6 (0603 4.7k), R7-R8 (0402 10k) | Series pairs: 1206 = **2.00 kOhm**, 0805 = **4.40 kOhm**, 0603 = **9.40 kOhm**, 0402 = **20.0 kOhm** (+/-2%) |
| **Z2 Rework** | R9 (1206), R10 (0805), R11 (0603), R12 (0402) | Isolated sacrificial footprints for repeated iron/hot-air removal & replacement |
| **Z3 SOT/SOIC** | Q1 (SOT-23-3), U1 (SOT-23-6), U2 (SOIC-8) + J3 (1x8 2.54mm THT) | Q1 diode 0.55-0.75V (B-E, B-C); U1 (6 TPs) & U2 (J3 1..8) 1:1 pin breakout, no adjacent shorts |
| **Z4 TSSOP-16** | U3 (SN74HC595PWR, 0.65mm) + J4 (2x8 2.54mm THT) | U3.1-8 -> J4 even pins (2,4..16); U3.16-9 -> J4 odd pins (1,3..15) |
| **Z5 QFN-16** | U4 (HG74HC595LQ, 3x3mm 0.50mm, 1.7mm EP) + 17 TPs | 16 radial TPs + 4 thermal vias to B.Cu pour + dedicated TP_EP |
| **Z6 Thermal** | 6.2x5.6 mm dual-layer stitched Cu plane + R13, R14 (1206 1.0k) | R13.1 direct 1.2mm heavy Cu; R14.1 0.25mm thermal relief; both **1.00 kOhm** (+/-2%) |
| **Z7 5V LED** | J5 (1x2 THT), R15 (0805 330R), D1 (0805 Green LED) | Independent **5.0 V DC** on J5 (Pin 1 = +5V, Pin 2 = GND) -> **~8.5 mA** (max 20 mA) |
| **Z8 USB-C 16P** | J1 (GCT USB4105-GF-A) + 13 TPs | 12 independent pad TPs + SHLD; verify continuity/shorts via mating USB-C breakout plug |
| **Z9 USB-C 24P** | J2 (Amphenol 12401610E4#2A, CircularHoles) + 25 TPs | All 24 pins (A1-A12 on F.Cu, B1-B12 via B.Cu) + SHLD individually broken out |

## 2. Footprint Verification vs. Manufacturer Mechanical Drawings

- **J1 GCT USB4105-GF-A (Rev B4, 18/12/23):** 8x 0.30x1.15 mm signal pads (0.50 mm pitch, 3.50 mm span), 4x 0.60x1.15 mm power/GND pads (4.80/6.40 mm span), 4x 0.60x1.70/1.40 mm PTH slots (pad 1.00x2.10/1.80, span 8.64 mm), 2x 0.65 mm NPTH (span 5.78 mm) -> **100% EXACT MATCH** to KiCad footprint.
- **J2 Amphenol 12401610E4#2A (Rev C, 10/10/18):** 24x 0.30x0.70 mm pads (0.50 mm pitch, 5.50 mm span, 0.25 mm row stagger) -> **EXACT MATCH**. Standard 0.50x1.10 mm shell slots violate OSH Park's 20 mil (0.508 mm) minimum slot width -> **RESOLVED** using KiCad's CircularHoles variant (4x 1.10 mm PTH, 1.40 mm pad, 0.15 mm = 5.9 mil annular ring >= 5 mil).
- **U4 HGSEMI HG74HC595LQ/TR (V1.4, 2026-09):** 3.00x3.00 mm body, 0.50 mm pitch, lead 0.18-0.30x0.25-0.45 mm, EP 1.45-1.85 mm -> **MATCH** to QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm (0.250x0.825 mm pads, 0.250 mm gap, 1.70 mm EP with 0.200 mm gap).

## 3. OSH Park 2-Layer DFM Compliance

- Trace/Space: 0.160 mm min trace, 0.1524 mm min clearance (OSH Park min 6 mil = 0.1524 mm) — **PASS**
- Drill / Annular Ring: 0.254 mm min via drill, 0.51 mm pad -> 0.128 mm AR (OSH Park min 10 mil drill / 5 mil AR) — **PASS**
- Copper-to-Edge: >= 0.46 mm (OSH Park min 15 mil = 0.381 mm) — **PASS**
- Solder Mask: 0.040 mm (1.57 mil) expansion -> 0.120 mm (4.72 mil) web across 0.200 mm pad gaps (OSH Park min 4 mil web) — **PASS**
- Silkscreen: KiCad native >= 1.0 mm / 0.15 mm stroke; Rajdhani vector polygons min stem 0.174 mm (6.85 mil >= 5 mil) — **PASS**
- Slots: J1 0.600 mm (23.6 mil >= 20 mil); J2 converted to circular PTH — **PASS**

## 4. Three-Board Cost Estimate (No Orders Placed)

- OSH Park 2-Layer Standard Fab (3 boards, 50x50mm = 3.875 in2 @ $5.00/in2, free US shipping): **$19.38**
- Components (exact qty for 3 boards, LCSC live pricing): **$10.81** ($3.60/board)
- Components (with LCSC MOQs, includes 100-pc passive strips for rework): **$14.76**
- **Total (3 Complete Boards, exact qty, excl. component shipping): $30.19** ($10.06/board)
- **Total (3 Complete Boards, with LCSC MOQs, excl. shipping): $34.14**

## 5. Independent Engineering Review

### Executed Tests

- KiCad 9 ERC (severity-all): **0 Errors, 0 Warnings**
- KiCad 9 DRC (severity-all): **0 Violations, 0 Unconnected Pads, 0 Footprint Errors**
- Programmatic Schematic-to-PCB Netlist Parity: **105/105 components, 106/106 nets, 0 mismatches**
- Gerbers (9 layers) + Excellon drill + F.Paste stencil exported and re-imported via gerbv (renders/gerbv_top_check.png)
- High-res 3D raytraced renders (top, bottom, angled) inspected for purple mask, gold ENIG pads, Rajdhani vector silkscreen, and label legibility
- Official manufacturer PDFs visually verified for J1 (GCT), J2 (Amphenol), and U4 (HGSEMI)
- Live LCSC API queries for all 15 BOM items (2026-12-26)

### Manual Checks Performed

- Verified Rajdhani vector polygon stroke widths (>= 0.174 mm), solder mask web (>= 4.72 mil), USB-C front edge alignment, copper-to-edge clearance (>= 0.46 mm), and zero adjacent-pin shorts.

### Assumptions

- Unpowered coupon (IC pins modeled as passive in RP.kicad_sym); J5 LED circuit independently powered at 5.0 V DC only.
- Row B vias under Amphenol J2 are tented with solder mask on both sides.
- OSH Park pricing based on published $5.00/in2 2-layer standard rate.

### Outstanding Issues / Pre-Fab Sign-Off

1. GCT USB4105-GF-A is 0 stock at LCSC (C3020560) — source 3 pcs from DigiKey/Mouser or substitute HRO TYPE-C-31-M-12 (C165948, 168k in stock, $0.19) with matching KiCad footprint.
2. Amphenol J2 drawing marks a hatched keepout under the connector shell; Row B vias are tented — verify intact mask during rework or use 4-layer / vertical JAE DX07S024WJ1R350 if zero vias under shell are required.
3. J4 uses any standard 2.54 mm 2x8 male header (or two 1x8 C124381 headers).
4. DigiKey/Mouser product pages returned HTTP 403; DigiKey PNs are cross-references with unverified live pricing.
