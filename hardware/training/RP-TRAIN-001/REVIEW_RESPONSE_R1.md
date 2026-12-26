# RP-TRAIN-001 Rev A — Engineering Review Round 1 Response

**Date:** 2026-12-26 | **Revision:** Rev A (retained pending fabrication approval) | **Branch:** PR #2 (`diverdale/rackpower`)
**No fabrication orders, component purchases, or PR merges have been performed.**

---

## Per-Finding Disposition Summary

### P0-001 — Amphenol J2 Connector Keepout (Fabrication Blocker)

- **Corrective Action:** Extracted Amphenol `12401610E4#2A` Rev C keepout geometry (`7.50 x 6.80 mm` from PCB edge on `F.Cu`) and overlaid it on the pre-fix PCB (`renders/P0-001_before_amphenol_keepout.png`), confirming 12 `F.Cu` traces and 12 through-vias intruded into the keepout (and that routing Row B outside the keepout on 2-layer OSH Park 6 mil rules is geometrically infeasible). Replaced `J2` with **JAE Electronics `DX07S024WJ3R400`** (Active, USB-IF Certified, Vertical 24-Pin Full-SMD USB-C 3.2 Gen2 Receptacle, LCSC `C5159529`, 3,990 in stock, $1.8544; DigiKey `670-2910-1-ND`, Mouser `656-DX07S024WJ3R400`). Row A (`A1-A12`) fans straight North on `F.Cu` and Row B (`B12-B1`) fans straight South on `F.Cu` with **zero vias and zero traces under the connector body**. Added an explicit KiCad `RULE_AREA` keepout (`J2_BODY_KEEPOUT_FCU`) on `F.Cu` prohibiting tracks, vias, and copper fills across the connector body interior. Verified 4x PTH shell slots (`0.80 x 1.30 mm` drill = 31.5 mil >= 20 mil OSH Park; `1.20 x 1.70 mm` pad = 7.87 mil AR >= 5 mil), 2x NPTH alignment holes (0.60 mm), and 0.230 mm (9.06 mil) SMD inter-pad gaps.
- **Files Changed:** `scripts/gen_schematic.py`, `scripts/build_pcb.py`, `scripts/verify_netlist.py`, `scripts/gen_evidence.py`, `kicad/*`, `fab/*`, `docs/datasheets/JAE_DX07S024WJ3R400.pdf`.
- **Verification Performed:** KiCad 9 DRC (`--severity-all`) = **0 violations** with `J2_BODY_KEEPOUT_FCU` active; `verify_netlist.py` confirmed `vias_in_keepout=0`, `f_tracks_in_keepout=0`.
- **Supporting Evidence:** `renders/P0-001_before_amphenol_keepout.png`, `renders/P0-001_after_jae_keepout.png`, `renders/RP-TRAIN-001_top.png`, `docs/drc_report.rpt`.
- **Remaining Limitations:** JAE's exact `SJ117928` mechanical drawing PDF was behind an HTML redirect on `jae.com`; footprint dimensions were verified against KiCad's standard `USB_C_Receptacle_JAE_DX07S024WJ3R400` (derived from `SJ117928`), JAE's `DX07S024WJ3R400` product datasheet, and JAE's `DX07` vertical brochure (`MB-0336-5`) + `SJ117219` (`WJ1` sibling). Spot-check `SJ117928` from JAE portal before volume release.
- **Final Disposition:** **RESOLVED — Ready for re-review.**

### P1-001 — USB-C Qualification Fixture

- **Corrective Action:** Specified passive 24-pin USB-C male breakout plug (RisingSaplings/Flashtree 24-Pin USB-C Male Breakout Board, 2.54 mm header, Amazon ASIN `B09QXNT6PH`), mandatory pre-test DMM verification for internal GND/VBUS bus ties or CC resistors, complete unpowered pin-by-pin continuity & adjacent-pin short matrix for J1 (16P) and J2 (24P), and ordinary USB-C cable capability table.
- **Files Changed:** `scripts/gen_docs.py`, `docs/RP-TRAIN-001_Assembly_and_Qualification.md`, `docs/RP-TRAIN-001_Assembly_and_Qualification.pdf`.
- **Verification Performed:** Cross-checked all 12 J1 TPs and all 24 J2 TPs + SHLD against `kicad/net_manifest.json`.
- **Supporting Evidence:** Section 4 of `docs/RP-TRAIN-001_Assembly_and_Qualification.md`.
- **Remaining Limitations:** Inexpensive 24-pin breakouts vary by batch on internal GND/VBUS ties; pre-test fixture check is mandatory.
- **Final Disposition:** **RESOLVED.**

### P1-002 — BOM Procurement Readiness

- **Corrective Action:** Replaced out-of-stock GCT `USB4105-GF-A` (J1) with **Korean Hroparts Elec `TYPE-C-31-M-12`** (LCSC `C165948`, **168,715 in stock**, $0.1888, datasheet verified, drop-in KiCad footprint). Replaced J2 with **JAE `DX07S024WJ3R400`** (LCSC `C5159529`, **3,990 in stock**, $1.8544; DK `670-2910-1-ND`, Mouser `656-DX07S024WJ3R400`). Specified exact in-stock 2x8 header **hanxia `HX PZ2.54-2x8P ZZ`** (LCSC `C32713281`, **5,405 in stock**, $0.1257; DK/Mouser alt Amphenol `67996-216HLF`). Updated 3-board cost estimate.
- **Files Changed:** `scripts/gen_docs.py`, `docs/RP-TRAIN-001_BOM.csv`, `docs/RP-TRAIN-001_Assembly_and_Qualification.md`, `docs/datasheets/HRO_TYPE-C-31-M-12.pdf`.
- **Verification Performed:** All 15/15 BOM lines live-verified **IN STOCK** via LCSC API (2026-12-26).
- **Supporting Evidence:** `docs/RP-TRAIN-001_BOM.csv`.
- **Remaining Limitations:** DigiKey, Mouser, Newark, and TME returned HTTP 403 to automated fetches; DigiKey/Mouser PNs are cross-references with live pricing/stock explicitly marked unverified.
- **Final Disposition:** **RESOLVED (with distributor HTTP-403 limitation documented).**

### P2-001 — Portable Generator Scripts

- **Corrective Action:** Removed all hardcoded `/workspace/...` paths from every script; all resolve relative to `Path(__file__).resolve().parent.parent`. Added `Makefile` and `README.md` documenting dependencies and KiCad `9.0.x` (tested on `9.0.2`).
- **Files Changed:** `scripts/*.py`, `Makefile`, `README.md`.
- **Verification Performed:** Copied tree to fresh directory `/tmp/fresh_checkout/hardware/training/RP-TRAIN-001` and executed `make schematic pcb validate fab docs` cleanly (exit 0, 0 ERC, 0 DRC, 100% netlist parity).
- **Supporting Evidence:** Fresh-checkout execution verified; 0 hardcoded `/workspace` matches via `grep`.
- **Remaining Limitations:** None.
- **Final Disposition:** **RESOLVED.**

### P2-002 — Branding Reproducibility

- **Corrective Action:** Bundled `fonts/Rajdhani-Bold.ttf`, `fonts/Rajdhani-SemiBold.ttf`, SIL Open Font License 1.1 (`fonts/OFL.txt`, Copyright 2014 Indian Type Foundry), and `fonts/README.md`. Preserved native KiCad vector-polygon branding on `F.SilkS` and mirrored `B.SilkS`.
- **Files Changed:** `fonts/OFL.txt`, `fonts/README.md`, `scripts/verify_netlist.py`.
- **Verification Performed:** Programmatic silkscreen check (`min_height=1.00 mm`, `min_stroke=0.15 mm`, Rajdhani min stem 0.174 mm, 0 silkscreen DRC warnings) + visual render inspection.
- **Supporting Evidence:** `fonts/OFL.txt`, `renders/RP-TRAIN-001_top.png`, `renders/RP-TRAIN-001_bottom.png`.
- **Remaining Limitations:** None.
- **Final Disposition:** **RESOLVED.**

### P2-003 — Electrical Qualification Instructions & QFN-16 EP Paste/Via Wicking

- **Corrective Action:** Fixed U4 QFN-16 exposed-pad wicking by replacing the 4 vias-inside-paste-apertures with **1 single center tented via (0.254 mm drill)** framed by **4 windowpane F.Paste apertures (0.630 x 0.630 mm = 54.9% coverage, 0.113 mm clear of via drill)**. Rewrote qualification instructions with bare-board vs assembled-board sections, ESD clamp diode/substrate junction accounting, expected resistances, pass/fail criteria, and troubleshooting.
- **Files Changed:** `scripts/build_pcb.py`, `scripts/verify_netlist.py`, `scripts/gen_evidence.py`, `scripts/gen_docs.py`, `docs/RP-TRAIN-001_Assembly_and_Qualification.*`.
- **Verification Performed:** `verify_netlist.py` confirmed `panes=4`, `coverage=54.9%`, `thermal_vias=1`, `paste_via_overlap=0`.
- **Supporting Evidence:** `renders/P2-003_qfn_paste_via.png`, `fab/RP-TRAIN-001-F_Paste.gtp`, `docs/RP-TRAIN-001_Assembly_and_Qualification.md`.
- **Remaining Limitations:** None.
- **Final Disposition:** **RESOLVED.**

---

## Independent Verification Breakdown

- **Executed Tests:** KiCad 9 ERC (0 errors, 0 warnings); KiCad 9 DRC (0 violations, 0 unconnected pads, 0 footprint errors with `J2_BODY_KEEPOUT_FCU` active); netlist parity (105/105 components, 106/106 nets, 0 mismatches); programmatic keepout, QFN paste-vs-via, and silkscreen checks; Gerber (9 layers) + Excellon drill + F.Paste stencil export and `gerbv` re-import; fresh-checkout build from `/tmp/fresh_checkout/hardware/training/RP-TRAIN-001`; live LCSC API stock/price verification for all 15 BOM items.
- **Manual Checks:** Visual inspection of `RP-TRAIN-001_top.png`, `P0-001_before_amphenol_keepout.png`, `P0-001_after_jae_keepout.png`, `P2-003_qfn_paste_via.png`, `HRO_TYPE-C-31-M-12.pdf`, `Amphenol_12401610E4-2A_drawing.pdf`, and `JAE_DX07S024WJ1R350_SJ117219.pdf`.
- **Assumptions:** Unpowered coupon except optional isolated 5.0 V DC on J5 (Z7); OSH Park 2-layer standard $5.00/in2 pricing and default via tenting; LCSC primary sourcing where DigiKey/Mouser returned HTTP 403.
- **Outstanding Issues:** (1) Spot-check JAE `SJ117928` mechanical drawing directly from JAE portal before volume release; (2) verify DigiKey/Mouser live cart pricing if ordering from US distributors instead of LCSC.

---

## Suggested STATUS.md / Sprint 000 Update

> **Sprint 000 — RP-TRAIN-001 Rev A (Review Round 1 Addressed):** All P0/P1/P2 findings resolved on PR #2. Replaced J2 with vertical 24-pin JAE `DX07S024WJ3R400` + explicit `F.Cu` keepout rule area (0 vias/tracks in keepout), replaced out-of-stock J1 with HRO `TYPE-C-31-M-12` (168k in stock), specified exact 2x8 header `HX PZ2.54-2x8P ZZ`, fixed QFN-16 EP via wicking (54.9% windowpane paste + single center tented via), added OFL 1.1 font bundle, portable `Makefile` pipeline verified from fresh checkout, and upgraded qualification + USB-C fixture documentation. ERC 0 / DRC 0 / 100% netlist parity. Ready for Round 2 re-review; fabrication approval pending.

## Suggested Logical Commit Messages

1. `fix(RP-TRAIN-001): resolve P0-001 J2 keepout with vertical JAE DX07S024WJ3R400 and explicit F.Cu rule area`
2. `fix(RP-TRAIN-001): resolve P1-002 BOM sourcing (HRO TYPE-C-31-M-12, HX 2x8 header) and P2-003 QFN EP anti-wicking via`
3. `chore(RP-TRAIN-001): portable relative-path build pipeline (P2-001) and bundled Rajdhani OFL 1.1 fonts (P2-002)`
4. `docs(RP-TRAIN-001): add USB-C fixture matrix (P1-001), upgraded qualification guide (P2-003), and REVIEW_RESPONSE_R1.md`
