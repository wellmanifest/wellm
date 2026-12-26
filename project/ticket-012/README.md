# Ticket 012: Suppress chained traceback on Docker preflight SystemExit B904

- **ID**: ticket-012
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Suppress chained exception context on `raise SystemExit(0 if args.allow_missing else 2)` in `scripts/docker_network_preflight.py:372` (`B904`) by adding `from None`. JSON error output and exit codes are unchanged.

`SESSION_EXECUTION_AUTHORIZATION`: Autonomous continuation (`"kontynuuj"`) performing verified `B904` fix in `wellmanifest/wellm`. Protected publication only.

## Acceptance criteria

- [x] AC-01: `ruff check --select B904 .` passes across the repository with 0 errors (1 -> 0).
- [x] AC-02: `python3 -m pytest -q tests/test_docker_network_preflight.py` and `./project/governance-check.sh --no-cache` / `--actor ci` pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
