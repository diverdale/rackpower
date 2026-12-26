# RackPower

RackPower is a modular, USB-C-based smart DC power distribution appliance for
10-inch equipment racks.

Owner: Dale Wright (`diverdale`).

This repository holds the hardware, firmware, software, mechanical, manufacturing,
and test work for the project. Product specifications, interfaces, and ratings
are TBD until they are recorded in architecture documents and ADRs.

## Repository map

| Path | Contents |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | Conventions for agents and contributors |
| [`ROADMAP.md`](ROADMAP.md) | Phases and sprints |
| [`STATUS.md`](STATUS.md) | Current sprint and board status |
| [`hardware/training/`](hardware/training/) | Training and qualification boards |
| [`hardware/rackpower/`](hardware/rackpower/) | Production appliance hardware |
| [`firmware/`](firmware/) | Device firmware |
| [`software/`](software/) | Host, tooling, and related software |
| [`mechanical/`](mechanical/) | Enclosures, fixtures, and 10-inch rack mounting |
| [`manufacturing/`](manufacturing/) | Fab and assembly outputs, BOMs, vendor notes |
| [`tests/`](tests/) | Test plans, procedures, and results |
| [`docs/architecture/`](docs/architecture/) | System architecture |
| [`docs/decisions/`](docs/decisions/) | Architecture Decision Records (ADRs) |
| [`docs/sprints/`](docs/sprints/) | Sprint notes |
| [`.github/`](.github/) | Issue templates, pull request template, workflows |

## How work is organized

Work proceeds in numbered sprints. Each sprint has a note under
[`docs/sprints/`](docs/sprints/). Current state lives in [`STATUS.md`](STATUS.md).
Planned sequence lives in [`ROADMAP.md`](ROADMAP.md).

Architecture choices are recorded as ADRs in [`docs/decisions/`](docs/decisions/).
Use [`docs/decisions/0000-adr-template.md`](docs/decisions/0000-adr-template.md)
for new records. ADR 0001 adopts that practice.

Hardware projects use designations such as `RP-TRAIN-001 Rev A`. Editable KiCad
sources stay in the hardware tree. Fabrication outputs are regenerated per
revision and stored under [`manufacturing/`](manufacturing/).

## License

License: TBD. No license file is present until one is chosen.
