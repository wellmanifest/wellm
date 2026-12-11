"""STD-03: operation envelope, typed errors, effects, idempotency and evidence."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from wellmanifest.identity import canonical_bytes
from wellmanifest.models import Envelope, ExecuteRequest
from wellmanifest.operation import (
    IDEMPOTENCY_CONFLICT_CODE,
    RULES,
    idempotency_fingerprint,
    local_fingerprint,
    operation_violations,
    replay_decision,
    semantic_violations,
    typed_error,
)
from wellmanifest.runtime import WellManifestRuntime

ROOT = Path(__file__).resolve().parents[1]
VECTORS = json.loads((ROOT / "tests/fixtures/operation-vectors.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("vector", VECTORS["canonical"], ids=lambda item: item["name"])
def test_canonical_vectors(vector: dict) -> None:
    assert canonical_bytes(vector["input"]).decode("utf-8") == vector["canonical"]
    assert hashlib.sha256(vector["canonical"].encode("utf-8")).hexdigest() == vector["sha256"]


@pytest.mark.parametrize("vector", VECTORS["fingerprints"], ids=lambda item: item["name"])
def test_fingerprint_vectors(vector: dict) -> None:
    assert idempotency_fingerprint(vector["envelope"]) == vector["fingerprint"]


def test_fingerprint_ignores_transport_identity_and_detects_request_changes() -> None:
    fingerprints = [item["fingerprint"] for item in VECTORS["fingerprints"]]
    assert fingerprints[0] == fingerprints[1] == fingerprints[2]
    assert len(set(fingerprints[2:])) == len(fingerprints) - 2


@pytest.mark.parametrize("vector", VECTORS["envelopes"], ids=lambda item: item["name"])
def test_envelope_vectors(vector: dict) -> None:
    violations = operation_violations(vector["envelope"])
    schema_errors = [item["message"] for item in violations if item["code"] == "WM-OP-001"]
    assert (not schema_errors) is vector["schemaValid"], schema_errors
    if not vector["schemaValid"]:
        assert schema_errors[0].startswith(vector["schemaError"]), schema_errors
    assert [item["code"] for item in semantic_violations(vector["envelope"])] == vector["semanticViolations"]


def test_every_rule_has_a_positive_and_negative_vector() -> None:
    covered = {code for vector in VECTORS["envelopes"] for code in vector["semanticViolations"]}
    assert covered == set(RULES) - {"WM-OP-001"}
    assert any(not vector["schemaValid"] for vector in VECTORS["envelopes"])
    valid = [vector for vector in VECTORS["envelopes"] if vector["schemaValid"] and not vector["semanticViolations"]]
    assert {vector["envelope"]["kind"] for vector in valid} >= {"command", "query", "result", "event"}


def test_existing_envelopes_stay_valid() -> None:
    legacy = json.loads((ROOT / "examples/cqrs-es/create-ticket.command.json").read_text(encoding="utf-8"))
    assert operation_violations(legacy) == []
    dumped = Envelope(operation="youtube://channel/video/query/list").model_dump(mode="json")
    assert operation_violations(dumped) == []


def test_envelope_model_carries_operation_members() -> None:
    vector = next(item for item in VECTORS["envelopes"] if item["name"] == "result with evidence")
    model = Envelope.model_validate(vector["envelope"])
    assert model.evidence == vector["envelope"]["evidence"]
    dumped = model.model_dump(mode="json")
    assert dumped["evidence"] == vector["envelope"]["evidence"]
    assert operation_violations(dumped) == []


def test_typed_error_defaults_retryable_from_category() -> None:
    assert typed_error("WM-RUNTIME-504", "timeout", "slow")["retryable"] is True
    assert typed_error("WM-OP-001", "validation", "bad")["retryable"] is False
    assert typed_error("WM-RUNTIME-500", "internal", "x", details={"status": 500})["details"] == {"status": 500}
    with pytest.raises(ValueError):
        typed_error("WM-X-1", "fatal", "x")


def test_replay_decision() -> None:
    envelope = VECTORS["fingerprints"][0]["envelope"]
    stored = local_fingerprint(envelope)
    assert replay_decision(stored, copy.deepcopy(envelope) | {"id": "retry"}) == "replay"
    assert replay_decision(stored, copy.deepcopy(envelope) | {"payload": {"domain": "other.org"}}) == "conflict"


def test_local_fingerprint_falls_back_for_values_without_a_portable_form() -> None:
    envelope = {"operation": "x://a/b", "payload": {"n": 1e-7}}
    with pytest.raises(ValueError):
        idempotency_fingerprint(envelope)
    assert local_fingerprint(envelope).startswith("local:sha256:")
    assert local_fingerprint(envelope) != local_fingerprint({"operation": "x://a/b", "payload": {"n": 2e-7}})


def test_runtime_replays_same_request_and_refuses_a_reused_key() -> None:
    runtime = WellManifestRuntime()
    request = ExecuteRequest(uri="youtube://channel/video/query/list", payload={"channel": "ours"},
                             contract_ref="contract:dev", run_id="std03:key-1")
    first = runtime.execute_uri(request)
    count = runtime.events.count()
    assert first.ok and runtime.execute_uri(request.model_copy(deep=True)) == first
    conflict = runtime.execute_uri(request.model_copy(update={"payload": {"channel": "theirs"}}))
    assert not conflict.ok
    assert conflict.diagnostics[0].code == IDEMPOTENCY_CONFLICT_CODE
    assert conflict.diagnostics[0].details["category"] == "idempotency_conflict"
    assert runtime.events.count() == count, "a reused key must never execute again"
