# RackPower RP-TRAIN-001 Rev A — SMD Qualification PCB

Reusable 50.0 x 50.0 mm 2-layer OSH Park (1.6 mm FR4, 1 oz Cu, ENIG, purple soldermask) SMD soldering and rework qualification coupon for Sprint 000.

## Dependencies & Supported Versions

- **KiCad:** `9.0.x` (tested with `kicad-cli 9.0.2` and matching `pcbnew` Python bindings, plus standard KiCad 9 footprint & 3D libraries at `/usr/share/kicad/footprints` or via `KICAD9_FOOTPRINT_DIR`).
- **Python 3:** `fonttools`, `reportlab`, `Pillow`.
- **CLI Utilities:** `gerbv` (Gerber re-import verification), `poppler-utils` (`pdftoppm`).

## Reproducible Build & Validation

All scripts resolve paths relative to their own location (zero hardcoded workspace paths). From this directory:

```bash
make clean && make -j4 all
```

The release build validates the current saved KiCad schematic and PCB every time, then stages manufacturing files before publishing. Use `make regenerate` only when intentionally rebuilding the schematic and PCB from the generator scripts; it overwrites editable sources. KiCad 9.0.x with matching libraries remains the supported release toolchain.

**Rev A release status:** The post-Round 2 J1 correction and independent KiCad 10.0.8 exports are recorded in [Round 3](REVIEW_RESPONSE_R3.md). Final release requires strict KiCad 9.0.x validation and Gerber re-import on the matching toolchain; no fabrication approval has been granted.

## Directory Layout

- `kicad/` — Editable KiCad 9 project, schematic, symbol library, routed PCB, netlist.
- `fab/` — OSH Park Gerbers (9 layers), Excellon drill, drill map, and `stencil/`.
- `docs/` — BOM CSV, Assembly & Qualification PDF/MD, ERC/DRC reports, schematic & placement PDFs, datasheets.
- `renders/` — High-res top/bottom/angled renders, `gerbv` check, and Round 1 evidence (`P0-001_*`, `P2-003_*`).
- `fonts/` — `Rajdhani-Bold.ttf`, `Rajdhani-SemiBold.ttf`, SIL Open Font License 1.1 (`OFL.txt`), and attribution.
- `scripts/` — Portable Python generator & verification scripts.
- `REVIEW_RESPONSE_R1.md` — Engineering Review Round 1 response, evidence, and regression report.
