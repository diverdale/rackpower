# RackPower RP-TRAIN-001 Rev A — Assembly & Qualification Guide

**Project:** RP-TRAIN-001 | **Revision:** A (Review Round 1 Updates Applied) | **Sprint:** 000 — SMD Assembly Qualification
**PCB:** 50.0 x 50.0 mm, 2-Layer FR4, 1.6 mm, 1 oz Cu, ENIG, OSH Park Purple Soldermask, White Silkscreen

## 1. Bare-Board Pre-Assembly Qualification (UNPOWERED — Before Soldering)

1. **Visual & Mechanical Inspection:** Verify ENIG gold finish, intact purple solder mask webs between 0.50 mm pitch pads (U4, J1, J2), and clean plating on J1/J2 shell slots and J3/J4/J5 THT holes.
2. **Bare-Board Open Checks (Pass = OL / > 1 MOhm):** Measure across all adjacent TP pairs in Z3, Z4, Z5, Z8, Z9; Z1 series endpoints (R12, R34, R56, R78); Z6 endpoints (R13, R14); and J5 (+5V to GND). All must read **OL**.
3. **Bare-Board Continuity Checks (Pass = < 1.0 Ohm):** U4 exposed pad (top) to TP_EP and B.Cu pour via center tented via; J1 shell tabs to U16_SHLD; J2 shell tabs to U24_SHLD.

## 2. Assembly Notes & QFN-16 Anti-Wicking Design (P2-003)

- **Assembly Sequence:** Lowest-profile SMD first (0402 -> 0603 -> 0805 -> 1206 -> QFN-16 U4 -> SOT-23/SOIC/TSSOP -> USB-C J1, J2), then THT headers (J3, J4, J5) last.
- **QFN-16 (U4) Exposed Pad & Thermal Via (P2-003):** 1.70 x 1.70 mm EP uses **4 windowpane F.Paste apertures (0.63 x 0.63 mm = 54.9% coverage, within IPC-7525 50-80%)** framing a **single center 0.254 mm tented via** with 0.113 mm radial clearance from all paste apertures (reduces solder-wicking and voiding risk on an un-plugged 2-layer OSH Park board, though it does not guarantee complete elimination).
- **J2 (JAE DX07S024WJ3R400) Vertical 24-Pin USB-C:** Both 12-pin rows (A1-A12 North, B12-B1 South) are exposed gull-wing SMT leads on F.Cu with 0.230 mm gaps for visual fillet inspection and clean rework.

- **QFN-16 Post-Reflow Inspection Procedure (P2-007):** (1) Inspect all 16 perimeter fillets under 10-40x magnification for uniform wetting and absence of bridges; (2) check package standoff/coplanarity to rule out floating or tilt from excess EP paste; (3) inspect bottom-side center via exit for solder bleed-through or flux residue; (4) verify DMM ESD-clamp diode drop (0.45-0.75 V, Red=GND) on all 14 I/O pins and check TP_EP continuity.

## 3. Assembled-Board Qualification (UNPOWERED — Resistance & Diode Mode)

**Semiconductor Note (P2-003):** Populated ICs have internal ESD protection diodes (I/O to GND/VCC) and substrate junctions. Do NOT use low-ohm continuity buzzer across IC pins — use **Diode Mode** with known probe polarity.

### 3.1 Passive & Thermal Zones (DMM Resistance Mode)

| Zone | Test Points | Expected | Pass Criteria | Troubleshooting |
| :--- | :--- | :---: | :---: | :--- |
| Z1 1206 | R12_A to R12_B | **2.00 kOhm** | 1.96 - 2.04 kOhm (+/-2%) | OL = open/tombstone; ~1.0k = 1 shorted R; <10R = bridge |
| Z1 0805 | R34_A to R34_B | **4.40 kOhm** | 4.31 - 4.49 kOhm (+/-2%) | Same as above (R3, R4) |
| Z1 0603 | R56_A to R56_B | **9.40 kOhm** | 9.21 - 9.59 kOhm (+/-2%) | Same as above (R5, R6) |
| Z1 0402 | R78_A to R78_B | **20.0 kOhm** | 19.6 - 20.4 kOhm (+/-2%) | Same as above (R7, R8) |
| Z6 Direct | THM_PLANE to THM_R13 | **1.00 kOhm** | 0.98 - 1.02 kOhm (+/-2%) | OL = cold joint on heavy 1.2 mm Cu; increase iron tip mass |
| Z6 Relief | THM_PLANE to THM_R14 | **1.00 kOhm** | 0.98 - 1.02 kOhm (+/-2%) | Compare wetting speed vs R13 for thermal recovery |

### 3.2 Semiconductor Zones (DMM Diode Mode — Unpowered)

| Zone / Part | Probe Polarity (Red -> Black) | Expected Diode Drop | Pass / Fail Criteria |
| :--- | :--- | :---: | :--- |
| Z3 Q1 (MMBT3904) | Red=B, Blk=E and Red=B, Blk=C | **0.55 - 0.75 V** | Reverse = OL; C-E both ways = OL. Fail: <0.10V (short) or OL fwd (open). |
| Z3 U1 (SN74LVC2G04) | Red=GND(P2), Blk=I/O(P1,3,4,6) | **0.45 - 0.75 V** | All I/O clamp to GND; outputs P4/P6 clamp to VCC (P5); 5V-tol inputs P1/P3 OL to VCC. Adj pins never <50 Ohm. |
| Z3 U2 (LM358DR) | J3 pins P1-P8 vs GND(P4) | **Record known-good baseline** | Bipolar input/bias currents vary by DMM. Verify zero adjacent shorts (<20 Ohm) and GND->VCC(P8) ~0.50-0.85V. |
| Z4 U3 (SN74HC595PWR) | Red=GND(P8,J4.16), Blk=all I/O | **0.45 - 0.75 V** | All 14 I/O pins clamp to GND & VCC(P16,J4.1) -> proves every TSSOP lead soldered. Adj pins never <50 Ohm. |
| Z5 U4 (HG74HC595LQ) | Red=GND(P8), Blk=all 14 I/O TPs | **0.45 - 0.75 V** | Proves hidden QFN perimeter lead continuity. Record TP_EP-to-GND baseline from known-good part. |

## 4. USB-C Qualification Fixture & Pin-by-Pin Test Matrix (P1-001 — UNPOWERED)

- **Commercial Fixture:** Passive **24-Pin Full-Pinout USB Type-C Male Breakout Board** (2.54 mm header pitch, all 24 pins A1-A12, B1-B12 + SHLD — e.g., **eLabGuy USB3.1-CM-CM-V1A** passive male-to-male 24-pin USB-C breakout kit — see docs/datasheets/eLabGuy_USB3.1-CM-CM-V1A_Rev1.1.pdf; est. ~$12-18 USD, live price/stock unverified as elabbay.com timed out).
- **Fixture Assembly & Orientation (P1-004):** eLabGuy USB3.1-CM-CM-V1A ships unassembled (1x PCB, 2x USB-C male plugs, 2x 12-pin terminal blocks, 1x 24-pin 2.54mm header) and requires soldering at least one male plug and the 2x 12-pin headers. Because USB-C is reversible, mark Side A (A1.GND) on the fixture and insert with A1 aligned to U24_A1 (flipping 180 deg swaps Row A and Row B).
- **Mandatory Pre-Test Fixture Check:** Measure the bare breakout plug with a DMM before testing RP-TRAIN-001 to document whether GND (A1/A12/B1/B12) or VBUS (A4/A9/B4/B9) are internally bused or if CC1 has an Rp/Rd resistor. Because RP-TRAIN-001 isolates every pad on-board, individual joint continuity still passes even if the plug buses GND/VBUS.
- **Step A (Plug REMOVED — Short Detection):** Verify **OL (> 1 MOhm)** across all 11 adjacent TP pairs on J1 and all 22 adjacent TP pairs on J2 (A1-A2..A11-A12, B12-B11..B2-B1) plus SHLD to nearest pads.
- **Step B (Plug INSERTED — Individual Continuity < 2.0 Ohm):**
  - **J1 (16P HRO TYPE-C-31-M-12):** U16_GND_L<->A1/B12, U16_VBUS_L<->A4/B9, U16_SBU2<->B8, U16_CC1<->A5, U16_DN2<->B7, U16_DP1<->A6, U16_DN1<->A7, U16_DP2<->B6, U16_SBU1<->A8, U16_CC2<->B5, U16_VBUS_R<->A9/B4, U16_GND_R<->A12/B1, U16_SHLD<->Shell.
  - **J2 (24P JAE DX07S024WJ3R400):** All 12 Row A TPs (U24_A1..U24_A12 <-> Plug A1..A12), all 12 Row B TPs (U24_B1..U24_B12 <-> Plug B1..B12), and U24_SHLD <-> Plug Shell.
- **Ordinary USB-C Cable Limitations (Unpowered):** An ordinary USB 2.0 C-to-C cable CANNOT test SuperSpeed pairs (A2,A3,A10,A11,B2,B3,B10,B11) or SBU1/SBU2 (wires omitted), only tests one D+/D- side per orientation (requires flipping), and only passes one CC wire (the other terminates in VCONN/e-marker Ra). Full-featured USB 3.2/4 cables cross TX<->RX and SBU1<->SBU2 and still require a breakout at the far end.

## 5. Optional Powered Functional Test (Zone Z7 — Independent 5.0 V DC LED Circuit)

- Apply isolated **5.0 V DC** (20 mA current limit) to J5 (Pin 1 = +5V, Pin 2 = GND). R15 (330 Ohm 1%) + D1 (Green 0805 LED, Vf ~ 2.2 V) draws **~8.5 mA** (max 20 mA).

## 6. Three-Board Cost Estimate (No Orders Placed)

- OSH Park 2-Layer Standard Fab (3 boards, 3.875 in2 @ $5.00/in2, free US shipping): **$19.38**
- Components (15/15 lines live IN STOCK at LCSC, exact qty for 3 boards): **$9.71** ($3.24/board)
- Components (with LCSC MOQs, includes 100-pc passive strips for rework): **$13.59**
- **Grand Total (3 Complete Boards, exact qty, excl. component shipping): $29.09** ($9.70/board)
- **Grand Total (3 Complete Boards, with LCSC MOQs, excl. shipping): $32.97** ($10.99/board)
