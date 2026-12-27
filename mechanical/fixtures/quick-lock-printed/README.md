# RackPower Labs — Quick-Lock Printed PCB Soldering Fixture (Round 3 — Prototype Release)

A **100% 3D-printed, support-free, zero-metal-hardware** PCB soldering fixture inspired by the Quick-Lock Pro, designed for **RP-TRAIN-001 Rev A** and future RackPower boards.

> **Operating Envelope Warning:** This PETG fixture is intended for **hand soldering, assembly, probing, and inspection only**. It is **NOT qualified for hot-air rework or hotplate reflow** (PETG softens around ~80 °C).

---

## Key Features (Round 3 Prototype Release Build)

- **Parametric Open-Ended Rails + Removable Snap-Fit End Stops:** 100 mm, 150 mm *(preferred first physical prototype)*, and 200 mm clear-span rails all share the exact same interchangeable carriage assemblies. Both rail ends are open for smooth carriage installation and then positively capped with removable printed snap-latch end stops (`end_stop.stl`, zero metal hardware).
- **True Positive-Retraction Cam-Lock & Pawl:** An integral eccentric drive pin on the orange cam lever rides inside a horizontal Scotch-yoke slot in the toothed pawl. Flipping down (0°) snaps 8° over-center to lock 7 teeth positively into the 1.5 mm rail serrations; flipping up (45°) physically lifts the pawl **+1.38 mm** (**+0.53 mm** clear of rail teeth).
- **Positive Vertical Pawl Guidance (Round 3):** Each toothed pawl has a 3.0 mm front guide tongue that rides in a closed vertical groove in the front wall of the tower (and of the coupon saddle). The groove is closed on both X sides, so it positively guides the pawl vertically and prevents longitudinal movement of the pawl relative to the carriage when locked: **±0.20 mm** running clearance → **0.40 mm total locked longitudinal backlash**, set by the vertical guide rather than by the Scotch-yoke slot (pin-to-slot clearance 0.20 mm, 0.000 mm³ interference at 0°, 8°, 20°, 32°, 45°). Because the groove is closed on both sides, the pawl is installed **from below** into the tower before the tower is slid onto the rail.
- **>= 0.50 mm Nominal Clearance Everywhere on `RP-TRAIN-001`:** Refined 0.95 mm deep 90° V-groove (0.60 mm flat root -> 0.45 mm nominal face overlap) clears all 75 test points (`TP12` +0.65 mm), all 4 corner M2.5 holes (+8.73 mm), `J3` pad (+0.50 mm), `J1`/`J2` USB-C, and `U4` QFN-16.
- **Face-Down Multi-Color AMS Branding Insert:** Each rail uses a separately printed, face-down `RACKPOWER LABS` insert (`Rajdhani-Bold` + `Rajdhani-SemiBold`) with white PETG on **layers 1-3 only (0.60 mm)** — just **2 AMS swaps** for the logo insert and **0 swaps** on the rail body itself.
- **Mechanical Fit-Test Validation Coupon (single-color, Round 3):** `plate_fit_test_coupon.3mf` prints entirely in Charcoal PETG (**0 AMS swaps**, 0.0 g prime tower, 38.79 g, 1h 55m) to physically validate the dovetail sliding clearance, removable end-stop snap, positive cam-pawl lock with vertical pawl guide, and M14x2.5 printed thread/nut fit before printing a full kit. The `fit_test_saddle` cutoff is at **Z = 55.0 mm**, leaving an intact **6.0 mm** structural bridge above the Z = 49.0 mm cam-bay roof, and every printed structural part is a single connected solid.

---

## Rail Variants & OrcaSlicer 2.5.4 Headless Print Estimates (Bambu P1S + AMS)

| Kit / Plate | Clear Span | Overall Footprint (L x D x H) | PCB Width Range | Single-Plate Time | Total PETG | Charcoal (Slot 1) | White (Slot 2) | Safety Orange (Slot 3) | AMS Swaps | Supports |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **100 mm Kit** (`plate_100mm_kit.3mf`) | 100 mm | 120 x 95 x 21.5 mm | **10 - 56 mm** | **5h 59m** (359.3 min) | **119.15 g** | 102.8 g | 0.7 g | 15.6 g | **83** | 0.0 g |
| **150 mm Kit ★** (`plate_150mm_kit.3mf`) | 150 mm | 170 x 95 x 21.5 mm | **10 - 106 mm** | **6h 42m** (402.4 min) | **135.47 g** | 119.1 g | 0.8 g | 15.6 g | **83** | 0.0 g |
| **200 mm Kit** (`plate_200mm_kit.3mf`) | 200 mm | 220 x 95 x 21.5 mm | **10 - 156 mm** | **7h 23m** (442.7 min) | **151.64 g** | 135.2 g | 0.8 g | 15.6 g | **83** | 0.0 g |
| **Fit-Test Coupon** (`plate_fit_test_coupon.3mf`) | 40 mm stub | 40 x 51.5 x 21.5 mm | Test only | **1h 55m** (114.7 min) | **38.79 g** | 38.8 g | 0.0 g | 0.0 g | **0** (single-color) | 0.0 g |

*★ 150 mm Kit is the preferred first physical prototype and fits on a single 256 x 256 mm P1S plate (1 plate, 0.0 g supports). Kit totals include the prime tower (6.53 g on the AMS kit plates; 0.0 g on the single-color coupon). Standalone per-part note: each rail prints in 1 color (**0 AMS swaps**) and each face-down `branding_insert_XXXmm.3mf` prints in **8.6-10.5 min / 2.01-2.47 g** with **only 2 AMS swaps**.*

*Round 3 vs Round 2: the guided pawl's front tongue increases the pawl print height from 10.8 mm to 16.0 mm, so Safety Orange is now present on layers 4-80 instead of 4-55. Kit AMS swaps therefore rise from 57 to **83**, and kit weight rises by about 4.2 g (larger pawls + prime tower). Printing the Charcoal parts + face-down insert on one plate and the 6 small Orange parts on a second plate still keeps the fixture at **2 AMS swaps total**.*

---

## AMS Filament Mapping & Print Settings

Embedded in all `.3mf` files (**Bambu Lab P1S 0.4 mm nozzle**, **Generic PETG** 255 °C nozzle / 70 °C textured PEI bed, 0.20 mm layers, 3 walls, 5 top / 4 bottom shells, **supports OFF**):

| AMS Slot | Filament | Color Hex | Assigned Parts | Gyroid Infill | Brim |
| :---: | :--- | :---: | :--- | :---: | :---: |
| **Slot 1** | Generic PETG — Charcoal | `#2B2E34` | Rail, Insert Backing, 2x End Stops, 2x Towers, 2x Jaws, 2x Pivot Pins | 25% (Rail/Towers/Insert) / 40% (End Stops/Jaws/Pins) | 4 mm outer brim on Pivot Pins only |
| **Slot 2** | Generic PETG — White | `#F5F6F8` | Flush Face-Down `RACKPOWER LABS` Logo (Layers 1-3 only, 0.60 mm) | 25% | None |
| **Slot 3** | Generic PETG — Safety Orange | `#FF6A1A` | 2x Cam-Lock Levers, 2x Slotted Toothed Pawls, 2x Knurled Thumb-Nuts | 40% | None |

The Round 3 fit-test coupon plate (`plate_fit_test_coupon.3mf`) is the exception: it uses the single-color process (prime tower off) with **every coupon part on Slot 1 Charcoal PETG**, so it needs no AMS.

---

## Physical Assembly Sequence (Zero Metal Hardware, ~3 Minutes)

1. **Test-fit threads:** Thread each orange **Knurled Thumb-Nut** (`thumb_nut`) onto the M14x2.5 stub of its **V-Groove Jaw** (`jaw`) once or twice to smooth any print seam.
2. **Install each pawl into its tower from below (before the tower goes on the rail):** With the tower off the rail, slide the orange **Toothed Pawl** (`pawl`, teeth down, front guide tongue facing the tower front wall) **up from below** into the tower lower bay so its tongue enters the **closed vertical guide groove** in the tower front wall. The groove is closed on both sides, so the pawl cannot be inserted from the side; once the tower is on the rail, the rail blocks the bottom opening and retains the pawl.
3. **Slide the towers (with pawls installed) onto the open-ended rail:** Slide both **Sliding Towers** (`tower`) onto the rail from opposite ends with their 15° Hirth detent rings facing **inward** toward each other.
4. **Install removable end stops:** Slide one **End-Stop Clip** (`end_stop`) onto each rail end until its top compliant snap-latch clicks positively into the rail top retention pocket. *(To remove a carriage later, lift the top snap-latch tab and slide the end stop off.)*
5. **Install positive-retraction cam-lock levers (x2):**
   - Insert the orange **Cam-Lock Lever** (`cam_lever`, handle pointing outward away from the PCB) so its integral eccentric drive pin engages inside the pawl horizontal yoke slot.
   - Push the flat-bottom **Pivot Pin** (`pivot_pin`) through the tower teardrop pivot bore and cam lever until the head seats flush. Verify that flipping the lever up (45°) positively lifts the pawl clear of the rail teeth and flipping down (0°) snaps over-center to lock.
6. **Install rotating jaws & thumb-nuts (x2):** Insert each **V-Groove Jaw** axle from the inner detent side through the tower upper Ø14.5 mm bore, and thread the orange **Knurled Thumb-Nut** onto the outer stub.
7. **Snap in the face-down branding insert:** Flip the `RACKPOWER LABS` branding insert upright and press it flush into the rail recessed front pocket (keyed 45° top bevel seats upward).
8. **Optional rubber feet:** Apply four <=Ø8 mm stick-on silicone/rubber feet into the 1.0 mm underside recesses of the 95 mm outrigger feet.

---

## Computational Verification vs. Physical Validation

### Round 3 Computational Additions (Completed — `verify_fixture.py` exit code `0`, `PASSED=True`, 0 failures)

- **Vertical pawl guidance:** tower and `fit_test_saddle` guide grooves give ±0.200 mm X clearance → **0.400 mm total locked longitudinal backlash**; bottom insertion of the pawl `0.000 mm³` interference; guided vertical travel `0.000 mm³` interference at 0°, 8°, 20°, 32°, 45°.
- **Scotch-yoke slot:** pin-to-slot-wall clearance **0.200 mm** and `cam∩pawl` `0.000 mm³` at all five lever angles; the slot carries the eccentric pin's horizontal motion without adding carriage backlash.
- **Coupon bridge:** `fit_test_saddle` top Z = 55.00 mm, cam-bay roof Z = 49.00 mm → **6.00 mm** bridge, fill ratio 1.000.
- **Connected solids:** all 15 structural printed parts have `connected_components == 1` (including the corrected `jaw` and `fit_test_saddle`).
- **Meshes:** 18/18 exported STLs watertight.

### Round 2 Computational Verification (Completed — retained)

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

1. Print the single-color `plate_fit_test_coupon.3mf` first to verify real-world PETG sliding feel on the 0.25 mm dovetail, snap-latch end-stop retention force, cam-pawl over-center snap & retraction clearance, and M14x2.5 nut thread smoothness.
2. Print the preferred `plate_150mm_kit.3mf` prototype and verify clamping retention, 360° flip feel, and hand-soldering stability with a physical `RP-TRAIN-001 Rev A` board.

---

## Physical Validation Checklist (Prototype Release)

Print the single-color fit-test coupon first, then the 150 mm kit. Record pass/fail and measurements for each item.

| # | Check | Procedure | Pass Criteria |
| :-: | :--- | :--- | :--- |
| 1 | **Assembly sequence** | Follow the assembly sequence above: install each pawl from below into the tower guide groove, slide towers onto the open rail, fit end stops, then cam levers, pivot pins, jaws and thumb-nuts. | All parts assemble by hand without force, cutting or hardware; pawl tongue seats in the guide groove; nothing falls out once the tower is on the rail. |
| 2 | **Dovetail sliding fit** | With the lever up (45°), slide each carriage along the full rail length. | Smooth sliding with no binding or rocking; no perceptible side play. |
| 3 | **Removable end-stop retention** | Snap both end stops on; push a carriage firmly against each stop; then lift the latch tab and remove. | Snap-latch clicks into the pocket, stops stay seated under carriage pressure, and release cleanly when the tab is lifted. |
| 4 | **Cam locking & positive pawl retraction** | Flip each lever down to 0° and up to 45°, several times, on the coupon and the kit. | Lever snaps over-center and holds when locked; carriage cannot be pushed along the rail; at 45° the pawl lifts fully clear and the carriage slides freely. |
| 5 | **Longitudinal carriage backlash (locked)** | With the lever locked, push/pull the carriage along the rail and measure movement with a caliper or dial indicator. | Movement no greater than the computed **0.40 mm** guide clearance (plus print tolerance); pawl does not shift relative to the tower. |
| 6 | **Jaw 360° rotation & 15° detent locking** | Loosen thumb-nuts, rotate each jaw through 360°, tighten at several 15° detents. | Free, independent rotation through 360°; detents engage; tightened jaws hold angle under light finger pressure and soldering-iron contact. |
| 7 | **PCB edge retention & pad clearance (`RP-TRAIN-001`)** | Clamp a physical `RP-TRAIN-001 Rev A`, inspect both gripped edges, flip through 360°. | Board held firmly without slipping; jaw contact stays within ~0.45 mm of each edge; `TP12`, `J3` pad and all other test points/pads remain visible and untouched; USB-C edges open; board clears the rail through the full flip. |

These checks are **physical** validation and remain pending until the prints are made; all results above from `verify_fixture.py` are computational only.
