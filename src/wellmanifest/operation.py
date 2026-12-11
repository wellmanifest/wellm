"""Operation envelope rules: typed errors, effects, idempotency and evidence (STD-03).

The operation envelope is the existing ``wellmanifest.protocol/v1`` envelope
(``schemas/envelope.schema.json``). STD-03 adds three optional members and
the rules that bind them:

``effects``
    ``{"class": none|read|write|external|irreversible, "targets": [URI]}``.
    A mutating class (write, external, irreversible) requires a ``command``
    with an ``idempotency_key``. A ``query`` may only be ``none`` or ``read``.
``error``
    A typed error ``{code, category, retryable, message, details?}``. It is
    allowed only on ``result`` and ``diagnostic`` envelopes. A ``result`` that
    carries an error has a ``null`` payload. Categories that cannot succeed on
    retry must not be marked retryable.
``evidence``
    References ``{role, uri, digest, media_type?}``. ``uri`` is a concrete
    URI in an existing profile (``urtlog://``, ``https://``, a URI process
    address), and ``digest`` pins the referenced bytes.

The idempotency fingerprint is a ``wellm-canonical-json/v1`` digest (see
``schemas/IDENTITY.md``) over what the request asks for, not over its
transport identity. Reusing a key with a different fingerprint is an
``idempotency_conflict`` and must never repeat the mutation.

``tests/fixtures/operation-vectors.json`` holds the cross-language golden
vectors. ``packages/js`` reproduces the same fingerprints and violation codes.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from .governance import semantic_sha256
from .identity import tagged_digest

EFFECT_CLASSES = ("none", "read", "write", "external", "irreversible")
MUTATING_EFFECTS = frozenset({"write", "external", "irreversible"})
ERROR_CATEGORIES = (
    "validation", "authorization", "not_found", "conflict", "idempotency_conflict",
    "unsupported", "unavailable", "timeout", "internal",
)
NON_RETRYABLE_CATEGORIES = frozenset({"validation", "authorization", "idempotency_conflict", "unsupported"})
EVIDENCE_ROLES = ("input", "output", "log", "receipt", "attestation")
FINGERPRINT_FIELDS = ("operation", "contract_ref", "schema_ref", "payload", "effects")
IDEMPOTENCY_CONFLICT_CODE = "WM-IDEMPOTENCY-409"

RULES = {
    "WM-OP-001": "envelope does not match schemas/envelope.schema.json",
    "WM-OP-003": "a mutating effect requires a command with an idempotency_key",
    "WM-OP-004": "a query may only declare effects none or read",
    "WM-OP-005": "error is allowed only on result and diagnostic envelopes",
    "WM-OP-006": "a result carrying an error must have a null payload",
    "WM-OP-007": "this error category is never retryable",
    "WM-OP-008": "evidence references the same URI more than once",
}


def idempotency_fingerprint(envelope: Mapping[str, Any]) -> str:
    """Digest of what an operation asks for, independent of id, timestamp and transport.

    Raises ``IdentityError`` when the request holds a value without an
    interoperable canonical form (see ``schemas/IDENTITY.md``).
    """
    return tagged_digest("operation-request", {field: envelope.get(field) for field in FINGERPRINT_FIELDS})


def local_fingerprint(envelope: Mapping[str, Any]) -> str:
    """In-process fingerprint: the portable one when it exists, a Python-only digest otherwise."""
    try:
        return idempotency_fingerprint(envelope)
    except ValueError:
        return "local:" + semantic_sha256(
            json.loads(json.dumps({field: envelope.get(field) for field in FINGERPRINT_FIELDS}, default=str))
        )


def semantic_violations(envelope: Mapping[str, Any]) -> list[dict[str, str]]:
    """Rules beyond the JSON Schema, shared with the JS SDK. Sorted by code."""
    found: dict[str, str] = {}
    kind = envelope.get("kind")
    effects = envelope.get("effects") if isinstance(envelope.get("effects"), Mapping) else None
    effect_class = effects.get("class") if effects else None
    if effect_class in MUTATING_EFFECTS and (kind != "command" or not envelope.get("idempotency_key")):
        found["WM-OP-003"] = f"effects.class {effect_class!r} on {kind!r} without an idempotency_key"
    if kind == "query" and effect_class not in (None, "none", "read"):
        found["WM-OP-004"] = f"query declares effects.class {effect_class!r}"
    error = envelope.get("error") if isinstance(envelope.get("error"), Mapping) else None
    if error is not None:
        if kind not in ("result", "diagnostic"):
            found["WM-OP-005"] = f"error on a {kind!r} envelope"
        if kind == "result" and envelope.get("payload") is not None:
            found["WM-OP-006"] = "result carries both an error and a payload"
        if error.get("retryable") is True and error.get("category") in NON_RETRYABLE_CATEGORIES:
            found["WM-OP-007"] = f"category {error.get('category')!r} marked retryable"
    evidence = envelope.get("evidence")
    if isinstance(evidence, list):
        uris = [item.get("uri") for item in evidence if isinstance(item, Mapping)]
        if len(uris) != len(set(uris)):
            found["WM-OP-008"] = "duplicate evidence URI"
    return [{"code": code, "message": message} for code, message in sorted(found.items())]


def operation_violations(envelope: Mapping[str, Any]) -> list[dict[str, str]]:
    """Schema validation plus the semantic rules. An empty list means the envelope is valid."""
    from .schema_compat import schema_documents, validator_for

    documents = schema_documents(_project_root())
    validator = validator_for("schemas/envelope.schema.json", documents)
    errors = sorted(validator.iter_errors(dict(envelope)), key=lambda error: list(error.absolute_path))
    found = []
    if errors:
        first = errors[0]
        location = "/".join(str(part) for part in first.absolute_path) or "$"
        found.append({"code": "WM-OP-001", "message": f"{location}: {first.message}"})
    return found + semantic_violations(envelope)


def replay_decision(stored_fingerprint: str, envelope: Mapping[str, Any]) -> str:
    """``replay`` when a reused key asks for the same thing, otherwise ``conflict``."""
    return "replay" if local_fingerprint(envelope) == stored_fingerprint else "conflict"


def typed_error(code: str, category: str, message: str, *, retryable: bool | None = None,
                details: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Build a typed error member; retryable defaults from the category."""
    if category not in ERROR_CATEGORIES:
        raise ValueError(f"unknown error category {category!r}")
    error: dict[str, Any] = {
        "code": code,
        "category": category,
        "retryable": category in ("unavailable", "timeout") if retryable is None else retryable,
        "message": message,
    }
    if details:
        error["details"] = dict(details)
    return error


def _project_root():
    from pathlib import Path

    here = Path(__file__).resolve()
    for candidate in here.parents:
        if (candidate / "config/version-registry.json").is_file() and (candidate / "schemas").is_dir():
            return candidate
    raise FileNotFoundError("operation_violations needs the wellm source tree with schemas/")
