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

Project files: [`hardware/training/RP-TRAIN-001/`](../../hardware/training/RP-TRAIN-001/)

Design is complete. ERC: 0 errors, 0 warnings. DRC: 0 violations, 0 unconnected
pads. Netlist parity: 105 components, 106 nets. Details are in the project
README and [`docs/RP-TRAIN-001_Assembly_and_Qualification.md`](../../hardware/training/RP-TRAIN-001/docs/RP-TRAIN-001_Assembly_and_Qualification.md).

## Current state

- Design complete, pending Dale Wright's review and pre-fab sign-off
- No fab or component orders placed
- Assembly and rework qualification not started

Outstanding pre-fab items are listed in the project README.

## Exit criteria

TBD. Record completion in [`STATUS.md`](../../STATUS.md) when the sprint closes.

## References

- [`ROADMAP.md`](../../ROADMAP.md)
- [`STATUS.md`](../../STATUS.md)
- [`hardware/training/RP-TRAIN-001/`](../../hardware/training/RP-TRAIN-001/)
