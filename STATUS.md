# Status

## Current sprint

**Sprint 000 — SMD Assembly Qualification** is in progress.

Sprint note: [`docs/sprints/sprint-000.md`](docs/sprints/sprint-000.md)

## Hardware

| Designation | Revision | State | Location |
| --- | --- | --- | --- |
| RP-TRAIN-001 | Rev A | Review Round 2 addressed on PR #2; ready for final independent review; fabrication approval pending | [`hardware/training/RP-TRAIN-001/`](hardware/training/RP-TRAIN-001/) |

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
- ERC 0 / DRC 0 / XML netlist parity 105/106

No fab or component orders have been placed. PR #1 and PR #2 are not to be
merged until fabrication approval.

## Firmware

TBD

## Software

TBD

## Mechanical

TBD

## Blockers

Fabrication approval pending. Remaining notes are listed in
[`REVIEW_RESPONSE_R2.md`](hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R2.md).

## Notes

- License: TBD
- Product specifications: TBD
