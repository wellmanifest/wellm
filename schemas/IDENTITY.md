# Contract identity and canonical serialization (STD-02)

`wellmanifest.identity` gives one capability four separate digests. A client
can then depend on what is portable without being tied to the host that
happens to run it.

| Digest | Input | Same on two hosts? | Changes when |
|---|---|---|---|
| `portable` | The contract document only | yes | The contract changes |
| `implementation` | Root-relative paths and content of the implementation files | yes | Source bytes change, except line endings in text files |
| `package` | Name, version, `portable`, `implementation`, dependency-lock digest | yes | Any of those inputs changes |
| `binding` | `package` plus one host's binding: host, root, runtime, endpoints | **no** | The host or install location changes |

The result is a `wellm.contract-identity/v1` document
(`schemas/contract-identity.schema.json`):

```sh
python -m wellmanifest.identity --contract contract.json --root . --include 'src/**/*.py' \
  --name my-capability --version 1.0.0 [--lock lock.json] [--binding binding.json]
```

If an input cannot carry the requested identity, the command exits with
code 1 and reports `WM-IDENTITY-001`.

## Portability rules

A portable contract must not contain host-local values. The following
values are refused:

- `file:` URIs;
- absolute host paths: `~/`, drive letters, UNC paths, and paths under
  `/home`, `/Users`, `/root`, `/tmp`, `/var`, `/opt`, `/srv`, `/mnt`,
  `/media`, `/private`, `/etc`, `/usr` or `/run/user`;
- loopback endpoints: `localhost`, `127.x.x.x`, `0.0.0.0` and `[::1]`.

These values belong in the binding. A URI process path such as `/run` or
`youtube://…` stays portable.

Implementation files are subject to these rules:

- Paths are relative to the implementation root and written in POSIX form.
  Absolute patterns and patterns containing `..` are refused.
- Symbolic links are refused, because their targets are host-local.
- A file with no NUL byte that decodes as UTF-8 is `text`. It is hashed with
  CRLF normalized to LF, so a CRLF checkout of the same commit keeps the
  same identity. Every other file is `binary` and hashed byte-exact.

A binding identifies an installation. It must reference secrets, never
carry them: any key named like a secret, token, password, credential,
private key or API key is refused.

## `wellm-canonical-json/v1`

Every digest serializes its input as follows:

1. Normalize all strings and object keys to Unicode NFC. If normalization
   makes two keys equal, the input is refused.
2. Sort object keys by Unicode code point. This differs from RFC 8785, which
   sorts by UTF-16 code unit, only for keys containing characters above
   U+FFFF.
3. Use no insignificant whitespace (separators `,` and `:`) and write
   non-ASCII characters as raw UTF-8.
4. Write integral numbers as integers (`1.0` becomes `1`, `-0` becomes `0`).
   Integers must lie within ±(2^53−1). Other finite numbers must satisfy
   1e-4 ≤ |x| < 1e16, so that every JSON implementation prints them without
   an exponent. Values outside these ranges must be encoded as strings.
   NaN and Infinity are refused.

A typed digest is computed as
`sha256(canonical({"canonicalization": "wellm-canonical-json/v1", "kind": K, "value": V}))`.
The kind `K` is one of `portable-contract`, `portable-schema`,
`implementation`, `dependency-lock`, `package` or `host-binding`. Because the
kind is part of the hashed input, a digest of one kind cannot be presented as
another.

Golden vectors for other implementations are in
`tests/fixtures/identity-vectors.json`. Each canonical case lists the exact
output text and the plain SHA-256 of that text. The file also lists inputs
that must be refused, and one tagged digest.

## Schema identity

`schema_portable_digest` hashes a JSON Schema without its `$id`. A schema
published under `https://wellmanifest.org/schemas/` and under the pinned
`raw.githubusercontent.com` base therefore has one portable identity (see the
known `$id` split in `COMPATIBILITY.md`). Unifying the published `$id`
values themselves still requires a contract major bump.

## Compatibility and rollback

- `semantic_sha256` and the `wellm.artifact-metadata/v1` digests
  (`sourceSha256`, `semanticSha256`, `artifactSha256`) are unchanged.
  `identity` is additive.
- To roll back, revert the change. No existing schema, digest or document
  changes meaning.
