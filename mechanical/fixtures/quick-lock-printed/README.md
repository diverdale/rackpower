# RackPower Labs — Quick-Lock Printed PCB Soldering Fixture (Round 2)

A **100% 3D-printed, support-free, zero-metal-hardware** PCB soldering fixture inspired by the Quick-Lock Pro, designed for **RP-TRAIN-001 Rev A** and future RackPower boards.

> **Operating Envelope Warning:** This PETG fixture is intended for **hand soldering, assembly, probing, and inspection only**. It is **NOT qualified for hot-air rework or hotplate reflow** (PETG softens around ~80 °C).

---

## Key Features (Round 2 Mechanical Validation Build)

- **Parametric Open-Ended Rails + Removable Snap-Fit End Stops:** 100 mm, 150 mm *(preferred first physical prototype)*, and 200 mm clear-span rails all share the exact same interchangeable carriage assemblies. Both rail ends are open for smooth carriage installation and then positively capped with removable printed snap-latch end stops (`end_stop.stl`, zero metal hardware).
- **True Positive-Retraction Cam-Lock & Pawl:** An integral eccentric drive pin on the orange cam lever rides inside a horizontal Scotch-yoke slot in the toothed pawl. Flipping down (0°) snaps 8° over-center to lock 7 teeth positively into the 1.5 mm rail serrations; flipping up (45°) physically lifts the pawl **+1.38 mm** (**+0.53 mm** clear of rail teeth).
- **>= 0.50 mm Nominal Clearance Everywhere on `RP-TRAIN-001`:** Refined 0.95 mm deep 90° V-groove (0.60 mm flat root -> 0.45 mm nominal face overlap) clears all 75 test points (`TP12` +0.65 mm), all 4 corner M2.5 holes (+8.73 mm), `J3` pad (+0.50 mm), `J1`/`J2` USB-C, and `U4` QFN-16.
- **Face-Down Multi-Color AMS Branding Insert:** Each rail uses a separately printed, face-down `RACKPOWER LABS` insert (`Rajdhani-Bold` + `Rajdhani-SemiBold`) with white PETG on **layers 1-3 only (0.60 mm)** — just **2 AMS swaps** for the logo insert and **0 swaps** on the rail body itself.
- **Mechanical Fit-Test Validation Coupon:** Includes `plate_fit_test_coupon.3mf` (39.78 g, 2h 02m) to physically validate the dovetail sliding clearance, removable end-stop snap, positive cam-pawl lock, and M14x2.5 printed thread/nut fit before printing a full kit.

---

## Rail Variants & OrcaSlicer 2.5.4 Headless Print Estimates (Bambu P1S + AMS)

| Kit / Plate | Clear Span | Overall Footprint (L x D x H) | PCB Width Range | Single-Plate Time | Total PETG | Charcoal (Slot 1) | White (Slot 2) | Safety Orange (Slot 3) | AMS Swaps (vs R1) | Supports |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **100 mm Kit** (`plate_100mm_kit.3mf`) | 100 mm | 120 x 95 x 21.5 mm | **10 - 56 mm** | **5h 48m** (347.9 min) | **114.91 g** | 99.7 g | 0.7 g | 14.5 g | **57** (was 84, -32%) | 0.0 g |
| **150 mm Kit ★** (`plate_150mm_kit.3mf`) | 150 mm | 170 x 95 x 21.5 mm | **10 - 106 mm** | **6h 30m** (389.7 min) | **131.24 g** | 116.0 g | 0.8 g | 14.5 g | **57** (was 88, -35%) | 0.0 g |
| **200 mm Kit** (`plate_200mm_kit.3mf`) | 200 mm | 220 x 95 x 21.5 mm | **10 - 156 mm** | **7h 10m** (430.2 min) | **147.41 g** | 132.1 g | 0.8 g | 14.5 g | **57** (was 92, -38%) | 0.0 g |
| **Fit-Test Coupon** (`plate_fit_test_coupon.3mf`) | 40 mm stub | 40 x 51.5 x 21.5 mm | Test only | **2h 02m** (122.1 min) | **39.78 g** | 31.7 g | 0.0 g | 8.1 g | **54** (0 if 1-color) | 0.0 g |

*★ 150 mm Kit is the preferred first physical prototype. Standalone per-part note: each rail prints in 1 color (**0 AMS swaps**) and each face-down `branding_insert_XXXmm.3mf` prints in **8.6-10.5 min / 2.01-2.47 g** with **only 2 AMS swaps**. Printing Charcoal + Face-Down Insert on Plate A and the 6 small Orange parts on Plate B reduces total fixture AMS swaps to **2 swaps total**.*

---

## AMS Filament Mapping & Print Settings

Embedded in all `.3mf` files (**Bambu Lab P1S 0.4 mm nozzle**, **Generic PETG** 255 °C nozzle / 70 °C textured PEI bed, 0.20 mm layers, 3 walls, 5 top / 4 bottom shells, **supports OFF**):

| AMS Slot | Filament | Color Hex | Assigned Parts | Gyroid Infill | Brim |
| :---: | :--- | :---: | :--- | :---: | :---: |
| **Slot 1** | Generic PETG — Charcoal | `#2B2E34` | Rail, Insert Backing, 2x End Stops, 2x Towers, 2x Jaws, 2x Pivot Pins | 25% (Rail/Towers/Insert) / 40% (End Stops/Jaws/Pins) | 4 mm outer brim on Pivot Pins only |
| **Slot 2** | Generic PETG — White | `#F5F6F8` | Flush Face-Down `RACKPOWER LABS` Logo (Layers 1-3 only, 0.60 mm) | 25% | None |
| **Slot 3** | Generic PETG — Safety Orange | `#FF6A1A` | 2x Cam-Lock Levers, 2x Slotted Toothed Pawls, 2x Knurled Thumb-Nuts | 40% | None |

---

## Physical Assembly Sequence (Zero Metal Hardware, ~3 Minutes)

1. **Test-fit threads:** Thread each orange **Knurled Thumb-Nut** (`thumb_nut`) onto the M14x2.5 stub of its **V-Groove Jaw** (`jaw`) once or twice to smooth any print seam.
2. **Slide bare towers onto the open-ended rail:** Slide both **Sliding Towers** (`tower`) onto the rail from opposite ends with their 15° Hirth detent rings facing **inward** toward each other.
3. **Install removable end stops:** Slide one **End-Stop Clip** (`end_stop`) onto each rail end until its top compliant snap-latch clicks positively into the rail top retention pocket. *(To remove a carriage later, lift the top snap-latch tab and slide the end stop off.)*
4. **Install positive-retraction cam-pawl locks (x2):**
   - Drop the orange **Toothed Pawl** (`pawl`, teeth down, yoke slot toward back `+Y`) into the tower lower central bay.
   - Insert the orange **Cam-Lock Lever** (`cam_lever`, handle pointing outward away from the PCB) so its integral eccentric drive pin engages inside the pawl horizontal yoke slot.
   - Push the flat-bottom **Pivot Pin** (`pivot_pin`) through the tower teardrop pivot bore and cam lever until the head seats flush. Verify that flipping the lever up (45°) positively lifts the pawl clear of the rail teeth and flipping down (0°) snaps over-center to lock.
5. **Install rotating jaws & thumb-nuts (x2):** Insert each **V-Groove Jaw** axle from the inner detent side through the tower upper Ø14.5 mm bore, and thread the orange **Knurled Thumb-Nut** onto the outer stub.
6. **Snap in the face-down branding insert:** Flip the `RACKPOWER LABS` branding insert upright and press it flush into the rail recessed front pocket (keyed 45° top bevel seats upward).
7. **Optional rubber feet:** Apply four <=Ø8 mm stick-on silicone/rubber feet into the 1.0 mm underside recesses of the 95 mm outrigger feet.

---

## Computational Verification vs. Physical Validation

### Computational Verification (Completed — `verify_fixture.py` exit code `0`, `PASSED=True`)

- **Meshes:** 18/18 exported STLs are watertight, manifold, flat on `Z = 0`, and fit the 256 x 256 mm P1S bed.
- **AMS Insert Non-Overlap:** `0.000000 mm³` boolean intersection between insert body and `RACKPOWER LABS` logo on all 3 rail variants.
- **Assembly Sequence & End-Stop Retention (100 / 150 / 200 mm):** Open-end carriage slide-on `0.000 mm³` interference; end-stop collision `0.000 mm³` with `26.35 mm³` positive lug engagement inside the rail pocket; branding insert snap-in `0.000 mm³` interference.
- **Cam-Pawl Kinematics (0°, 8°, 20°, 32°, 45°):** Full-pair collision checks (no blind exclusions) confirm `0.000 mm³` interference for `cam∩pawl`, `cam∩tower`, `cam∩nut`, `pawl∩tower`, and `pawl∩pin` across the entire sweep; `0.070 mm` over-center preload snap at `8°`; `+1.380 mm` positive vertical lift at `45°` (`+0.530 mm` clear above rail teeth).
- **All 3 Rail Variants (100 / 150 / 200 mm x 5 states = 15 assemblies):** `0` collision violations across all pairs (with intentional mating contacts explicitly quantified).
- **`RP-TRAIN-001.kicad_pcb` Clearance + Tolerance Stackup:**
  - Nominal overlap `0.45 mm` | Worst-case overlap `0.73 mm` (PCB `-0.16 mm` + FDM `+0.20 mm`) | Thick PCB (`1.76 mm`) engagement `0.37 mm/side`.
  - All 75 test points clear: worst `TP12` = **+0.65 mm nominal** (**+0.37 mm worst-case**); right-side `TP29-TP32` = **+1.15 mm nominal**.
  - 4x corner M2.5 holes: **+8.73 mm nominal**.
  - Connectors & U4: `J3` pad **+0.50 mm nominal** (**+0.22 mm worst-case**; >2.5 mm if board is shifted 4 mm in Y), `U4` **+3.27 mm**, `J4` **+7.52 mm**, `J2` **+9.79 mm**, `J5` **+9.96 mm**, `J1` **+10.82 mm**.
- **360° Rotation & Stability:** `+17.84 mm` clear above rail top (`+39.34 mm` above bench) across 360°; front-to-back tip angles `55.3°` (100 mm), `58.1°` (150 mm), `60.4°` (200 mm).
- **Headless Slicing:** All 3 kit plates + fit-test coupon plate sliced cleanly in OrcaSlicer 2.5.4 with 0 errors and 0.0 g supports.

### Physical Validation (Pending First Bambu P1S Print)

The following checks require physical PETG prints on the Bambu Lab P1S and are **not yet complete**:

1. Print `plate_fit_test_coupon.3mf` first to verify real-world PETG sliding feel on the 0.25 mm dovetail, snap-latch end-stop retention force, cam-pawl over-center snap & retraction clearance, and M14x2.5 nut thread smoothness.
2. Print the preferred `plate_150mm_kit.3mf` prototype and verify clamping retention, 360° flip feel, and hand-soldering stability with a physical `RP-TRAIN-001 Rev A` board.
