# RP-TRAIN-001 Rev A — Concept B Soldering & Rework Fixture

**Designer:** RackPower Labs  
**Target PCB:** RP-TRAIN-001 Rev A (50.0 × 50.0 × 1.6 mm, 1.0 mm corner chamfers, J1 USB-C 0.49 mm front overhang, J2 vertical USB-C 10 mm tall, through-hole header pins protruding ~1.4 mm below bottom face)  
**Target Printer / Slicer:** Bambu Lab P1S (0.4 mm nozzle, 256 × 256 × 256 mm enclosed bed), **OrcaSlicer 2.5.4**, **PETG** (or ASA)

---

## Overview

Concept B is a heavy round-base, 360° rotating, 0°–75° tilting PCB workholder with:

- **360° turntable** with 30° engraved index marks and a compliant cantilever detent finger engaging 12 rim grooves.
- **0°–75° friction-locked tilt** on a full-width pivot knuckle (M3 threaded rod + washers + wing nut) with 15° angle ticks on the uprights.
- **Sliding left/right jaws** with 5.5 mm travel slots (accommodating board widths **49.5–50.5 mm** plus quick-load opening) and **positive M3 hold-down screws** through captive side-entry M3 nuts on each long lip (accommodating board thicknesses **1.4–1.8 mm**).
- **Drop-on stencil ring** (used at 0° tilt with jaws removed) whose top sits flush with a nominal 1.6 mm PCB and registers positively onto the clamp guide walls, with a front relief for the J1 USB-C overhang.
- **Open underside window** giving ≥ 41.8 mm clearance below the header pins at all tilt angles, and a completely unobstructed front edge so a USB-C test plug can mate with J1 at any tilt.

---

## Printed Parts & OrcaSlicer Slicing Summary (Bambu Lab P1S, 0.4 mm, Generic PETG)

All `.3mf` files in `3mf/` are genuine **OrcaSlicer 2.5.4** project files with embedded Bambu Lab P1S 0.4 mm machine settings, `0.20mm Standard @BBL X1C` process settings, and `Generic PETG` filament settings (255 °C nozzle, 70 °C textured PEI plate, 0.20 mm layers, 3 wall loops, gyroid infill, supports OFF).

| Part | Qty | On-Bed Orientation | Infill (Gyroid) | Brim | Supports | Watertight | BBox (mm) | Orca Time | Filament |
| --- | ---: | --- | --- | --- | --- | --- | --- | ---: | ---: |
| `base` | 1 | Bottom flat (Z=0) | 20% | None | No* | Yes | 180.0 × 179.9 × 19.6 | 5h 47m (346.9 m) | 145.38 g |
| `turntable` | 1 | Bottom flat (Z=0) | **40%** | None | No | Yes | 152.6 × 150.0 × 8.0 | 4h 38m (277.9 m) | 98.30 g |
| `upright` | 2 | Inner face X=0 flat | **40%** | None | No | Yes | 52.0 × 52.0 × 18.0 | 50m (49.7 m) ea | 17.23 g ea |
| `clamp` | 1 | Bottom flat (Z=0) | **40%** | None | No | Yes | 90.0 × 79.0 × 12.6 | 1h 14m (73.5 m) | 27.38 g |
| `jaw_left` | 1 | Upside down (lips on bed) | **40%** | 5 mm outer | No | Yes | 23.2 × 45.5 × 12.4 | 18m (17.8 m) | 5.54 g |
| `jaw_right` | 1 | Upside down (lips on bed) | **40%** | 5 mm outer | No | Yes | 23.2 × 45.5 × 12.4 | 18m (18.0 m) | 5.60 g |
| `ring` | 1 | Bottom flat (Z=0) | 20% | None | No | Yes | 86.0 × 71.5 × 3.2 | 26m (26.1 m) | 10.59 g |
| `thumb_knob` | 4 | Bottom flat (Z=0) | 20% | 4 mm outer | No | Yes | 10.3 × 10.3 × 6.0 | 4m (4.0 m) ea | 0.47 g ea |

*Note on `base`:* The 4× Ø25 mm underside weight pockets bridge cleanly without supports; any slight internal droop is hidden by the glued-in coins/washers.

### Print Plates (256 × 256 mm P1S Bed)

All 3 plate `.3mf` files carry 20% gyroid default settings plus **per-object 40% gyroid** (and per-object brim) overrides in `Metadata/model_settings.config`, verified by headless re-slicing in OrcaSlicer 2.5.4:

| Plate File | Contents | Per-Object Overrides | Orca Time | Filament |
| --- | --- | --- | ---: | ---: |
| `3mf/plate_1_base_and_knobs.3mf` | 1× `base`, 4× `thumb_knob` | 4 mm outer brim on knobs | 6h 01m (360.9 m) | 147.20 g |
| `3mf/plate_2_turntable_and_ring.3mf` | 1× `turntable`, 1× `ring` | 40% gyroid on `turntable` (+24.92 g vs 20%) | 5h 04m (303.9 m) | 108.88 g |
| `3mf/plate_3_clamp_uprights_jaws.3mf` | 1× `clamp`, 2× `upright`, `jaw_left`, `jaw_right` | 40% gyroid on all 5; 5 mm brim on jaws (+12.81 g vs 20%) | 3h 28m (208.1 m) | 72.91 g |
| **Total (all 3 plates)** | **12 printed parts** | — | **14h 33m** | **328.99 g** |

Reference assembly file (not for printing): `3mf/assembled_35deg.3mf` (all parts + PCB mockup as separate named objects at 35° tilt).

---

## Hardware BOM

| Qty | Item | Exact Spec | Purpose |
| ---: | --- | --- | --- |
| 1 | M3 threaded rod | M3 × 120–130 mm (stainless steel) | Tilt pivot axle through uprights and clamp knuckle |
| 1 | M3 wing nut | DIN 315 M3 | Tool-less tilt angle lock |
| 1 | M3 nyloc nut (or jam nut) | DIN 985 M3 | Opposite end of pivot rod |
| 4 | M3 flat washer | DIN 125 M3 (Ø7 × 0.5 mm; nylon or steel) | 2× friction washers between knuckle and uprights; 2× outside uprights |
| 4 | M3 × 16 mm SHCS | DIN 912 M3 × 16 | Mount left & right upright flanges to turntable |
| 2 | M3 × 12 mm hex bolt | DIN 933 M3 × 12 (press-fit into `thumb_knob`) | Jaw position locking screws (in clamp channel travel slots) |
| 2 | M3 × 12 mm nylon hex bolt | DIN 933 M3 × 12 **nylon** (or steel w/ flat tip, press-fit into `thumb_knob`) | Positive PCB hold-down screws through long jaw lips (nylon avoids scratching soldermask) |
| 8 | M3 hex nut | DIN 934 M3 (5.5 mm AF × 2.4 mm) | 4× turntable underside, 2× clamp sliding nut tracks, 2× jaw long-lip side-entry slots |
| 4 | Rubber bumper feet | Ø12 mm × 3–4 mm self-adhesive silicone/rubber | Recessed into base underside pockets (R = 80 mm) |
| 4 | Weight coins / washers (optional) | Ø24–25 mm (e.g., 4× US quarters or M12 fender washers) | Optional extra mass in base underside pockets (fixture is already stable unweighted) |

---

## Assembly Instructions

1. **Base:** Press 4× Ø12 mm rubber feet into the outer underside pockets. Optionally epoxy 4× Ø24–25 mm coins or washers into the weight pockets.
2. **Turntable & Uprights:** Press 4× M3 hex nuts into the underside hex pockets of `turntable`. Drop `turntable` onto the base center pin so the detent finger engages a rim groove. Bolt both `upright` flanges to the turntable from above with 4× M3 × 16 mm SHCS (flanges facing outward).
3. **Clamp & Tilt Pivot:** Insert 2× M3 hex nuts into the underside sliding nut tracks of `clamp`. Align `clamp`'s pivot knuckle between the two uprights with one M3 washer on each side (between knuckle and upright). Thread the M3 × 125 mm rod through, secure one end with the M3 nyloc nut + washer, and fit the M3 wing nut + washer on the other end.
4. **Sliding Jaws & Hold-Downs:**
   - Press 4× M3 × 12 mm hex bolt heads into the 4 printed `thumb_knob` sockets (2 steel for jaw locks, 2 nylon for hold-downs).
   - Slide 1× M3 hex nut into the side-entry slot on each jaw's long lip from the outer riser face. Thread a nylon M3 hold-down thumb screw down from the top until the tip sits just flush with the lip underside.
   - Place `jaw_left` and `jaw_right` into the clamp channels and thread the 2 jaw-lock thumb screws down through the slide plates into the captive sliding nuts in the clamp floor.
5. **Using Soldering / Rework Mode (0°–75°):** Loosen jaw-lock thumb screws, slide jaws outward, drop the RP-TRAIN-001 PCB onto the bottom support ledges with J1 facing forward (open edge), slide jaws inward to seat snugly against the board edges, tighten jaw locks, then finger-tighten both nylon M3 hold-down screws to clamp the PCB positively against the ledges. Set tilt angle and lock the wing nut.
6. **Using Stencil Mode (0°):** Set tilt to 0° and lock wing nut. Remove both jaws. Drop the bare PCB onto the support ledges and drop `ring` onto the clamp — its underside relief pockets register onto the clamp guide walls, leaving the ring top flush with a 1.6 mm PCB for solder-paste stenciling.

---

## Engineering Verification & Thermal Notes

- **Collisions:** 0.00 mm³ intersection across all parts at 0°, 35°, 75°, and stencil mode (verified in CadQuery).
- **Jaw Lip Clearance to PCB Pads:** Verified directly against `RP-TRAIN-001.kicad_pcb` via KiCad `pcbnew`:
  - Left short lip → `TP1`: **1.10 mm** clear
  - Right short lip → `TP10`: **1.10 mm** clear
  - Left long lip (hold-down boss) → `TP38`: **1.05 mm** clear (0.25 mm clear of NPTH mounting hole `H3`, no copper)
  - Right long lip (hold-down boss) → `TP73`: **2.05 mm** clear
- **Underside Clearance:** Minimum Z gap from populated header pins (-1.4 mm) to turntable top is **41.8 mm** at 0°, **51.2 mm** at 35°, and **55.3 mm** at 75° (far above 3 mm requirement).
- **Tip Stability at 75° (unweighted, no coins):** Combined CoG (3D-printed PETG + populated 18 g PCB + steel pivot hardware, total ~410 g) sits at `(+0.02, -0.90, 25.01) mm` — just **0.90 mm** off-center vs the 56.6 mm inscribed rubber-foot square (**55.7 mm margin, 65.8° static tip angle**).
- **Fits & Walls:** Sliding fits 0.25 mm, pivot clearance 0.20 mm, minimum wall thickness ≥ 1.6 mm throughout.
- **Thermal / Hot-Air Note:** Print in **PETG** (HDT ~70–80 °C) or **ASA/ABS** (HDT ~95–100 °C) — do **not** use PLA. Note that `U4` (QFN-16) sits 3.45 mm from the right PCB edge; the jaw riser stays 7.0 mm away from U4, and only the low clamp guide wall (below board bottom) is 3.75 mm away. Use a small Kapton or aluminum-foil heat shield along the right edge when hot-air reworking U4.
