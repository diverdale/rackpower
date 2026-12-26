# RP-TRAIN-001 Rev A — Engineering Review Round 2 Response

**Date:** 2026-12-26 | **Reviewed Commit:** `21a4ab4` (Score 91/100) | **Revision:** Rev A (retained pending fabrication approval)
**No fabrication orders, component purchases, or PR merges have been performed.**

**Historical record:** The J1 Y-datum and cached-validation conclusions below were superseded by [Round 3](REVIEW_RESPONSE_R3.md).

---

## J2 Re-Verification Against Official JAE Drawing (`SJ117928` Rev 2)

Downloaded and included official JAE mechanical drawing `docs/datasheets/JAE_DX07S024WJ3_Dwg.pdf` (`SJ117928` Rev 2, 08/DEC/2016) and independently verified every dimension against KiCad's `Connector_USB:USB_C_Receptacle_JAE_DX07S024WJ3R400`:

- **24x SMD Pads:** Drawing `0.27 +/-0.03 x 1.30 mm` (`0.50 mm` pitch, `5.50 mm` span, rows at `y = +/-1.75 mm`) vs. PCB `0.270 x 1.300 mm` at `y = +/-1.750 mm` — **100% EXACT MATCH**.
- **4x PTH Shell Slots (`S1`):** Drawing `0.80 x 1.30 mm` drill (`1.20 x 1.70 mm` pad) at `x = +/-4.10 mm, y = +/-1.47 mm` — **100% EXACT MATCH** (31.5 mil slot >= 20 mil OSH Park; 7.87 mil AR >= 5 mil).
- **2x NPTH Alignment Holes:** Drawing `Ø0.60 +/-0.03 mm` at `x = +/-5.50 mm, y = -1.30 mm` — **100% EXACT MATCH**.
- **Result:** Zero discrepancies found; no J2 footprint changes required.

---

## Per-Finding Disposition Summary

### P0-002 — J1 Mechanical Footprint Correction (HRO `TYPE-C-31-M-12`)

- **Corrective Action:** Independently verified every dimension from HRO's December 2020 drawing (`docs/datasheets/HRO_TYPE-C-31-M-12.pdf`, Drawn 2020.12.08) including both the PCB layout and mechanical side view (`6.77 - 2.60 = 4.17 mm` tab spacing confirming `4.18 mm` slot center-to-center). Created project-local footprint library `kicad/RP.pretty/` + `kicad/fp-lib-table` with corrected `RP:USB_C_Receptacle_HRO_TYPE-C-31-M-12_2020` (system KiCad libraries untouched). Positioned `J1` at `(14.50, 44.71)` so the HRO `PCB EDGE` line (`y = +5.29 mm` from NPTH datum) aligns exactly on the bottom board edge (`y = 50.00 mm`), giving `0.51 mm` clean mating overhang and `0.90 mm` (35.4 mil >= 15 mil) copper-to-edge clearance. Rerouted `J1` and moved `U16_SHLD` TP to `(8.2, 44.4)`.
- **Dimensioned Comparison (HRO Dec 2020 Drawing vs. Old KiCad Stock vs. New Local `RP:`):**

  | Feature | HRO Dec 2020 Drawing | Old KiCad Stock | New `RP:` Local | OSH Park DFM |
  | :--- | :---: | :---: | :---: | :---: |
  | Signal/Power pad length | **1.14 mm** | 1.45 mm | **1.14 mm** | Match (0.20 mm gap >= 6 mil) |
  | Outer GND pad span (`A1/B12..B1/A12`) | **6.40 mm** | 6.50 mm | **6.40 mm** | Match |
  | Outer VBUS pad span (`A4/B9..B4/A9`) | **4.80 mm** | 4.90 mm | **4.80 mm** | Match |
  | Positioning holes (2x NPTH, span 5.78 mm) | **Ø0.60 mm** | Ø0.65 mm | **Ø0.60 mm** | Match (23.6 mil >= 10 mil) |
  | Rear shell slots (2x PTH, span 8.65 mm) | **0.60 x 1.70 mm** (pad 0.90 x 2.00) | 0.60 x 1.70 (span 8.64, pad 1.00 x 2.10) | **0.60 x 1.70 mm** (span 8.65, pad 0.90 x 2.00) | 23.6 mil >= 20 mil; AR 5.91 mil >= 5 mil |
  | Front shell slots (2x PTH, span 8.65 mm) | **0.60 x 1.40 mm** (pad 0.90 x 1.70) | 0.60 x 1.20 (span 8.64, pad 1.00 x 1.60) | **0.60 x 1.40 mm** (span 8.65, pad 0.90 x 1.70) | 23.6 mil >= 20 mil; AR 5.91 mil >= 5 mil |
  | Shell slot center-to-center | **4.18 mm** | 4.18 mm | **4.18 mm** | Match |

- **Manufacturing Deviations:** None required — exact HRO Dec 2020 drawing dimensions meet all OSH Park 2-layer rules (23.6 mil slot >= 20 mil, 5.91 mil annular ring >= 5 mil, 7.87 mil pad gap >= 6 mil, 35.4 mil Cu-to-edge >= 15 mil). Note: OSH Park routes plated oval slots via internal routing; slot definitions are standard Excellon/Gerber oval PTH pads.
- **Files Changed:** `kicad/fp-lib-table`, `kicad/RP.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12_2020.kicad_mod`, `scripts/gen_schematic.py`, `scripts/build_pcb.py`, `scripts/gen_evidence.py`, `kicad/*`, `fab/*`.
- **Verification & Evidence:** DRC = 0 violations; `renders/P0-002_j1_footprint_comparison.png`, `renders/RP-TRAIN-001_top.png`.
- **Final Disposition:** **RESOLVED.**

### P1-003 — BOM Correction (JAE DigiKey SKU)

- **Corrective Action:** Corrected DigiKey cut-tape SKU for JAE `DX07S024WJ3R400` from `670-2910-1-ND` to **`670-2950-1-ND`** (verified from DigiKey URL `6594044`) across `scripts/gen_docs.py`, `docs/RP-TRAIN-001_BOM.csv`, and `docs/RP-TRAIN-001_Assembly_and_Qualification.*`. Also corrected stale schematic LCSC fields on `J1` (`C165948`), `J2` (`C5159529`), and `J4` (`C32713281`).
- **Remaining Limitations:** DigiKey/Mouser product pages still return HTTP 403 to automated fetches; all 15/15 LCSC SKUs/prices/stock are live-verified.
- **Final Disposition:** **RESOLVED.**

### P1-004 — USB-C Qualification Fixture (`eLabGuy USB3.1-CM-CM-V1A`)

- **Corrective Action:** Downloaded and evaluated `docs/datasheets/eLabGuy_USB3.1-CM-CM-V1A_Rev1.1.pdf`. Documented: (1) **Assembly required** — ships as an unassembled kit (PCB + 2x USB-C male plugs + 2x 12-pin terminal blocks + 1x 24-pin 2.54 mm header); user solders 1-2 plugs and 2.54 mm headers; (2) **Individual contact access** — all 24 pins (`A1-A12`, `B1-B12`) individually labeled on two 12-pin rows for unpowered continuity testing; (3) **Shared contacts** — datasheet does not guarantee isolated `GND`/`VBUS` on the fixture, so pre-test DMM verification is mandatory (RP-TRAIN-001 keeps all 24 `J2` pads isolated on-board, so individual joint continuity remains testable even if fixture buses `GND`/`VBUS`; short checks run with plug removed); (4) **Orientation** — mark Side A (`A1.GND`) on fixture silkscreen (180 deg flip swaps Row A & Row B); (5) **Estimated tooling cost** — ~$12-$18 USD est. (marked **unverified** as `elabbay.com` timed out).
- **Files Changed:** `docs/datasheets/eLabGuy_USB3.1-CM-CM-V1A_Rev1.1.pdf`, `scripts/gen_docs.py`, `docs/RP-TRAIN-001_Assembly_and_Qualification.*`.
- **Final Disposition:** **RESOLVED.**

### P2-004 — Validation Pipeline Hardening

- **Corrective Action:** Confirmed KiCad 9.0.2 supports `--exit-code-violations` on both `sch erc` and `pcb drc` and `--format kicadxml` on `sch export netlist`. Updated `Makefile` with stamp-file dependency gating (`.build/erc.ok -> .build/drc.ok -> .build/validate.ok -> fab/renders/docs/bench-map`) safe under `make -j`, added `rm -rf fab && mkdir -p fab/stencil` before every Gerber export, and rewrote `scripts/verify_netlist.py` to parse `RP-TRAIN-001.xml` via `xml.etree.ElementTree` (zero regex).
- **Verification:** Executed negative test in fresh checkout with deliberately injected DRC violation under `make -j4 fab` -> exited non-zero and produced zero `fab/` files; reverted and ran `make clean && make -j4 fab docs bench-map` -> exited 0.
- **Final Disposition:** **RESOLVED.**

### P2-005 — Schematic/PCB Metadata Parity

- **Corrective Action:** Added library-qualified `fp.SetFPID(pcbnew.LIB_ID(lib, mod))`, matched `in_bom=False` / `SetExcludedFromBOM(True)` on `H1-H4` and `TP1-TP75`, copied `MPN`/`LCSC` fields onto footprints, and moved the 3 customized footprints (`TestPoint_Pad_D1.0mm_Tight`, `QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm_Windowpane55`, `PinHeader_2x08_P2.54mm_Vertical_Compact`) into `kicad/RP.pretty`.
- **Parity Warning Counts (KiCad 9.0.2 `--schematic-parity`):**
  - **Before:** **192 warnings** (105 footprint-library mismatches, 79 BOM-exclusion mismatches, 8 isolated rework pads; KiCad 10 reported 218 incl. 26 missing fields).
  - **After:** **8 warnings** — exclusively the **8 intentionally isolated sacrificial rework pads** (`R9-R12` Pads 1 & 2, Zone Z2). **0 footprint mismatches, 0 BOM-exclusion mismatches, 0 missing component fields.**
- **Final Disposition:** **RESOLVED.**

### P2-006 — Printable High-Resolution Bench Qualification Map

- **Corrective Action:** Created `scripts/gen_bench_map.py` producing Letter landscape vector PDF (`docs/RP-TRAIN-001_Bench_Map.pdf`) and 300 DPI PNG (`docs/RP-TRAIN-001_Bench_Map.png`) with all component refdes, all 75 TP IDs + net names, USB-C contact numbering, header pinouts, LED polarity, J2 keepout zone, and zone-by-zone DMM measurement key (physical silkscreen kept uncluttered).
- **Final Disposition:** **RESOLVED.**

### P2-007 — QFN Documentation Clarification

- **Corrective Action:** Reworded QFN-16 exposed-pad wicking claims across `scripts/gen_docs.py`, `scripts/gen_evidence.py`, and `docs/RP-TRAIN-001_Assembly_and_Qualification.*` to state that windowpane paste + center tented via **reduces** (not eliminates) solder-wicking risk, and added an explicit 4-step **Post-Reflow Inspection Procedure**.
- **Final Disposition:** **RESOLVED.**

---

## Independent Verification Breakdown

- **Executed Tests:** KiCad 9.0.2 ERC (`--severity-all --exit-code-violations`: **0 errors, 0 warnings**); DRC (`--severity-all --exit-code-violations`: **0 violations, 0 unconnected pads, 0 footprint errors**); `--schematic-parity` (**8 intentional Z2 rework pad warnings only**, down from 192); XML netlist parity (**105/105 components, 106/106 nets, 0 mismatches**); negative `make -j4 fab` violation-gating test + clean fresh-checkout build in `/tmp/fresh_checkout_r2`; Gerbers/drill/stencil re-imported via `gerbv`.
- **Manual Checks:** Visually inspected `JAE_DX07S024WJ3_Dwg.pdf`, `HRO_TYPE-C-31-M-12.pdf` (PCB + side view), `eLabGuy_USB3.1-CM-CM-V1A_Rev1.1.pdf`, `P0-002_j1_footprint_comparison.png`, `RP-TRAIN-001_Bench_Map.png`, and `RP-TRAIN-001_top.png`.
- **Assumptions:** OSH Park 2-layer standard `$5.00/in2` pricing and default via tenting; LCSC primary sourcing; unpowered qualification except isolated 5.0 V DC on `J5`.
- **Outstanding Issues:** (1) Live DigiKey/Mouser cart pricing unverified (HTTP 403); (2) `eLabGuy USB3.1-CM-CM-V1A` live price/stock unverified (`elabbay.com` timed out); (3) 8 intentional isolated rework pad warnings in `--schematic-parity` (by design for Z2 sacrificial footprints).

---

## Suggested STATUS.md / Sprint 000 Update

> **Sprint 000 — RP-TRAIN-001 Rev A (Review Round 2 Addressed):** All P0/P1/P2 findings from Review Round 2 resolved on PR #2. Created project-local `kicad/RP.pretty` + `fp-lib-table` with Dec 2020 HRO `TYPE-C-31-M-12` footprint aligned to board edge (P0-002), bundled and verified official JAE `DX07S024WJ3_Dwg.pdf` (100% match), fixed JAE DigiKey SKU to `670-2950-1-ND` (P1-003), evaluated `eLabGuy USB3.1-CM-CM-V1A` fixture (P1-004), hardened parallel-safe `Makefile` with `--exit-code-violations` and XML netlist parser (P2-004), cut schematic-parity warnings from 192 to 8 intentional rework pads (P2-005), added printable Bench Qualification Map PDF/PNG (P2-006), and clarified QFN anti-wicking + post-reflow inspection (P2-007). ERC 0 / DRC 0 / 100% XML parity. Ready for final fabrication approval.

## Suggested Logical Commit Messages

1. `fix(RP-TRAIN-001): correct J1 HRO TYPE-C-31-M-12 footprint in local RP.pretty library (P0-002) and add JAE SJ117928 drawing`
2. `fix(RP-TRAIN-001): preserve library-qualified footprint IDs, BOM exclusions, and fields for schematic parity (P2-005)`
3. `build(RP-TRAIN-001): gate fab artifacts on --exit-code-violations under make -j and parse XML netlist (P2-004)`
4. `docs(RP-TRAIN-001): fix J2 DigiKey SKU (P1-003), evaluate eLabGuy fixture (P1-004), add Bench Map (P2-006), QFN inspection (P2-007), and REVIEW_RESPONSE_R2.md`
