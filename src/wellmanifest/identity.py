"""Separated contract identity digests (STD-02).

One installed capability has four identities:

``portable``
    The contract a client depends on. Canonical JSON of the contract document
    only. It must not contain host-local values (absolute paths, ``file:``
    URIs, loopback endpoints), so the same source yields the same digest on
    every host.
``implementation``
    The source files that realise the contract, as root-relative POSIX paths
    with content digests. Text files are hashed with LF line endings, so a CRLF
    checkout of the same commit has the same identity.
``package``
    The released unit: name, version, the portable and implementation digests
    and the dependency lock digest.
``binding``
    One host's installation of a package: host, root path, runtime, endpoints.
    It differs per host by design and never carries secret values.

All digests use the ``wellm-canonical-json/v1`` serialization (see
``schemas/IDENTITY.md``) with a domain tag, so a digest of one kind cannot be
replayed as another. ``wellmanifest.governance.semantic_sha256`` stays
unchanged for existing artifact metadata.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path, PurePosixPath
from typing import Any

from .governance import normalize_json_value

CANONICAL_PROFILE = "wellm-canonical-json/v1"
IDENTITY_SCHEMA = "wellm.contract-identity/v1"
MAX_SAFE_INTEGER = 2**53 - 1

_HOST_PATH = re.compile(
    r"^(?:~[/\\]|[A-Za-z]:[\\/]|\\\\|/(?:home|Users|root|tmp|var|opt|srv|mnt|media|private|etc|usr|run/user)/)"
)
_LOOPBACK = re.compile(r"://(?:localhost|127(?:\.\d{1,3}){3}|0\.0\.0\.0|\[::1?\])(?:[:/]|$)", re.IGNORECASE)
_SECRET_KEY = re.compile(r"(?:secret|token|password|passwd|credential|private[_-]?key|api[_-]?key)", re.IGNORECASE)


class IdentityError(ValueError):
    """A document cannot carry the requested identity."""


def _check_canonical_numbers(value: Any, path: str = "$") -> None:
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return
    if isinstance(value, int):
        if abs(value) > MAX_SAFE_INTEGER:
            raise IdentityError(f"{path}: integer outside the interoperable range ±(2^53-1)")
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise IdentityError(f"{path}: non-finite number")
        if value != 0 and not value.is_integer() and not (1e-4 <= abs(value) < 1e16):
            raise IdentityError(f"{path}: number {value!r} needs an exponent; encode it as a string")
        if value.is_integer() and abs(value) > MAX_SAFE_INTEGER:
            raise IdentityError(f"{path}: integer outside the interoperable range ±(2^53-1)")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _check_canonical_numbers(item, f"{path}/{index}")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _check_canonical_numbers(item, f"{path}/{key}")


def canonical_bytes(value: Any) -> bytes:
    """Serialize ``value`` as ``wellm-canonical-json/v1``.

    UTF-8, NFC-normalized strings and keys, keys sorted by Unicode code point,
    no insignificant whitespace, integral floats written as integers, ``-0``
    as ``0``. Numbers are limited to the range every JSON implementation
    reads and prints identically.
    """
    normalized = normalize_json_value(value)
    _check_canonical_numbers(normalized)
    return json.dumps(normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode(
        "utf-8"
    )


def tagged_digest(kind: str, value: Any) -> str:
    """Digest ``value`` under a domain tag so digests of different kinds never collide."""
    envelope = {"canonicalization": CANONICAL_PROFILE, "kind": kind, "value": value}
    return "sha256:" + hashlib.sha256(canonical_bytes(envelope)).hexdigest()


def portable_violations(value: Any, path: str = "$") -> list[str]:
    """Return host-local values that make a document non-portable."""
    found: list[str] = []
    if isinstance(value, str):
        if value.lower().startswith("file:"):
            found.append(f"{path}: file URI {value!r}")
        elif _HOST_PATH.match(value):
            found.append(f"{path}: host path {value!r}")
        elif _LOOPBACK.search(value):
            found.append(f"{path}: loopback endpoint {value!r}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found.extend(portable_violations(item, f"{path}/{index}"))
    elif isinstance(value, dict):
        for key, item in value.items():
            found.extend(portable_violations(item, f"{path}/{key}"))
    return found


def portable_digest(contract: Mapping[str, Any]) -> str:
    """Digest of a portable contract; refuses host-local content."""
    violations = portable_violations(dict(contract))
    if violations:
        raise IdentityError("contract is not portable: " + "; ".join(violations))
    return tagged_digest("portable-contract", dict(contract))


def schema_portable_digest(schema: Mapping[str, Any]) -> str:
    """Portable digest of a JSON Schema, independent of the base its ``$id`` is published under."""
    document = {key: value for key, value in schema.items() if key != "$id"}
    return tagged_digest("portable-schema", document)


def _file_entry(root: Path, path: Path) -> dict[str, str]:
    if path.is_symlink():
        raise IdentityError(f"{path}: symbolic links are host-local and cannot be hashed")
    try:
        relative = path.resolve().relative_to(root.resolve())
    except ValueError as error:
        raise IdentityError(f"{path}: outside the implementation root") from error
    content = path.read_bytes()
    mode = "binary"
    if b"\0" not in content:
        try:
            content.decode("utf-8")
        except UnicodeDecodeError:
            pass
        else:
            mode = "text"
            content = content.replace(b"\r\n", b"\n")
    return {
        "path": PurePosixPath(*relative.parts).as_posix(),
        "mode": mode,
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def implementation_files(root: str | Path, patterns: Iterable[str]) -> list[dict[str, str]]:
    """Root-relative file entries for the implementation, sorted by path."""
    base = Path(root)
    selected: dict[str, Path] = {}
    for pattern in patterns:
        if Path(pattern).is_absolute() or ".." in PurePosixPath(pattern).parts:
            raise IdentityError(f"{pattern!r}: implementation patterns must be root-relative")
        for path in base.glob(pattern):
            if path.is_file() or path.is_symlink():
                selected[path.relative_to(base).as_posix()] = path
    if not selected:
        raise IdentityError("implementation selects no files")
    return [_file_entry(base, selected[key]) for key in sorted(selected)]


def implementation_digest(root: str | Path, patterns: Iterable[str]) -> str:
    """Digest of the implementation source, independent of where it is checked out."""
    return tagged_digest("implementation", implementation_files(root, patterns))


def package_digest(name: str, version: str, portable: str, implementation: str,
                   dependency_lock: Mapping[str, Any] | None = None) -> str:
    """Digest of a released package."""
    if not name or not version:
        raise IdentityError("package name and version are required")
    lock = tagged_digest("dependency-lock", dict(dependency_lock)) if dependency_lock is not None else None
    return tagged_digest("package", {
        "name": name, "version": version, "portable": portable,
        "implementation": implementation, "dependencyLock": lock,
    })


def binding_digest(package: str, binding: Mapping[str, Any]) -> str:
    """Digest of one host's installation of a package."""
    secret_keys = [key for key in _walk_keys(binding) if _SECRET_KEY.search(key)]
    if secret_keys:
        raise IdentityError(f"binding must reference secrets, not carry them: {sorted(set(secret_keys))}")
    return tagged_digest("host-binding", {"package": package, "binding": dict(binding)})


def _walk_keys(value: Any) -> Iterable[str]:
    if isinstance(value, Mapping):
        for key, item in value.items():
            yield str(key)
            yield from _walk_keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from _walk_keys(item)


def contract_identity(contract: Mapping[str, Any], root: str | Path, implementation: Iterable[str], *,
                      name: str, version: str, dependency_lock: Mapping[str, Any] | None = None,
                      binding: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Return a ``wellm.contract-identity/v1`` document."""
    portable = portable_digest(contract)
    implemented = implementation_digest(root, implementation)
    package = package_digest(name, version, portable, implemented, dependency_lock)
    document: dict[str, Any] = {
        "schema": IDENTITY_SCHEMA,
        "canonicalization": CANONICAL_PROFILE,
        "package": {"name": name, "version": version},
        "digests": {"portable": portable, "implementation": implemented, "package": package},
    }
    if binding is not None:
        document["digests"]["binding"] = binding_digest(package, binding)
    return document


def _load(path: str) -> Any:
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith((".yaml", ".yml")):
        import yaml

        return yaml.safe_load(text)
    return json.loads(text)


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m wellmanifest.identity", description=__doc__.splitlines()[0])
    parser.add_argument("--contract", required=True, help="Portable contract document (JSON or YAML)")
    parser.add_argument("--root", default=".", help="Implementation root")
    parser.add_argument("--include", action="append", required=True, help="Root-relative glob; repeatable")
    parser.add_argument("--name", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--lock", help="Dependency lock document (JSON or YAML)")
    parser.add_argument("--binding", help="Host binding document (JSON or YAML)")
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        document = contract_identity(
            _load(args.contract), args.root, args.include, name=args.name, version=args.version,
            dependency_lock=_load(args.lock) if args.lock else None,
            binding=_load(args.binding) if args.binding else None,
        )
    except IdentityError as error:
        print(f"WM-IDENTITY-001 {error}", file=sys.stderr)
        return 1
    print(json.dumps(document, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
