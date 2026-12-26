# Sprint 000 — SMD Assembly Qualification

## Objective

Qualify SMD assembly and rework using `RP-TRAIN-001 Rev A`, a 50x50 mm 2-layer
OSH Park PCB intended for soldering and rework practice.

## In scope

- Design of `RP-TRAIN-001 Rev A`
- Placement of design files under `hardware/training/RP-TRAIN-001/`
- Fabrication path: OSH Park, 2-layer
- Assembly and rework qualification on that board

## Out of scope

- Production appliance hardware (`hardware/rackpower/`)
- Firmware, software, and mechanical design for the appliance
- Product specifications beyond this qualification board

## Board

| Field | Value |
| --- | --- |
| Designation | RP-TRAIN-001 |
| Revision | Rev A |
| Size | 50.0 x 50.0 mm |
| Layers | 2 |
| Thickness / copper | 1.6 mm, 1 oz |
| Finish | ENIG |
| Fabricator | OSH Park |
| Purpose | SMD soldering and rework qualification |
| J1 | HRO `TYPE-C-31-M-12` with local December 2020 footprint |
| J2 | JAE `DX07S024WJ3R400` with explicit F.Cu keepout rule area |
| J4 | hanxia `HX PZ2.54-2x8P ZZ` |

Project files: [`hardware/training/RP-TRAIN-001/`](../../hardware/training/RP-TRAIN-001/)

Round 3 independent verification (KiCad 10.0.8): ERC 0; DRC 0 errors / 0
unconnected pads, 23 stock-library mismatch warnings; XML netlist parity
105/105 components and 106/106 nets. Schematic-parity adds 8 intentional Z2
rework-pad warnings. Strict KiCad 9 release validation and Gerber re-import remain pending.

## Current state

- Review Round 2 addressed on PR #2
- Round 3 J1 datum and release-gate correction complete; final release check pending
- Fabrication approval pending
- No fab or component orders placed
- Assembly and rework qualification not started

Round 2 changes include the local J1 footprint library, JAE drawing
verification, DigiKey SKU correction, eLabGuy fixture notes, Makefile
validation gating, schematic-parity metadata, Bench Map, and QFN inspection
procedure. Details:
[`REVIEW_RESPONSE_R2.md`](../../hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R2.md)

Round 3 follow-up details: [REVIEW_RESPONSE_R3.md](../../hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R3.md).

## Exit criteria

TBD. Record completion in [`STATUS.md`](../../STATUS.md) when the sprint closes.

## References

- [`ROADMAP.md`](../../ROADMAP.md)
- [`STATUS.md`](../../STATUS.md)
- [`hardware/training/RP-TRAIN-001/`](../../hardware/training/RP-TRAIN-001/)
- [`REVIEW_RESPONSE_R1.md`](../../hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R1.md)
- [`REVIEW_RESPONSE_R2.md`](../../hardware/training/RP-TRAIN-001/REVIEW_RESPONSE_R2.md)
