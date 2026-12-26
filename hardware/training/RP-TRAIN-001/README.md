# RP-TRAIN-001 Rev A

SMD soldering and rework qualification PCB for Sprint 000.

Design is complete and pending Dale Wright's review and pre-fab sign-off.
No fab or component orders have been placed.

## Board

| Field | Value |
| --- | --- |
| Designation | RP-TRAIN-001 |
| Revision | Rev A |
| Size | 50.0 x 50.0 mm (1.0 mm corner chamfers) |
| Stackup | 2-layer FR4, 1.6 mm, 1 oz Cu |
| Finish | ENIG |
| Soldermask / silk | OSH Park purple soldermask, white silkscreen |
| Fabricator | OSH Park |

Full assembly, qualification, and review notes:
[`docs/RP-TRAIN-001_Assembly_and_Qualification.md`](docs/RP-TRAIN-001_Assembly_and_Qualification.md)

## Layout

| Path | Contents |
| --- | --- |
| [`kicad/`](kicad/) | Editable KiCad project, local symbol library, netlist |
| [`fab/`](fab/) | Released Rev A Gerbers, Excellon drill, drill map, stencil |
| [`docs/`](docs/) | Schematic PDF, BOM, placement, ERC/DRC reports, datasheets |
| [`renders/`](renders/) | 3D renders and gerbv top-layer check |
| [`scripts/`](scripts/) | Generator and verification scripts |
| [`fonts/`](fonts/) | Fonts used to generate vector silkscreen |

KiCad sources are the design authority. Fab files in `fab/` are the released
Rev A artifacts.

## Verification

Results recorded in the project docs and reports:

- KiCad 9 ERC (severity-all): 0 errors, 0 warnings
  ([`docs/erc_report.rpt`](docs/erc_report.rpt))
- KiCad 9 DRC (severity-all): 0 violations, 0 unconnected pads, 0 footprint
  errors ([`docs/drc_report.rpt`](docs/drc_report.rpt))
- Schematic-to-PCB netlist parity: 105/105 components, 106/106 nets, 0
  mismatches
- Gerbers (9 layers), Excellon drill, and F.Paste stencil exported and
  re-imported in gerbv ([`renders/gerbv_top_check.png`](renders/gerbv_top_check.png))

## Three-board cost estimate

No orders placed. Figures from the assembly and qualification notes; component
shipping excluded.

| Item | Amount |
| --- | --- |
| OSH Park 2-layer fab, 3 boards | $19.38 |
| Components, exact qty for 3 boards (LCSC) | $10.81 |
| Components, with LCSC MOQs | $14.76 |
| Total, exact qty | $30.19 |
| Total, with LCSC MOQs | $34.14 |

## Outstanding pre-fab items

From the project review notes:

1. GCT USB4105-GF-A is 0 stock at LCSC (C3020560). Source 3 pcs from
   DigiKey/Mouser, or substitute HRO TYPE-C-31-M-12 (C165948) with a matching
   KiCad footprint.
2. Amphenol 12401610E4#2A drawing marks a keepout under the connector shell.
   Row B vias are tented. Verify intact mask during rework, or use 4-layer /
   vertical JAE DX07S024WJ1R350 if zero vias under the shell are required.
3. J4 uses any standard 2.54 mm 2x8 male header, or two 1x8 C124381 headers.
4. DigiKey/Mouser product pages returned HTTP 403. DigiKey part numbers are
   cross-references with unverified live pricing.

## Fonts

Generator scripts expect Rajdhani Bold and SemiBold under `fonts/`. The
released Rev A ZIP did not include the TTF files or the OFL license text.
Silkscreen on the PCB is already converted to vector polygons.
