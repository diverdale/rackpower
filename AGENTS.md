# Agent and contributor conventions

These conventions apply to AI coding agents and human contributors working in
this repository.

## Folder ownership

| Path | Belongs here |
| --- | --- |
| `hardware/training/` | Training and qualification boards |
| `hardware/rackpower/` | Production appliance hardware |
| `firmware/` | Device firmware |
| `software/` | Host applications, tools, and related software |
| `mechanical/` | Enclosures, fixtures, and 10-inch rack mounting |
| `manufacturing/` | Fab and assembly outputs, BOMs, vendor notes |
| `tests/` | Test plans, procedures, and results |
| `docs/architecture/` | System architecture |
| `docs/decisions/` | ADRs |
| `docs/sprints/` | Sprint notes |

Keep production appliance design in `hardware/rackpower/`. Keep practice and
qualification boards in `hardware/training/`.

## Naming

Hardware projects use a designation and revision, for example:

- `RP-TRAIN-001 Rev A` — training or qualification board
- `RP-XXXX-NNN Rev A` — later designations as assigned (TBD)

Place a hardware project in a directory named for its designation, for example
`hardware/training/RP-TRAIN-001/`.

ADR files use `NNNN-short-title.md` with a four-digit number.
Sprint notes use `sprint-NNN.md`.

## KiCad

- Keep KiCad project files editable in git (schematic, PCB, project, libraries
  as used by the project).
- Do not commit KiCad backups, local project settings, or autosave files.
- Regenerate fabrication outputs for each revision. Do not treat generated
  gerbers or drill files as the source of truth.
- Store released fab and assembly outputs under `manufacturing/`, grouped by
  project designation and revision.

## Secrets

Do not commit secrets, credentials, tokens, private keys, or personal data.
Use placeholders or local untracked files for anything sensitive.

## Commits and pull requests

- Keep commits scoped to one change.
- Write commit messages that state what changed and why.
- Open a pull request for review. Use the pull request template.
- Link the related issue.
- For hardware changes, confirm ERC and DRC are clean before requesting review.
- Do not merge without review unless the owner directs otherwise.

## Status

Update [`STATUS.md`](STATUS.md) when sprint state, board revision state, or
blockers change. Sprint notes under `docs/sprints/` describe objectives;
`STATUS.md` describes current progress.
