# RackPower Labs — Quick-Lock Printed PCB Soldering Fixture

A **100% 3D-printed, support-free, zero-metal-hardware** PCB soldering fixture inspired by the Quick-Lock Pro, designed for **RP-TRAIN-001 Rev A** and future RackPower boards.

- **Parametric rail variants:** 100 mm, 150 mm, and 200 mm clear-span rails all share the exact same carriage assemblies.
- **Flush multi-color AMS branding:** Proportional `RACKPOWER LABS` logo (`Rajdhani-Bold` + `Rajdhani-SemiBold`) inlaid 0.80 mm flush into the front vertical rail face with **0.000 mm³** boolean overlap.
- **Single-plate Bambu P1S + AMS kits:** Each complete kit (AMS rail + 2× carriages) fits on **one 256 × 256 mm P1S build plate** with **0 supports**.

---

## Rail Variants & OrcaSlicer 2.5.4 Headless Print Estimates (Bambu P1S + AMS)

| Variant | Clear Span (between feet) | Overall Footprint (L × D × H) | PCB Width Range | Single-Plate Time | Total PETG | Charcoal (Slot 1) | White (Slot 2) | Safety Orange (Slot 3) | AMS Swaps | Supports |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **100 mm Kit** (`plate_100mm_kit.3mf`) | 100 mm | 120 × 95 × 23.5 mm | **10 – 62 mm** | **5h 51m** (351.1 min) | **111.83 g** | 95.4 g | 1.0 g | 15.5 g | 84 | 0.0 g (OFF) |
| **150 mm Kit** (`plate_150mm_kit.3mf`) | 150 mm | 170 × 95 × 23.5 mm | **10 – 112 mm** | **6h 35m** (395.2 min) | **128.29 g** | 111.7 g | 1.1 g | 15.4 g | 88 | 0.0 g (OFF) |
| **200 mm Kit** (`plate_200mm_kit.3mf`) | 200 mm | 220 × 95 × 23.5 mm | **10 – 162 mm** | **7h 17m** (437.3 min) | **144.65 g** | 127.9 g | 1.3 g | 15.4 g | 92 | 0.0 g (OFF) |

*Note: All three variants comfortably clamp the 50 × 50 mm `RP-TRAIN-001` board. Weights include the 35 mm AMS prime tower (~6.8 g).*

---

## AMS Filament Mapping & Slicer Settings

All `.3mf` files embed **Bambu Lab P1S 0.4 mm nozzle** + **Generic PETG** (255 °C nozzle, 70 °C textured PEI bed):

| AMS Slot | Filament | Color Hex | Assigned Parts | Infill (Gyroid) | Brim |
| :---: | :--- | :---: | :--- | :---: | :---: |
| **Slot 1** | Generic PETG — Charcoal | `#2B2E34` | Rail Body, 2× Sliding Towers, 2× V-Groove Jaws, 2× Pivot Pins | 25% (Rail, Towers) / 40% (Jaws, Pins) | 4 mm outer brim on Pivot Pins only |
| **Slot 2** | Generic PETG — White | `#F5F6F8` | Flush `RACKPOWER LABS` Rail Logo (Part 2 of multi-part Rail object) | 25% | None |
| **Slot 3** | Generic PETG — Safety Orange | `#FF6A1A` | 2× Cam-Lock Levers, 2× Toothed Pawls, 2× Knurled Tilt-Lock Thumb-Nuts | 40% | None |

- **Layer height:** 0.20 mm
- **Walls / Shells:** 3 wall loops, 5 top / 4 bottom shell layers
- **Supports:** **OFF** (100% support-free across every part)

---

## Assembly Guide (Zero Metal Hardware, ~2 Minutes)

1. **Pre-fit the threads:** Spin each orange **Knurled Thumb-Nut** (`thumb_nut`) onto the coarse M14×2.5 thread of its **V-Groove Jaw** (`jaw`) once or twice to smooth any PETG seam.
2. **Assemble each carriage (×2):**
   - Drop an orange **Toothed Pawl** (`pawl`, teeth facing down) into the central lower bay of the **Sliding Tower** (`tower`).
   - Insert an orange **Cam-Lock Lever** (`cam_lever`) above the pawl with its finger handle pointing toward the tower's **outer** face (opposite the 15° detent ring).
   - Push a **Pivot Pin** (`pivot_pin`) through the teardrop pivot bore in the tower legs and cam lever until the retaining head seats flush.
   - Slide the **V-Groove Jaw** axle from the inner detent side through the tower's upper Ø14.5 mm bore, and thread the orange **Knurled Thumb-Nut** onto the outer stub.
3. **Slide onto the rail:** With both orange cam levers flipped **up** (unlocked), slide the left and right carriages onto the dovetail rail from opposite ends (before snapping in or by tipping the pawl up slightly at the end-stop, or slide carriages onto the rail during step 2 before inserting the pivot pin — sliding onto the rail first then dropping in pawl + lever + pin is easiest!).
4. **Clamp a PCB:**
   - Seat the PCB edges in the 90° V-grooves, slide the towers inward until the compliant PETG bow-S flexures compress ~1 mm for a snug pinch, and flip both orange cam levers **down** to lock positively into the 1.5 mm rail serrations.
   - Rotate the board to any angle in 15° increments (full 360° flip, independently or together) and tighten the orange knurled thumb-nuts to lock the 15° Hirth detent rings solid.
5. **Optional rubber feet:** Four Ø8.4 × 1.0 mm underside recesses are molded into the 95 mm outrigger feet for stick-on silicone/rubber feet.

---

## Engineering Verification Summary (`verify_fixture.py`)

- **Mesh integrity:** 12/12 STL meshes watertight, manifold, non-zero volume, and fit the 256 × 256 mm P1S bed.
- **AMS inlay overlap:** `0.000000 mm³` boolean intersection between rail body and `RACKPOWER LABS` logo across 100, 150, and 200 mm variants.
- **Assembly collisions:** **NONE** across 0°, 35°, 90°, 180° locked and 0° unlocked states.
- **`RP-TRAIN-001.kicad_pcb` clearances:**
  - 1.20 mm deep 90° V-groove (0.80 mm flat root) gives **0.80 mm face overlap** on a 1.60 mm PCB (jaw span Y = 12.0–38.0 mm, 26 mm tall).
  - **All 75 test points clear:** nearest left `TP12` (+0.30 mm clear), nearest right `TP30` (+0.80 mm clear).
  - **4× corner M2.5 mounting holes:** +7.70 mm clear.
  - **Connectors & U4:** `J1` (+10.03 mm), `J2` (+9.17 mm), `J3` pad (+0.15 mm), `J4` (+7.17 mm), `J5` (+9.61 mm), `U4` (+2.93 mm).
- **360° flip clearance:** Minimum board Z (including J1/J2 USB-C connectors) across 360° is 39.34 mm → **+17.84 mm clear above rail top** (Z = 21.5 mm) and **+39.34 mm above bench**.
- **Tip stability:** 95 mm deep outrigger feet yield a **57.8°** front-to-back tip angle (CoG at Z = 29.7 mm).

---

## Package Contents

- `quick_lock_cad.py` — Parametric CadQuery 2.8.0 CAD generator
- `verify_fixture.py` & `verify_report.json` — Automated mesh, collision, PCB clearance, 360° flip, and stability verification
- `build_3mfs.py` & `3mf/slice_report.json` — OrcaSlicer 2.5.4 headless P1S + AMS project builder & slice report
- `render_all.py` & `renders/` — 4 high-resolution PNG renders (`render_hero_150mm.png`, `render_mechanism_detail.png`, `render_plate_150mm.png`, `render_rail_variants.png`)
- `quick_lock_cad.py` generates print-oriented STL and STEP files into `build/` for all 3 rail variants (body + logo) and 6 shared carriage parts
- `3mf/parts/` — Per-part OrcaSlicer `.3mf` files (including multi-part AMS `rail_100mm.3mf`, `rail_150mm.3mf`, `rail_200mm.3mf`)
- `3mf/plates/` — Ready-to-print single-plate P1S + AMS kits (`plate_100mm_kit.3mf`, `plate_150mm_kit.3mf`, `plate_200mm_kit.3mf`)
- `3mf/assembled_150mm_with_rp_train_001.3mf` — Visual assembly reference at 35° tilt
