# Ticket 013: Add docs/README.md index for wellmanifest/wellm

- **ID**: ticket-013
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-27

## Goal and scope

Add `docs/README.md` indexing all 28 existing `docs/*.md` documents to satisfy `wellmanifest/docs` (`GOV-DOCS-INDEX-MISSING`).

## Acceptance criteria

- [x] AC-01: `docs/README.md` clears `GOV-DOCS-INDEX-MISSING` in `wellman check`.
- [x] AC-02: `./project/governance-check.sh --base origin/main --no-cache` exits 0.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
