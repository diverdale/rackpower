# ADR 0001: Record architecture decisions

- Status: Accepted
- Date: TBD
- Deciders: Dale Wright (`diverdale`)

## Context

RackPower spans hardware, firmware, software, mechanical design, and
manufacturing. Decisions that affect more than one of those areas need a durable
record so later work can see what was chosen and why.

## Decision

Architecture decisions are recorded as Architecture Decision Records (ADRs) in
`docs/decisions/`.

- New ADRs use [`0000-adr-template.md`](0000-adr-template.md).
- File names use `NNNN-short-title.md` with a four-digit number.
- Status is one of: Proposed, Accepted, Deprecated, or Superseded by ADR NNNN.
- Unknowns are marked TBD. Specs and claims are not invented in an ADR.

## Consequences

- Readers can find agreed decisions without reconstructing them from commits.
- Superseded decisions remain in the tree with an updated status.
- Sprint notes and `STATUS.md` may point to ADRs; they do not replace them.
