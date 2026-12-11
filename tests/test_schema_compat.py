"""STD-01: pinned schema inventory, compatibility fixtures and executable rules."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml

from wellmanifest.schema_compat import (
    breaking_changes,
    check_against_revision,
    load_registry,
    local_registry,
    main,
    schema_documents,
    validator_for,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = json.loads((ROOT / "tests/fixtures/schema-compat.json").read_text(encoding="utf-8"))["fixtures"]
DOCUMENTS = schema_documents(ROOT)
REGISTRY = local_registry(DOCUMENTS)


def _load(path: str):
    text = (ROOT / path).read_text(encoding="utf-8")
    return yaml.safe_load(text) if path.endswith((".yaml", ".yml")) else json.loads(text)


def _fixture_documents(schema_path: str) -> list[tuple[str, object]]:
    entry = FIXTURES[schema_path]
    documents = [(path, _load(path)) for path in entry.get("consumerArtifacts", [])]
    documents += [(f"inline[{index}]", value) for index, value in enumerate(entry.get("documents", []))]
    return documents


def test_version_registry_is_the_complete_schema_inventory() -> None:
    registered = {entry["path"]: entry for entry in load_registry(ROOT)["schemas"]}
    on_disk = {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "schemas").glob("*.json")
        if json.loads(path.read_text(encoding="utf-8")).get("$schema") == "https://json-schema.org/draft/2020-12/schema"
    }
    assert set(registered) == on_disk
    for path, entry in registered.items():
        digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        assert entry["sha256"] == f"sha256:{digest}", path
        assert entry["compatibility"] in {"exact-major", "exact-hash"}, path


def test_every_registered_schema_has_a_compatibility_fixture() -> None:
    assert set(FIXTURES) == set(DOCUMENTS)
    for path in DOCUMENTS:
        assert _fixture_documents(path), path


@pytest.mark.parametrize("schema_path", sorted(DOCUMENTS))
def test_fixtures_validate_offline(schema_path: str) -> None:
    validator = validator_for(schema_path, DOCUMENTS, REGISTRY)
    for source, document in _fixture_documents(schema_path):
        errors = [error.message for error in validator.iter_errors(document)]
        assert errors == [], f"{schema_path} rejects {source}: {errors[:3]}"


@pytest.mark.parametrize("schema_path", sorted(DOCUMENTS))
def test_negative_mutations_are_rejected(schema_path: str) -> None:
    validator = validator_for(schema_path, DOCUMENTS, REGISTRY)
    required = DOCUMENTS[schema_path].get("required", [])
    for source, document in _fixture_documents(schema_path):
        assert not validator.is_valid([document]), f"{schema_path} accepts a wrapped {source}"
        for key in required:
            mutated = copy.deepcopy(document)
            mutated.pop(key)
            assert not validator.is_valid(mutated), f"{schema_path} accepts {source} without {key!r}"


def test_packaged_schema_copies_match_the_source_schemas() -> None:
    resources = ROOT / "src/wellmanifest/resources"
    copies = sorted(resources.glob("*.schema.json"))
    assert copies
    for packaged in copies:
        source = ROOT / "schemas" / packaged.name
        assert source.is_file(), packaged.name
        assert packaged.read_bytes() == source.read_bytes(), packaged.name


def test_cross_schema_references_resolve_without_network() -> None:
    names = {Path(path).name for path in DOCUMENTS}
    for path, document in DOCUMENTS.items():
        text = json.dumps(document)
        for reference in {part.split('"')[0] for part in text.split('"$ref": "')[1:]}:
            target = reference.split("#", 1)[0]
            if target:
                assert Path(target).name in names, f"{path} references unregistered {reference}"


BASE = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://wellmanifest.org/schemas/example.schema.json",
    "type": "object",
    "required": ["schema"],
    "properties": {
        "schema": {"const": "wellm.example/v1"},
        "mode": {"enum": ["a", "b"]},
        "count": {"type": "integer", "maximum": 10},
        "tags": {"type": "array", "items": {"type": "string"}},
    },
    "additionalProperties": True,
    "$defs": {"item": {"type": "string"}},
}


def _changed(**edits) -> dict:
    schema = copy.deepcopy(BASE)
    for dotted, value in edits.items():
        node = schema
        parts = dotted.split("__")
        for part in parts[:-1]:
            node = node[part]
        if value is None:
            node.pop(parts[-1])
        else:
            node[parts[-1]] = value
    return schema


@pytest.mark.parametrize("candidate", [
    copy.deepcopy(BASE),
    _changed(properties__extra={"type": "string"}),
    _changed(properties__mode__enum=["a", "b", "c"]),
    _changed(properties__count__maximum=20),
    _changed(properties__count__type=["integer", "string"]),
    _changed(**{"$defs__other": {"type": "integer"}}),
])
def test_additive_changes_are_compatible(candidate: dict) -> None:
    assert breaking_changes(BASE, candidate) == []


@pytest.mark.parametrize(("candidate", "expected"), [
    (_changed(required=["schema", "mode"]), "newly required"),
    (_changed(properties__mode__enum=["a"]), "enum values removed"),
    (_changed(properties__count__type="string"), "type narrowed"),
    (_changed(properties__count__maximum=5), "maximum lowered"),
    (_changed(additionalProperties=False), "additionalProperties closed"),
    (_changed(**{"$defs__item": None}), "definition removed"),
    (_changed(**{"$id": "https://wellmanifest.org/schemas/other.schema.json"}), "$id changed"),
    (_changed(properties__schema__const="wellm.example/v2"), "const changed"),
    (_changed(properties__tags__items={"type": "string", "minLength": 2}), "minLength raised"),
])
def test_narrowing_changes_are_breaking(candidate: dict, expected: str) -> None:
    findings = breaking_changes(BASE, candidate)
    assert any(expected in finding for finding in findings), findings


def _git(root: Path, *args: str) -> str:
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    return subprocess.run(["git", *args], cwd=root, env=environment, check=True,
                          capture_output=True, text=True).stdout.strip()


def _repository(tmp_path: Path, schema: dict, compatibility: str = "exact-major",
                contract: str = "wellm.example/v1", version: str = "v1") -> Path:
    root = tmp_path / "repository"
    (root / "schemas").mkdir(parents=True)
    (root / "config").mkdir()
    _git(root, "init", "--quiet", "--initial-branch=main")
    _git(root, "config", "user.name", "fixture")
    _git(root, "config", "user.email", "fixture@example.invalid")
    _write(root, schema, compatibility, contract, version, "1.0.0")
    _git(root, "add", ".")
    _git(root, "commit", "--quiet", "-m", "base")
    return root


def _write(root: Path, schema: dict, compatibility: str, contract: str, version: str, package: str) -> None:
    path = root / "schemas/example.schema.json"
    path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    registry = {"schemas": [{
        "path": "schemas/example.schema.json", "id": schema["$id"], "contract": contract, "version": version,
        "compatibility": compatibility, "dialect": "json-schema@2020-12", "sha256": f"sha256:{digest}",
    }]}
    (root / "config/version-registry.json").write_text(json.dumps(registry), encoding="utf-8")
    (root / "VERSION").write_text(package + "\n", encoding="utf-8")


def test_revision_check_accepts_additive_and_rejects_breaking_changes(tmp_path: Path) -> None:
    root = _repository(tmp_path, BASE)
    base = _git(root, "rev-parse", "HEAD")
    _write(root, _changed(properties__extra={"type": "string"}), "exact-major", "wellm.example/v1", "v1", "1.0.0")
    assert check_against_revision(root, base) == []
    _write(root, _changed(required=["schema", "mode"]), "exact-major", "wellm.example/v1", "v1", "1.0.0")
    assert any("newly required" in finding for finding in check_against_revision(root, base))


def test_revision_check_treats_a_new_major_as_a_new_contract(tmp_path: Path) -> None:
    root = _repository(tmp_path, BASE)
    base = _git(root, "rev-parse", "HEAD")
    _write(root, _changed(required=["schema", "mode"]), "exact-major", "wellm.example/v2", "v2", "1.0.0")
    assert check_against_revision(root, base) == []


def test_exact_hash_schema_change_requires_a_package_version(tmp_path: Path) -> None:
    root = _repository(tmp_path, BASE, compatibility="exact-hash", contract="example", version="1.0.0")
    base = _git(root, "rev-parse", "HEAD")
    _write(root, _changed(properties__extra={"type": "string"}), "exact-hash", "example", "1.0.0", "1.0.0")
    assert any("without a package version change" in finding for finding in check_against_revision(root, base))
    _write(root, _changed(properties__extra={"type": "string"}), "exact-hash", "example", "1.0.0", "1.0.1")
    assert check_against_revision(root, base) == []


def test_removing_a_registered_schema_is_breaking(tmp_path: Path) -> None:
    root = _repository(tmp_path, BASE)
    base = _git(root, "rev-parse", "HEAD")
    (root / "config/version-registry.json").write_text(json.dumps({"schemas": []}), encoding="utf-8")
    assert check_against_revision(root, base) == ["schemas/example.schema.json: registered schema removed"]


def _target_base() -> str | None:
    explicit = os.environ.get("WELLMANIFEST_BASE_SHA", "").strip()
    if explicit:
        return explicit
    for candidate in ("origin/main", "main"):
        result = subprocess.run(["git", "merge-base", "HEAD", candidate], cwd=ROOT,
                                capture_output=True, text=True, check=False)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    return None


def test_checkout_has_no_breaking_schema_change_against_its_base() -> None:
    base = _target_base()
    if base is None:
        pytest.skip("no target base is resolvable in this checkout; the governance workflow checks the PR range")
    assert check_against_revision(ROOT, base) == []


def test_cli_blocks_when_the_base_has_no_pinned_inventory(tmp_path: Path, capsys) -> None:
    root = _repository(tmp_path, BASE)
    (root / "README").write_text("x", encoding="utf-8")
    _git(root, "rm", "--quiet", "config/version-registry.json")
    _git(root, "add", ".")
    _git(root, "commit", "--quiet", "-m", "drop registry")
    (root / "config").mkdir(exist_ok=True)
    _write(root, BASE, "exact-major", "wellm.example/v1", "v1", "1.0.0")
    assert main(["--root", str(root), "--base", "HEAD"]) == 2
    assert "WM-SCHEMA-COMPAT-002" in capsys.readouterr().err
    assert main(["--root", str(root), "--base", "HEAD~1"]) == 0
