# Ticket 001: Adopt native governance new-project 0.20.174

- **ID**: ticket-001
- **Owner**: agent:claude-code
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-09

## Goal and scope

Install native `wellmanifest/new-project` governance 0.20.174 (89569daf34fdbc75be01804d5a48cb0fc87a70a6) through the published adopter in fresh-bootstrap mode, replacing the untracked two-key Wellman registration. Without native allocation no ticket in this repository can be delivered (planfile backlog STD-01..STD-03, group `uripot-ecosystem-refactor-20261209`). Product code, `dist/` and the tracked `.governance/delivery-events.jsonl` are untouched. Operator-approved in session 2026-12-09.

## Acceptance criteria

- [x] AC-01: Managed files are byte-identical to the published adopter output recorded in the bootstrap receipt (`create_adoption_lock.py --bootstrap-native-adoption` at the pinned revision).
- [x] AC-02: `./project/new-ticket.sh` allocates natively (this ticket is the first allocation) and `./project/governance-check.sh` passes.
- [ ] AC-03: After merge, `wellman check` reports no GOV-* adoption errors (pre-existing PYTHON-DIST errors are tracked separately).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 68/100 |
| Complexity | L |
| Estimated effort | 118 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
