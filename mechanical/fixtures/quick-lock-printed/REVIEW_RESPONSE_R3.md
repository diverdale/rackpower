# Round 3 Prototype Release — Engineering Review Response

The two Round 3 mechanical corrections and the prototype-release deliverables are complete. `verify_fixture.py` exits with code `0` (`PASSED=True`, 0 failures) across the 100 / 150 / 200 mm rails. Nothing was merged, and no features or cosmetic changes were added beyond the requested corrections.

| # | Round 3 Finding | Resolution |
| :-: | :--- | :--- |
| **1** | **Pawl guidance:** the retractable pawl needed positive vertical guidance and must not move longitudinally relative to the carriage when locked; the Scotch-yoke slot had to allow the eccentric motion without adding carriage backlash; keep the existing cam mechanism. | Added a 3.0 mm front guide tongue on `pawl` that rides in a closed vertical groove in the front wall of `tower` and `fit_test_saddle`. Running clearance is ±0.200 mm in X, so **locked longitudinal backlash is 0.400 mm total**, set by the vertical guide. The Scotch-yoke slot keeps 0.200 mm pin-to-slot-wall clearance, with 0.000 mm³ cam∩pawl interference at 0°, 8°, 20°, 32° and 45°. The cam lever, eccentric pin and over-center lock are unchanged. Because the groove is closed on both sides, the pawl is installed **from below** before the tower slides onto the rail (now step 2 of the README assembly sequence). |
| **2** | **Validation coupon:** the Z = 44 mm cutoff sat below the Z = 49 mm cam-bay roof and could leave disconnected legs; keep a bridge above the cam bay; every structural part must be one connected solid; provide a single-color coupon plate. | `fit_test_saddle` cutoff raised to **Z = 55.00 mm**, leaving a **6.00 mm** continuous bridge above the cam-bay roof (fill ratio 1.000). `plate_fit_test_coupon.3mf` now uses the single-color PETG process (`25_single`, prime tower off) with every coupon part on extruder 1 (Charcoal): **0 AMS swaps**, 0.0 g prime tower, 0.0 g supports. `render_fit_test_coupon.png` shows the single-color plate next to the saddle with the 6.0 mm bridge marked. |
| **Bonus** | Hidden split in `jaw.stl` found by the connected-solid check. | The hollow swept thread core was filled and the relief neck widened to r = 6.3 mm; the external thread is unchanged. `jaw` is now 1 connected solid. |
| **3** | **Prototype release:** regenerate deliverables, confirm the 150 mm kit fits one P1S plate, add a physical validation checklist, update PR #5. | Regenerated all CAD exports, per-part 3MFs, the 4 plates, `assembled_150mm_with_rp_train_001.3mf`, `slice_report.json`, `verify_report.json` and all 5 renders. The 150 mm kit slices as **1 plate** with 0.0 g supports. README updated with the pawl-from-below assembly step, the Round 3 slice table, and a 7-item **Physical Validation Checklist** (assembly sequence, dovetail sliding fit, end-stop retention, cam locking and pawl retraction, locked longitudinal backlash, jaw 360° rotation and 15° detents, PCB retention and pad clearance on RP-TRAIN-001). |

## Verification (computational only)

- `verify_fixture.py`: exit code `0`, `PASSED=True`, 0 failures; 18/18 STLs watertight.
- Connected solids: all 15 structural printed parts have `connected_components == 1`.
- Pawl guidance (tower and saddle): ±0.200 mm X clearance, 0.400 mm total locked longitudinal backlash, bottom insertion 0.000 mm³, guided travel 0.000 mm³ at all five lever angles.
- Physical validation is **pending** the first Bambu P1S prints (coupon, then the 150 mm prototype). The fixture remains for hand soldering, assembly and inspection only; it is not qualified for hot-air rework or hotplate reflow.

## OrcaSlicer 2.5.4 — Bambu Lab P1S, Round 3

| Plate | Plates | Print Time | Total PETG | Charcoal | White | Safety Orange | AMS Swaps | Supports |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fit-Test Coupon** (`plate_fit_test_coupon.3mf`) | 1 | **1h 55m** (114.7 min) | **38.79 g** | 38.79 g | 0.00 g | 0.00 g | **0** | 0.0 g |
| **100 mm Kit** (`plate_100mm_kit.3mf`) | 1 | **5h 59m** (359.3 min) | **119.15 g** | 102.77 g | 0.73 g | 15.65 g | **83** | 0.0 g |
| **150 mm Kit ★** (`plate_150mm_kit.3mf`) | 1 | **6h 42m** (402.4 min) | **135.47 g** | 119.05 g | 0.77 g | 15.65 g | **83** | 0.0 g |
| **200 mm Kit** (`plate_200mm_kit.3mf`) | 1 | **7h 23m** (442.7 min) | **151.64 g** | 135.19 g | 0.80 g | 15.65 g | **83** | 0.0 g |

★ Preferred first physical prototype.

**Change from Round 2:** kit AMS swaps rose from 57 to 83 and kit weight by about 4.2 g. The guided pawl's tongue raises its print height from 10.8 mm to 16.0 mm, so Safety Orange is now used on layers 4–80 instead of 4–55. Printing the orange parts on a separate plate still keeps the fixture at 2 AMS swaps total (the face-down branding insert).
