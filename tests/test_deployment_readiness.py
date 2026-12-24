"""Tests for synthetic DOQL deployment-readiness profile and JSON/YAML parity (WM-01, WM-02)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import yaml

from wellmanifest.situation import evaluate_situation_profile

ROOT = Path(__file__).resolve().parents[1]
PROFILE_DIR = ROOT / "examples" / "deployment-readiness"


def _load_profiles() -> tuple[dict, dict]:
    as_json = json.loads((PROFILE_DIR / "deployment-readiness.profile.json").read_text(encoding="utf-8"))
    as_yaml = yaml.safe_load((PROFILE_DIR / "deployment-readiness.profile.yaml").read_text(encoding="utf-8"))
    return as_json, as_yaml


def test_json_and_yaml_profiles_are_equivalent_and_read_only() -> None:
    as_json, as_yaml = _load_profiles()
    assert as_json == as_yaml
    assert as_json["policy"]["read_only"] is True
    assert as_json["policy"]["automatic_mutation_allowed"] is False


def test_ready_snapshot_counts_confirmed_integrations_without_mutating_input() -> None:
    profile, yaml_profile = _load_profiles()
    snapshot = {
        "integration_rows": [
            {"id": "uribus", "claimed_status": "ready", "evidence_confirmed": True, "blocked": False, "uncertain": False},
            {"id": "urtlog", "claimed_status": "ready", "evidence_confirmed": True, "blocked": False, "uncertain": False},
        ]
    }
    before = copy.deepcopy(snapshot)
    result = evaluate_situation_profile(profile, snapshot)
    assert snapshot == before
    assert result == evaluate_situation_profile(yaml_profile, snapshot)
    assert result["metrics"] == {
        "integration_count": 2,
        "confirmed_count": 2,
        "missing_evidence_count": 0,
        "blocked_count": 0,
        "unknown_count": 0,
        "readiness_ratio": 1.0,
    }
    assert result["assessments"]["deployment_readiness"] == "ready"
    assert [c["id"] for c in result["decision_candidates"]] == ["propose_deployment_review"]
    assert "objects" not in result


def test_blocked_and_unknown_snapshots_separate_states() -> None:
    profile, yaml_profile = _load_profiles()
    blocked_snap = {
        "integration_rows": [
            {"id": "uribus", "claimed_status": "ready", "evidence_confirmed": True, "blocked": False, "uncertain": False},
            {"id": "pay-host", "claimed_status": "blocked", "evidence_confirmed": False, "blocked": True, "uncertain": False},
        ]
    }
    blocked_res = evaluate_situation_profile(profile, blocked_snap)
    assert blocked_res == evaluate_situation_profile(yaml_profile, blocked_snap)
    assert blocked_res["metrics"]["blocked_count"] == 1
    assert blocked_res["metrics"]["missing_evidence_count"] == 1
    assert blocked_res["assessments"]["deployment_readiness"] == "blocked"
    assert [c["id"] for c in blocked_res["decision_candidates"]] == ["collect_missing_evidence"]

    unknown_snap = {
        "integration_rows": [
            {"id": "uribus", "claimed_status": "ready", "evidence_confirmed": True, "blocked": False, "uncertain": False},
            {"id": "mqtt", "claimed_status": "unknown", "evidence_confirmed": None, "blocked": False, "uncertain": True},
        ]
    }
    unknown_res = evaluate_situation_profile(profile, unknown_snap)
    assert unknown_res == evaluate_situation_profile(yaml_profile, unknown_snap)
    assert unknown_res["metrics"]["unknown_count"] == 1
    assert unknown_res["assessments"]["deployment_readiness"] == "unknown"


def test_false_ready_status_and_uncertain_data_never_pass_gate() -> None:
    profile, yaml_profile = _load_profiles()
    # Self-declared ready without confirmed evidence must stay unknown.
    unconfirmed = {
        "integration_rows": [
            {"id": "svc-a", "claimed_status": "ready", "evidence_confirmed": False, "blocked": False, "uncertain": False}
        ]
    }
    res_unconf = evaluate_situation_profile(profile, unconfirmed)
    assert res_unconf == evaluate_situation_profile(yaml_profile, unconfirmed)
    assert res_unconf["metrics"]["confirmed_count"] == 0
    assert res_unconf["metrics"]["missing_evidence_count"] == 1
    assert res_unconf["assessments"]["deployment_readiness"] == "unknown"

    # Confirmed flag combined with uncertain=True must also stay unknown (no false-ready).
    uncertain = {
        "integration_rows": [
            {"id": "svc-b", "claimed_status": "ready", "evidence_confirmed": True, "blocked": False, "uncertain": True}
        ]
    }
    res_uncert = evaluate_situation_profile(profile, uncertain)
    assert res_uncert["metrics"]["confirmed_count"] == 0
    assert res_uncert["metrics"]["unknown_count"] == 1
    assert res_uncert["assessments"]["deployment_readiness"] == "unknown"

    # Empty snapshot cannot pass as ready.
    empty = evaluate_situation_profile(profile, {"integration_rows": []})
    assert empty["assessments"]["deployment_readiness"] == "unknown"


def test_snapshot_json_yaml_roundtrip_parity() -> None:
    profile, _ = _load_profiles()
    snapshot_json = json.dumps(
        {
            "integration_rows": [
                {"id": "a", "claimed_status": "ready", "evidence_confirmed": True, "blocked": False, "uncertain": False},
                {"id": "b", "claimed_status": "ready", "evidence_confirmed": False, "blocked": False, "uncertain": True},
            ]
        }
    )
    from_json = json.loads(snapshot_json)
    from_yaml = yaml.safe_load(yaml.safe_dump(from_json, sort_keys=True))
    assert evaluate_situation_profile(profile, from_json) == evaluate_situation_profile(profile, from_yaml)
