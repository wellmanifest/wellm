# Ticket 010: Add deployment-readiness DOQL profile and JSON/YAML parity tests (WM-01, WM-02)

- **ID**: ticket-010
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-24

## Goal and scope

Scope-Ecosystem tasks `wellmanifest/wellm/wm-01` (S0, P1, seq 041) and
`wellmanifest/wellm/wm-02` (S0, P2, seq 042):

- `WM-01`: add a synthetic, read-only DOQL deployment-readiness situation
  profile (`examples/deployment-readiness/deployment-readiness.profile.{json,yaml}`)
  counting confirmed integrations, missing evidence, blocked items, and unknown
  items while strictly separating `blocked`, `unknown`, and `ready`.
- `WM-02`: add tests verifying JSON/YAML parity for both the profile and
  snapshots, non-mutation of inputs, and blocking false-ready claims
  (`claimed_status: "ready"` without confirmed evidence, `uncertain: true`, or
  empty snapshot).

`SESSION_EXECUTION_AUTHORIZATION`: user requested implementing the next
`Scope-Ecosystem-2026-12-24-r5.2/github.com/wellmanifest` tasks on 2026-12-24.

## Acceptance criteria

- [x] AC-01: JSON and YAML profile representations load to identical dicts with `read_only: true` and `automatic_mutation_allowed: false`.
- [x] AC-02: Metrics accurately count `integration_count`, `confirmed_count`, `missing_evidence_count`, `blocked_count`, `unknown_count`, and `readiness_ratio`, separating `blocked` / `unknown` / `ready` without mutating inputs.
- [x] AC-03: Self-declared `ready` with missing or uncertain evidence, and empty snapshots, never evaluate to `ready`.
- [x] AC-04: Snapshot JSON/YAML round-trip produces identical `evaluate_situation_profile()` output.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | M |
| Estimated effort | 59 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
