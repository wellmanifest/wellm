"""STD-02: separated portable, implementation, package and host binding digests."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from wellmanifest.governance import semantic_sha256
from wellmanifest.identity import (
    IdentityError,
    binding_digest,
    canonical_bytes,
    contract_identity,
    implementation_digest,
    main,
    portable_digest,
    portable_violations,
    schema_portable_digest,
    tagged_digest,
)

ROOT = Path(__file__).resolve().parents[1]
VECTORS = json.loads((ROOT / "tests/fixtures/identity-vectors.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((ROOT / "schemas/contract-identity.schema.json").read_text(encoding="utf-8"))
CONTRACT = json.loads((ROOT / "examples/uri-process/contract.aql.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("vector", VECTORS["canonical"], ids=lambda item: item["name"])
def test_canonical_golden_vectors(vector: dict) -> None:
    assert canonical_bytes(vector["input"]).decode("utf-8") == vector["canonical"]
    assert hashlib.sha256(vector["canonical"].encode("utf-8")).hexdigest() == vector["sha256"]


@pytest.mark.parametrize("vector", VECTORS["refused"], ids=lambda item: item["name"])
def test_canonical_refuses_non_interoperable_values(vector: dict) -> None:
    with pytest.raises(ValueError):
        canonical_bytes(vector["input"])


@pytest.mark.parametrize("vector", VECTORS["tagged"], ids=lambda item: item["name"])
def test_tagged_digest_vectors(vector: dict) -> None:
    assert tagged_digest(vector["kind"], vector["input"]) == vector["digest"]
    assert canonical_bytes({"canonicalization": VECTORS["canonicalization"], "kind": vector["kind"],
                            "value": vector["input"]}).decode("utf-8") == vector["canonical"]


def test_domain_tags_separate_digest_kinds() -> None:
    value = {"schema": "wellmanifest.contract/v1", "id": "contract:x"}
    assert tagged_digest("portable-contract", value) != tagged_digest("implementation", value)
    assert tagged_digest("portable-contract", value) != semantic_sha256(value)


def _source_tree(root: Path, *, crlf: bool) -> Path:
    root.mkdir(parents=True)
    newline = "\r\n" if crlf else "\n"
    (root / "pkg").mkdir()
    (root / "pkg/handler.py").write_bytes(f"def handle(x):{newline}    return x{newline}".encode())
    (root / "pkg/model.bin").write_bytes(b"\x00\x01\r\n\x02")
    (root / "contract.json").write_text(json.dumps(CONTRACT), encoding="utf-8")
    return root


def test_same_source_on_two_hosts_has_same_portable_identity_and_different_binding(tmp_path: Path) -> None:
    linux = _source_tree(tmp_path / "home/alice/src/capability", crlf=False)
    windows = _source_tree(tmp_path / "srv/builds/x/checkout", crlf=True)
    lock = {"requires": {"jsonschema": "4.23.0"}}
    first = contract_identity(json.loads((linux / "contract.json").read_text()), linux, ["pkg/**/*"],
                              name="capability", version="1.0.0", dependency_lock=lock,
                              binding={"host": "linux-a", "root": str(linux), "runtime": "runtime:backend-python@1"})
    second = contract_identity(json.loads((windows / "contract.json").read_text()), windows, ["pkg/**/*"],
                               name="capability", version="1.0.0", dependency_lock=lock,
                               binding={"host": "win-b", "root": "C:\\builds\\x", "runtime": "runtime:backend-python@1"})
    for kind in ("portable", "implementation", "package"):
        assert first["digests"][kind] == second["digests"][kind], kind
    assert first["digests"]["binding"] != second["digests"]["binding"]
    validator = Draft202012Validator(SCHEMA)
    assert list(validator.iter_errors(first)) == []
    assert list(validator.iter_errors(second)) == []


def test_each_layer_changes_only_its_own_and_dependent_digests(tmp_path: Path) -> None:
    root = _source_tree(tmp_path / "a", crlf=False)
    base = contract_identity(CONTRACT, root, ["pkg/*"], name="capability", version="1.0.0")["digests"]
    changed_contract = dict(CONTRACT, status="suspended")
    digests = contract_identity(changed_contract, root, ["pkg/*"], name="capability", version="1.0.0")["digests"]
    assert digests["portable"] != base["portable"] and digests["implementation"] == base["implementation"]
    (root / "pkg/handler.py").write_text("def handle(x):\n    return 2 * x\n", encoding="utf-8")
    digests = contract_identity(CONTRACT, root, ["pkg/*"], name="capability", version="1.0.0")["digests"]
    assert digests["portable"] == base["portable"] and digests["implementation"] != base["implementation"]
    assert digests["package"] != base["package"]
    bumped = contract_identity(CONTRACT, root, ["pkg/*"], name="capability", version="1.0.1")["digests"]
    assert bumped["implementation"] == digests["implementation"] and bumped["package"] != digests["package"]
    assert "binding" not in bumped


def test_binary_files_are_hashed_byte_exact(tmp_path: Path) -> None:
    root = _source_tree(tmp_path / "a", crlf=False)
    before = implementation_digest(root, ["pkg/model.bin"])
    (root / "pkg/model.bin").write_bytes(b"\x00\x01\n\x02")
    assert implementation_digest(root, ["pkg/model.bin"]) != before


@pytest.mark.parametrize("value", [
    "file:///home/alice/contract.json",
    "/home/alice/src/capability",
    "/Users/alice/work",
    "C:\\builds\\x",
    "~/capability",
    "http://localhost:8080/run",
    "http://127.0.0.1/run",
    "http://[::1]:9000/",
])
def test_host_local_values_are_not_portable(value: str) -> None:
    assert portable_violations({"nested": [value]})
    with pytest.raises(IdentityError):
        portable_digest(dict(CONTRACT, endpoint=value))


@pytest.mark.parametrize("value", [
    "youtube://channel/video/query/*", "https://example.org/run", "/run", "contract:youtube-readonly", "pkg/handler.py",
])
def test_portable_values_are_accepted(value: str) -> None:
    assert portable_violations({"value": value}) == []


def test_binding_refuses_secret_values() -> None:
    with pytest.raises(IdentityError, match="secrets"):
        binding_digest("sha256:" + "0" * 64, {"host": "a", "env": {"API_TOKEN": "x"}})
    assert binding_digest("sha256:" + "0" * 64, {"host": "a", "env": ["API_TOKEN_REF"]}).startswith("sha256:")


def test_implementation_scope_is_root_relative(tmp_path: Path) -> None:
    root = _source_tree(tmp_path / "a", crlf=False)
    for pattern in ("../a/pkg/*", str(root / "pkg/*")):
        with pytest.raises(IdentityError):
            implementation_digest(root, [pattern])
    with pytest.raises(IdentityError, match="no files"):
        implementation_digest(root, ["missing/*"])
    try:
        (root / "pkg/link.py").symlink_to(root / "pkg/handler.py")
    except OSError:
        pytest.skip("this host cannot create symbolic links")
    with pytest.raises(IdentityError, match="symbolic"):
        implementation_digest(root, ["pkg/*"])


def test_schema_portable_digest_ignores_the_id_base() -> None:
    schema = json.loads((ROOT / "schemas/diagnostic.schema.json").read_text(encoding="utf-8"))
    moved = dict(schema, **{"$id": "https://wellmanifest.org/schemas/diagnostic.schema.json"})
    assert schema_portable_digest(schema) == schema_portable_digest(moved)
    assert schema_portable_digest(dict(schema, title="changed")) != schema_portable_digest(schema)


def test_cli_writes_a_valid_identity_and_refuses_host_paths(tmp_path: Path, capsys) -> None:
    root = _source_tree(tmp_path / "a", crlf=False)
    binding = tmp_path / "binding.json"
    binding.write_text(json.dumps({"host": "a", "root": str(root)}), encoding="utf-8")
    assert main(["--contract", str(root / "contract.json"), "--root", str(root), "--include", "pkg/*",
                 "--name", "capability", "--version", "1.0.0", "--binding", str(binding)]) == 0
    document = json.loads(capsys.readouterr().out)
    assert list(Draft202012Validator(SCHEMA).iter_errors(document)) == []
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(dict(CONTRACT, source=str(root))), encoding="utf-8")
    assert main(["--contract", str(bad), "--root", str(root), "--include", "pkg/*",
                 "--name", "capability", "--version", "1.0.0"]) == 1
    assert "WM-IDENTITY-001" in capsys.readouterr().err


def test_identity_is_stable_when_the_tree_is_moved(tmp_path: Path) -> None:
    root = _source_tree(tmp_path / "a", crlf=False)
    before = contract_identity(CONTRACT, root, ["pkg/*"], name="capability", version="1.0.0")
    moved = tmp_path / "elsewhere/b"
    moved.parent.mkdir()
    shutil.move(str(root), moved)
    assert contract_identity(CONTRACT, moved, ["pkg/*"], name="capability", version="1.0.0") == before
