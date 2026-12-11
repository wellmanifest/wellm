"""Executable compatibility rules for the schemas pinned in the version registry.

`config/version-registry.json` is the schema inventory and lock: every JSON
Schema under `schemas/` is recorded with its path, `$id`, contract, major
version, compatibility class and SHA-256. `wellm versions --check` already
fails when the bytes drift from the registry. This module adds what the
compatibility class promises:

* ``exact-major``: within one contract major, a schema may only accept *more*
  documents. :func:`breaking_changes` reports structural changes that would
  reject a document the previous revision accepted.
* ``exact-hash``: the schema is package-versioned. Any byte change requires a
  package version change (``VERSION``).

Schemas reference each other with relative ``$ref`` values, but their ``$id``
values use two bases (``https://wellmanifest.org/schemas/`` and a pinned
``raw.githubusercontent.com`` tag). :func:`local_registry` resolves every schema
under both bases from the checkout, so validation never fetches remote URIs.

See ``schemas/COMPATIBILITY.md`` for the normative rules.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ID_BASES = (
    "https://wellmanifest.org/schemas/",
    "https://raw.githubusercontent.com/wellmanifest/wellm/v0.2.0rc4/schemas/",
)
REGISTRY_PATH = "config/version-registry.json"

_NARROWING_MINIMUMS = ("minimum", "exclusiveMinimum", "minLength", "minItems", "minProperties")
_NARROWING_MAXIMUMS = ("maximum", "exclusiveMaximum", "maxLength", "maxItems", "maxProperties")
_SUBSCHEMA_MAPS = ("properties", "$defs", "definitions", "patternProperties", "dependentSchemas")
_SUBSCHEMA_SINGLE = ("items", "additionalProperties", "contains", "propertyNames", "not",
                     "if", "then", "else", "unevaluatedProperties", "unevaluatedItems")
_SUBSCHEMA_LISTS = ("allOf", "anyOf", "oneOf", "prefixItems")


def load_registry(root: str | Path) -> dict[str, Any]:
    """Return the version registry, the pinned schema inventory."""
    return json.loads((Path(root) / REGISTRY_PATH).read_text(encoding="utf-8"))


def schema_documents(root: str | Path) -> dict[str, dict[str, Any]]:
    """Map each registered schema path to its parsed document."""
    project = Path(root)
    return {
        entry["path"]: json.loads((project / entry["path"]).read_text(encoding="utf-8"))
        for entry in load_registry(project)["schemas"]
    }


def local_registry(documents: dict[str, dict[str, Any]]) -> Registry:
    """Resolve every schema offline under its declared ``$id`` and both known bases."""
    registry: Registry = Registry()
    for path, document in documents.items():
        name = Path(path).name
        resource = Resource.from_contents(document)
        uris = {f"{base}{name}" for base in ID_BASES}
        declared = document.get("$id")
        if isinstance(declared, str) and declared:
            uris.add(declared)
        for uri in sorted(uris):
            registry = registry.with_resource(uri, resource)
    return registry


def validator_for(path: str, documents: dict[str, dict[str, Any]],
                  registry: Registry | None = None) -> Draft202012Validator:
    """Return an offline Draft 2020-12 validator for one registered schema."""
    return Draft202012Validator(documents[path], registry=registry or local_registry(documents))


def _types(schema: dict[str, Any]) -> set[str] | None:
    declared = schema.get("type")
    if declared is None:
        return None
    values = {declared} if isinstance(declared, str) else set(declared)
    if "number" in values:
        values.add("integer")
    return values


def _closed(schema: dict[str, Any], key: str) -> bool:
    return schema.get(key) is False


def breaking_changes(old: Any, new: Any, pointer: str = "#") -> list[str]:
    """List changes that make ``new`` reject a document ``old`` accepted.

    The detector is conservative and structural: it does not prove that a
    change is safe, it reports the narrowing rules of ``exact-major``.
    """
    if old is True or old == {}:
        return [] if new is True or new == {} else [f"{pointer}: accepted any value and is now constrained"]
    if not isinstance(old, dict) or not isinstance(new, dict):
        return [] if old == new else [f"{pointer}: subschema form changed"]

    found: list[str] = []
    if old.get("$id") != new.get("$id") and pointer == "#":
        found.append(f"{pointer}: $id changed from {old.get('$id')!r} to {new.get('$id')!r}")
    if "$ref" in old or "$ref" in new:
        if old.get("$ref") != new.get("$ref"):
            found.append(f"{pointer}: $ref changed from {old.get('$ref')!r} to {new.get('$ref')!r}")
    old_types, new_types = _types(old), _types(new)
    if new_types is not None and (old_types is None or not old_types <= new_types):
        found.append(f"{pointer}: type narrowed from {sorted(old_types or ['any'])} to {sorted(new_types)}")
    if "const" in new and old.get("const", object()) != new["const"]:
        found.append(f"{pointer}: const changed or added")
    if "enum" in new:
        removed = [value for value in old.get("enum", []) if value not in new["enum"]]
        if "enum" not in old:
            found.append(f"{pointer}: enum added")
        elif removed:
            found.append(f"{pointer}: enum values removed {removed!r}")
    if "pattern" in new and old.get("pattern") != new["pattern"]:
        found.append(f"{pointer}: pattern changed or added")
    if "format" in new and old.get("format") != new["format"]:
        found.append(f"{pointer}: format changed or added")
    for key in _NARROWING_MINIMUMS:
        if key in new and (key not in old or new[key] > old[key]):
            found.append(f"{pointer}: {key} raised to {new[key]!r}")
    for key in _NARROWING_MAXIMUMS:
        if key in new and (key not in old or new[key] < old[key]):
            found.append(f"{pointer}: {key} lowered to {new[key]!r}")
    if new.get("uniqueItems") is True and old.get("uniqueItems") is not True:
        found.append(f"{pointer}: uniqueItems added")
    added_required = sorted(set(new.get("required", [])) - set(old.get("required", [])))
    if added_required:
        found.append(f"{pointer}: newly required {added_required}")
    for key in ("additionalProperties", "unevaluatedProperties"):
        if _closed(new, key) and not _closed(old, key):
            found.append(f"{pointer}: {key} closed")

    old_properties = old.get("properties", {}) if isinstance(old.get("properties"), dict) else {}
    new_properties = new.get("properties", {}) if isinstance(new.get("properties"), dict) else {}
    closed = _closed(new, "additionalProperties") or _closed(new, "unevaluatedProperties")
    for name in sorted(set(old_properties) - set(new_properties)):
        if closed:
            found.append(f"{pointer}/properties/{name}: removed from a closed object")

    for key in _SUBSCHEMA_MAPS:
        old_map, new_map = old.get(key), new.get(key)
        if isinstance(old_map, dict) and isinstance(new_map, dict):
            for name in sorted(set(old_map) & set(new_map)):
                found.extend(breaking_changes(old_map[name], new_map[name], f"{pointer}/{key}/{name}"))
        if key == "$defs" and isinstance(old_map, dict):
            for name in sorted(set(old_map) - set(new_map or {})):
                found.append(f"{pointer}/{key}/{name}: definition removed")
    for key in _SUBSCHEMA_SINGLE:
        if key in old and key in new:
            found.extend(breaking_changes(old[key], new[key], f"{pointer}/{key}"))
        elif key in new and key not in ("additionalProperties", "unevaluatedProperties"):
            if key in ("if", "then", "else", "not", "contains", "propertyNames", "items"):
                found.append(f"{pointer}/{key}: constraint added")
    for key in _SUBSCHEMA_LISTS:
        old_list, new_list = old.get(key), new.get(key)
        if isinstance(new_list, list) and not isinstance(old_list, list):
            found.append(f"{pointer}/{key}: combinator added")
        elif isinstance(old_list, list) and isinstance(new_list, list):
            if key == "allOf" and len(new_list) > len(old_list):
                found.append(f"{pointer}/{key}: constraint added")
            if key in ("anyOf", "oneOf") and len(new_list) < len(old_list):
                found.append(f"{pointer}/{key}: alternative removed")
            for index, (left, right) in enumerate(zip(old_list, new_list, strict=False)):
                found.extend(breaking_changes(left, right, f"{pointer}/{key}/{index}"))
    return found


def _git_show(root: Path, revision: str, path: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"{revision}:{path}"], cwd=root, capture_output=True, text=True, check=False,
    )
    return result.stdout if result.returncode == 0 else None


def check_against_revision(root: str | Path, base: str) -> list[str]:
    """Compare every registered schema with ``base`` under its compatibility class."""
    project = Path(root)
    findings: list[str] = []
    old_registry_text = _git_show(project, base, REGISTRY_PATH)
    if old_registry_text is None:
        raise ValueError(f"base revision {base!r} has no {REGISTRY_PATH}")
    old_entries = {entry["path"]: entry for entry in json.loads(old_registry_text)["schemas"]}
    old_version = (_git_show(project, base, "VERSION") or "").strip()
    new_version = (project / "VERSION").read_text(encoding="utf-8").strip()
    for entry in load_registry(project)["schemas"]:
        path = entry["path"]
        previous = old_entries.get(path)
        if previous is None or previous["sha256"] == entry["sha256"]:
            continue
        if previous["contract"] != entry["contract"] or previous["version"] != entry["version"]:
            continue  # A new contract or major is a new compatibility line.
        if entry["compatibility"] == "exact-hash":
            if old_version == new_version:
                findings.append(f"{path}: exact-hash schema changed without a package version change")
            continue
        old_text = _git_show(project, base, path)
        if old_text is None:
            continue
        new_document = json.loads((project / path).read_text(encoding="utf-8"))
        findings.extend(f"{path} {item}" for item in breaking_changes(json.loads(old_text), new_document))
    for path in sorted(set(old_entries) - {entry["path"] for entry in load_registry(project)["schemas"]}):
        findings.append(f"{path}: registered schema removed")
    return findings


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m wellmanifest.schema_compat", description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--base", required=True, help="Git revision holding the previously released schemas")
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        findings = check_against_revision(args.root, args.base)
    except ValueError as error:
        # No pinned inventory at the base means the check cannot run: blocked, never a pass.
        print(f"WM-SCHEMA-COMPAT-002 {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(f"WM-SCHEMA-COMPAT-001 {finding}")
    print(json.dumps({"base": args.base, "breakingChanges": len(findings)}))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
