# Status

## Current sprint

**Sprint 000 — SMD Assembly Qualification** is in progress.

Sprint note: [`docs/sprints/sprint-000.md`](docs/sprints/sprint-000.md)

## Hardware

| Designation | Revision | State | Location |
| --- | --- | --- | --- |
| RP-TRAIN-001 | Rev A | Review Round 1 addressed on PR #2; ready for Round 2 independent re-review; fabrication approval pending | [`hardware/training/RP-TRAIN-001/`](hardware/training/RP-TRAIN-001/) |

Review Round 1 response:
[`hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R1.md`](hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R1.md)

- J2 is JAE `DX07S024WJ3R400` with explicit F.Cu keepout rule area
- J1 is HRO `TYPE-C-31-M-12`
- J4 is exact 2x8 header `HX PZ2.54-2x8P ZZ`
- QFN EP paste/via anti-wicking fix applied
- Rajdhani fonts and OFL 1.1 bundled
- Portable Makefile pipeline verified from a fresh checkout
- ERC 0 / DRC 0 / netlist parity 105/106

No fab or component orders have been placed. PR #1 and PR #2 are not to be
merged until fabrication approval.

## Firmware

TBD

## Software

TBD

## Mechanical

TBD

## Blockers

Fabrication approval pending. Remaining review notes are listed in
[`REVIEW_RESPONSE_R1.md`](hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R1.md).

## Notes

- License: TBD
- Product specifications: TBD
