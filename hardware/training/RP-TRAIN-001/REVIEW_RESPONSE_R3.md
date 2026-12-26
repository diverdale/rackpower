# RP-TRAIN-001 Rev A — Round 3 corrective follow-up

Date: 2026-12-26. Base: `c3792b46` (PR #2). Rev A retained. No orders or merges.

## J1 mechanical correction

Source: bundled HRO TYPE-C-31-M-12 manufacturer drawing dated 2020-12-08,
recommended PCB layout (component side), NPTH centerline as origin.
Drawing tolerance is ±0.05 mm.

| Dimension | Round 2 | Corrected |
| --- | --- | --- |
| Long shell slot row Y | -0.64 mm | -0.50 mm |
| Short shell slot row Y | +3.54 mm | +3.68 mm |
| Board edge Y relative to NPTH | +5.29 mm | +5.79 mm |
| J1 board origin Y | 44.71 mm | 44.21 mm |

The body fabrication outline extends from Y=-1.07 to +6.28 mm (7.35 mm
body length), so the mating edge overhang is 0.49 mm. The courtyard was
extended accordingly. Hole/slot sizes and horizontal spacing are unchanged.

Updated the project-local footprint, embedded board footprint, J1 signal
fan-out and shell tracks, generator, evidence diagram, and automated
J1 locator/slot/edge regression in `verify_netlist.py`. The 12 fan-out turns
were shifted 0.25 mm north to restore clearance after the connector moved.
No schematic, BOM, board outline or non-J1 connection changes.

## Independent validation

- KiCad 10.0.8, using the saved KiCad 9-format source: ERC 0 violations.
- DRC 0 errors, 0 unconnected pads; 23 stock footprint-library mismatch
  warnings, identical to the independent Round 2 baseline. No local J1
  footprint mismatches, new warnings, or layout violations.
- Schematic parity adds only the 8 intentional isolated rework pads.
- Fresh XML netlist: 105/105 components, 106/106 nets, no node mismatches.
- J1 mechanical regression passes; J2 keepout has 0 vias/tracks; QFN paste
  coverage 54.9%, 0 direct paste/via overlap.
- Regenerated all Gerbers, Excellon, drill map, stencil and affected placement,
  bench map and board render outputs using KiCad 10.0.8. Excellon delta:
  exactly 2 locator hits and 4 shell slots moved; no other drill changes.
- Stencil files are byte-identical to their parent Gerber layers.

## Release build

The Makefile now validates saved sources on every build, retains explicit
generator targets, removes stale fab output before validation, and publishes
a staged fab directory only after exports and gerbv re-import succeed.
A negative parallel-build test on KiCad 10.0.8 (stock-library warnings)
returned nonzero and removed the previous fab directory.

The strict release target remains designed for KiCad 9.0.x with matching
libraries and gerbv. Those are not available in the independent review
environment, so the committed corrected fab exports are **review candidates,
not fabrication-approved**. The obsolete gerbv preview was removed rather
than represented as current. Before ordering, run on the matching toolchain:

```bash
make clean && make -j4 all
```

Inspect the newly generated gerbv preview and reports. KiCad 9.0.x clean
release validation, physical fit and final fabrication approval remain
unverified. No component or fabricator orders have been placed.
