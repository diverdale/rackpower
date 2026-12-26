# Status

## Current sprint

**Sprint 000 — SMD Assembly Qualification** is in progress.

Sprint note: [`docs/sprints/sprint-000.md`](docs/sprints/sprint-000.md)

## Hardware

| Designation | Revision | State | Location |
| --- | --- | --- | --- |
| RP-TRAIN-001 | Rev A | Round 3 J1 correction on PR #2; KiCad 9 release check and fabrication approval pending | [`hardware/training/RP-TRAIN-001/`](hardware/training/RP-TRAIN-001/) |

Review Round 2 response:
[`hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R2.md`](hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R2.md)

- Project-local `kicad/RP.pretty` and `fp-lib-table` with December 2020 HRO `TYPE-C-31-M-12` footprint (P0-002)
- Official JAE `DX07S024WJ3_Dwg.pdf` included; footprint match recorded as 100%
- J2 DigiKey SKU corrected to `670-2950-1-ND` (P1-003)
- eLabGuy `USB3.1-CM-CM-V1A` fixture evaluated (P1-004)
- Makefile gated on `--exit-code-violations`; XML netlist parser (P2-004)
- Schematic-parity warnings reduced from 192 to 8 intentional Z2 rework pads (P2-005)
- Printable Bench Qualification Map added (P2-006)
- QFN anti-wicking wording and post-reflow inspection added (P2-007)
- Round 3: corrected J1 slot and board-edge datum; added mechanical regression and fresh validation gate
- Independent KiCad 10.0.8: ERC 0, DRC 0 errors / 0 unconnected pads / 23 stock-library warnings, XML netlist parity 105/106
- Final KiCad 9.0.x and Gerber re-import check pending; see [Round 3](hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R3.md)

No fab or component orders have been placed. PR #1 and PR #2 are not to be
merged until fabrication approval.

## Firmware

TBD

## Software

TBD

## Mechanical

TBD

## Blockers

Fabrication approval and strict KiCad 9 release validation pending. See
[`REVIEW_RESPONSE_R3.md`](hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R3.md).

## Notes

- License: TBD
- Product specifications: TBD
