# Schema inventory and compatibility rules (STD-01)

## Inventory and pinning

`config/version-registry.json` is the schema lock. Every JSON Schema (draft
2020-12) in `schemas/` has one entry there:

- `path`, `id` (`$id`) and `contract` (the `schema`/`spec` constant);
- `version`, the contract major;
- `compatibility`, either `exact-major` or `exact-hash`;
- `sha256`, a digest of the exact bytes.

`python -m wellmanifest versions --check` runs in `scripts/verify.sh`. It fails
when a schema's bytes, or the packaged copy of the registry, drift from the
registry. Changing a schema therefore always means regenerating the registry
in the same change: `python -m wellmanifest versions`.

`schemas/openapi.json` and `schemas/asyncapi.yaml` are API descriptions. They
are pinned in the registry's `apis` section, not as JSON Schemas.

## Compatibility classes

**`exact-major`** applies when the contract or `$id` carries `/vN` or `@N`.
Within one major, a new revision must accept every document the previous
revision accepted. It may:

- add optional properties;
- widen `type`, `enum` or `anyOf`/`oneOf`;
- relax a `minimum`, `maximum`, length or count limit;
- add `$defs`.

It must not:

- remove or newly require a property, or remove a property from a closed
  object;
- narrow `type` or remove `enum` values;
- change a `const`;
- add or change a `pattern` or `format`;
- raise a minimum or lower a maximum;
- add `uniqueItems`;
- close `additionalProperties` or `unevaluatedProperties`;
- remove an `anyOf`/`oneOf` alternative or a `$defs` entry;
- change `$ref` or `$id`.

A change that needs any of these is a new contract major: a new `/vN+1`
contract constant with its own registry entry. The old major stays until all
consumers migrate.

**`exact-hash`** applies to schemas without a public major. They are
package-versioned, and any byte change requires a new package `VERSION`.

`python -m wellmanifest.schema_compat --base <rev>` enforces both classes
against a base revision:

| Outcome | Exit code | Diagnostic |
|---|---|---|
| Breaking change found | 1 | `WM-SCHEMA-COMPAT-001` |
| Base has no pinned inventory, so the check cannot run | 2 | `WM-SCHEMA-COMPAT-002` (BLOCKED, never a pass) |

The detector is structural and conservative. It reports narrowing; it does
not prove a change is semantically safe.

## Consumers and fixtures

| Consumer | Binding |
|---|---|
| `src/wellmanifest/resources/*.schema.json` | Packaged copies, byte-identical to `schemas/` |
| `src/wellmanifest/env_contract.py` | Reads `schemas/env-contract.schema.json` |
| `config/version-registry.json` | Validated by `version-registry.schema.json` |
| `examples/**`, `config/**` | Tracked documents that must stay valid |

`tests/fixtures/schema-compat.json` lists at least one fixture per registered
schema. Where a tracked artifact exists (JSON or YAML), the fixture names it
directly. Otherwise it holds a minimal inline document.

`tests/test_schema_compat.py` checks that:

- every fixture validates offline;
- removing any required key, or wrapping a document in an array, is rejected;
- packaged copies match the source schemas;
- every cross-schema `$ref` targets a registered schema;
- the checkout has no breaking change against its target base.

## Known identity split

Schema `$id` values use two bases:

- `https://wellmanifest.org/schemas/`;
- `https://raw.githubusercontent.com/wellmanifest/wellm/v0.2.0rc4/schemas/`.

A relative `$ref` such as `diagnostic.schema.json` from an rc4-based schema
therefore resolves to a URL that does not exist, and a default `jsonschema`
validator fetches it and fails. `wellmanifest.schema_compat.local_registry`
registers every schema under its declared `$id` and both bases, so validation
never uses the network.

Unifying the bases changes `$id` and is breaking under the rules above. It
belongs to STD-02 (portable contract identity), not to this inventory.
