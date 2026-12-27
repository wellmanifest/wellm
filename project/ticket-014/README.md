# Ticket 014: Add canonical .governance/poa.json for wellmanifest/wellm

- **ID**: ticket-014
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-27

## Goal and scope

Add canonical `.governance/poa.json` (`poa.process/v1`) to satisfy `wellmanifest/poa` (`GOV-POA-MISSING`).

## Acceptance criteria

- [x] AC-01: `.governance/poa.json` clears `GOV-POA-MISSING` in `wellman check`.
- [x] AC-02: `./project/governance-check.sh --base origin/main --no-cache` exits 0.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
