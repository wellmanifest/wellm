# Wellm Error Catalog

Consumer-facing index of `wellmanifest/wellm` diagnostic and error codes emitted under `src/wellmanifest/`, plus stable denial codes documented in [`docs/URI_PROCESS.md`](../docs/URI_PROCESS.md).

## Emitted Codes (107)

| Code | Source | Context / Message |
|---|---|---|
| `WM-AUTH-001` | [`src/wellmanifest/security.py:21`](../src/wellmanifest/security.py#L21) | uri_process_uri_invalid |
| `WM-AUTH-002` | [`src/wellmanifest/security.py:28`](../src/wellmanifest/security.py#L28) | uri_process_run_id_invalid |
| `WM-AUTH-003` | [`src/wellmanifest/security.py:58`](../src/wellmanifest/security.py#L58) | Unknown contract: {contract_ref} |
| `WM-AUTH-004` | [`src/wellmanifest/security.py:60`](../src/wellmanifest/security.py#L60) | Inactive contract: {contract_ref} |
| `WM-AUTH-005` | [`src/wellmanifest/security.py:63`](../src/wellmanifest/security.py#L63) | Malformed contract: {contract_ref} |
| `WM-AUTH-006` | [`src/wellmanifest/runtime.py:206`](../src/wellmanifest/runtime.py#L206) | uri_process_not_allowed |
| `WM-AUTH-HTTP-001` | [`src/wellmanifest/server.py:72`](../src/wellmanifest/server.py#L72) | invalid token (HTTP 401) |
| `WM-CONVERT-001` | [`src/wellmanifest/runtime.py:140`](../src/wellmanifest/runtime.py#L140) | Format conversion error diagnostic |
| `WM-ENV-001` | [`src/wellmanifest/env_contract.py:183`](../src/wellmanifest/env_contract.py#L183) | Duplicate contract variables |
| `WM-ENV-002` | [`src/wellmanifest/env_contract.py:185`](../src/wellmanifest/env_contract.py#L185) | Environment variables used but not declared |
| `WM-ENV-003` | [`src/wellmanifest/env_contract.py:189`](../src/wellmanifest/env_contract.py#L189) | `.env.example` is not synchronized with `env-contract.json` |
| `WM-ENV-004` | [`src/wellmanifest/env_contract.py:196`](../src/wellmanifest/env_contract.py#L196) | Unknown variables in selected env file |
| `WM-ENV-005` | [`src/wellmanifest/env_contract.py:202`](../src/wellmanifest/env_contract.py#L202) | Environment variable contract validation failure |
| `WM-FORMAT-HTTP-001` | [`src/wellmanifest/server.py:121`](../src/wellmanifest/server.py#L121) | Formatting/normalization error (HTTP 422) |
| `WM-GOV-101` | [`src/wellmanifest/governance.py:657`](../src/wellmanifest/governance.py#L657) | Generated governance file is missing |
| `WM-GOV-102` | [`src/wellmanifest/governance.py:657`](../src/wellmanifest/governance.py#L657) | Generated governance file is stale |
| `WM-GOV-103` | [`src/wellmanifest/governance.py:729`](../src/wellmanifest/governance.py#L729) | Generated Wellm sidecar is missing or stale. |
| `WM-HARDWARE-001` | [`src/wellmanifest/runtime.py:609`](../src/wellmanifest/runtime.py#L609) | Invalid GPIO plan |
| `WM-HCL-101` | [`src/wellmanifest/dialects/structured.py:320`](../src/wellmanifest/dialects/structured.py#L320) | HCL dialect parse error |
| `WM-IDEMPOTENCY-409` | [`src/wellmanifest/operation.py:48`](../src/wellmanifest/operation.py#L48) | Idempotency conflict (`IDEMPOTENCY_CONFLICT_CODE`) |
| `WM-IDENTITY-001` | [`src/wellmanifest/identity.py:252`](../src/wellmanifest/identity.py#L252) | Identity validation CLI error |
| `WM-INTENT-001` | [`src/wellmanifest/intent_analysis.py:138`](../src/wellmanifest/intent_analysis.py#L138) | Representation source must be text. |
| `WM-INTENT-002` | [`src/wellmanifest/intent_analysis.py:184`](../src/wellmanifest/intent_analysis.py#L184) | Intent representation parse/analysis error |
| `WM-INTENT-100` | [`src/wellmanifest/intent_analysis.py:233`](../src/wellmanifest/intent_analysis.py#L233) | All intent representations normalize to the same semantic value. |
| `WM-INTENT-DRIFT-001` | [`src/wellmanifest/intent_analysis.py:223`](../src/wellmanifest/intent_analysis.py#L223) | Intent representations are not all schema-valid and semantically equivalent. |
| `WM-IOT-001` | [`src/wellmanifest/runtime.py:628`](../src/wellmanifest/runtime.py#L628) | Telemetry requires deviceId and non-empty readings |
| `WM-IOT-002` | [`src/wellmanifest/runtime.py:632`](../src/wellmanifest/runtime.py#L632) | Reading {name!r} must be numeric |
| `WM-IOT-003` | [`src/wellmanifest/runtime.py:624`](../src/wellmanifest/runtime.py#L624) | Unsupported telemetry schema: {schema_id} |
| `WM-JSON-101` | [`src/wellmanifest/dialects/json_dialect.py:37`](../src/wellmanifest/dialects/json_dialect.py#L37) | JSON dialect parse error |
| `WM-LLM-001` | [`src/wellmanifest/runtime.py:678`](../src/wellmanifest/runtime.py#L678) | LLM goal is required |
| `WM-MQTT-500` | [`src/wellmanifest/mqtt_bridge.py:73`](../src/wellmanifest/mqtt_bridge.py#L73) | MQTT bridge diagnostic error |
| `WM-NEGOTIATE-001` | [`src/wellmanifest/server.py:138`](../src/wellmanifest/server.py#L138) | Unsupported/not-acceptable media type (HTTP 406) |
| `WM-OP-001` | [`src/wellmanifest/operation.py:51`](../src/wellmanifest/operation.py#L51) | envelope does not match schemas/envelope.schema.json |
| `WM-OP-003` | [`src/wellmanifest/operation.py:52`](../src/wellmanifest/operation.py#L52) | a mutating effect requires a command with an idempotency_key |
| `WM-OP-004` | [`src/wellmanifest/operation.py:53`](../src/wellmanifest/operation.py#L53) | a query may only declare effects none or read |
| `WM-OP-005` | [`src/wellmanifest/operation.py:54`](../src/wellmanifest/operation.py#L54) | error is allowed only on result and diagnostic envelopes |
| `WM-OP-006` | [`src/wellmanifest/operation.py:55`](../src/wellmanifest/operation.py#L55) | a result carrying an error must have a null payload |
| `WM-OP-007` | [`src/wellmanifest/operation.py:56`](../src/wellmanifest/operation.py#L56) | this error category is never retryable |
| `WM-OP-008` | [`src/wellmanifest/operation.py:57`](../src/wellmanifest/operation.py#L57) | evidence references the same URI more than once |
| `WM-PARSE-000` | [`src/wellmanifest/runtime.py:95`](../src/wellmanifest/runtime.py#L95) | Default parse error code when exception is not a `DialectError` |
| `WM-PARSE-001` | [`src/wellmanifest/dialects/structured.py:68`](../src/wellmanifest/dialects/structured.py#L68) | Unexpected character {ch!r} |
| `WM-PARSE-002` | [`src/wellmanifest/dialects/structured.py:109`](../src/wellmanifest/dialects/structured.py#L109) | Unterminated string |
| `WM-PARSE-003` | [`src/wellmanifest/dialects/structured.py:220`](../src/wellmanifest/dialects/structured.py#L220) | Expected {expected!r}, found {self.current.value!r} |
| `WM-PARSE-004` | [`src/wellmanifest/dialects/structured.py:268`](../src/wellmanifest/dialects/structured.py#L268) | Unterminated declaration block |
| `WM-PARSE-005` | [`src/wellmanifest/dialects/structured.py:377`](../src/wellmanifest/dialects/structured.py#L377) | Expected `{`, `:`, or `=` after key |
| `WM-PARSE-006` | [`src/wellmanifest/dialects/structured.py:414`](../src/wellmanifest/dialects/structured.py#L414) | Expected a type expression |
| `WM-PARSE-007` | [`src/wellmanifest/dialects/structured.py:445`](../src/wellmanifest/dialects/structured.py#L445) | Unterminated object block |
| `WM-PARSE-008` | [`src/wellmanifest/dialects/structured.py:491`](../src/wellmanifest/dialects/structured.py#L491) | Expected value, found {token.value!r} |
| `WM-PARSE-009` | [`src/wellmanifest/dialects/structured.py:503`](../src/wellmanifest/dialects/structured.py#L503) | Unterminated list |
| `WM-PARSE-010` | [`src/wellmanifest/dialects/structured.py:519`](../src/wellmanifest/dialects/structured.py#L519) | Invalid string literal: {exc} |
| `WM-PARSE-011` | [`src/wellmanifest/dialects/structured.py:525`](../src/wellmanifest/dialects/structured.py#L525) | Expected identifier, found {self.current.value!r} |
| `WM-PLESK-101` | [`src/wellmanifest/plesk.py:330`](../src/wellmanifest/plesk.py#L330) | Entrypoint {project.entrypoint!r} does not exist under the resolved publication source. |
| `WM-PLESK-APPLY-001` | [`src/wellmanifest/plesk.py:627`](../src/wellmanifest/plesk.py#L627) | Plesk apply execution error |
| `WM-PLESK-EXEC-001` | [`src/wellmanifest/plesk.py:542`](../src/wellmanifest/plesk.py#L542) | Plesk step execution error |
| `WM-PLESK-HTTP-001` | [`src/wellmanifest/server.py:183`](../src/wellmanifest/server.py#L183) | `WELLMANIFEST_WORKSPACE_ROOT` is not configured (HTTP 503) |
| `WM-PLESK-HTTP-002` | [`src/wellmanifest/server.py:199`](../src/wellmanifest/server.py#L199) | Plesk plan request error (HTTP 422) |
| `WM-PLESK-HTTP-003` | [`src/wellmanifest/server.py:212`](../src/wellmanifest/server.py#L212) | Remote Plesk execution is disabled (HTTP 403) |
| `WM-PLESK-HTTP-004` | [`src/wellmanifest/server.py:252`](../src/wellmanifest/server.py#L252) | Plesk publish request error (HTTP 422) |
| `WM-PLESK-PLAN-001` | [`src/wellmanifest/plesk.py:558`](../src/wellmanifest/plesk.py#L558) | The connector dry-run did not return a plan_hash; apply is blocked. |
| `WM-PLUGIN-001` | [`src/wellmanifest/plugins.py:31`](../src/wellmanifest/plugins.py#L31) | Dialect plugin {entrypoint.name} failed: {exc} |
| `WM-PLUGIN-002` | [`src/wellmanifest/plugins.py:45`](../src/wellmanifest/plugins.py#L45) | Process plugin {entrypoint.name} failed: {exc} |
| `WM-PLUGIN-INFO` | [`src/wellmanifest/plugins.py:26`](../src/wellmanifest/plugins.py#L26) | Loaded dialect plugin {entrypoint.name} |
| `WM-POLICY-101` | [`src/wellmanifest/dialects/policy.py:241`](../src/wellmanifest/dialects/policy.py#L241) | Policy dialect parse warning |
| `WM-POLICY-102` | [`src/wellmanifest/governance.py:759`](../src/wellmanifest/governance.py#L759) | {count} policy-shaped compatibility fence(s) require canonical formatting. |
| `WM-POLICY-103` | [`src/wellmanifest/governance.py:778`](../src/wellmanifest/governance.py#L778) | Generated policy IR is missing or stale. |
| `WM-POLICY-201` | [`src/wellmanifest/governance.py:384`](../src/wellmanifest/governance.py#L384) | Duplicate rule identifier |
| `WM-POLICY-202` | [`src/wellmanifest/governance.py:399`](../src/wellmanifest/governance.py#L399) | Duplicate state declaration |
| `WM-POLICY-203` | [`src/wellmanifest/governance.py:417`](../src/wellmanifest/governance.py#L417) | Transition source state is not declared in this state machine |
| `WM-POLICY-204` | [`src/wellmanifest/governance.py:427`](../src/wellmanifest/governance.py#L427) | Transition target state is not declared in this state machine |
| `WM-POLICY-205` | [`src/wellmanifest/governance.py:440`](../src/wellmanifest/governance.py#L440) | Rule references undeclared `NEXT` state |
| `WM-PROTO-001` | [`src/wellmanifest/dialects/proto.py:27`](../src/wellmanifest/dialects/proto.py#L27) | Only `syntax = "proto3";` is supported |
| `WM-PROTO-002` | [`src/wellmanifest/dialects/proto.py:122`](../src/wellmanifest/dialects/proto.py#L122) | Unterminated {match.group(1)} {match.group(2)} |
| `WM-ROUNDTRIP-001` | [`src/wellmanifest/governance.py:522`](../src/wellmanifest/governance.py#L522) | Dialect roundtrip conversion error |
| `WM-RUN-001` | [`src/wellmanifest/cli.py:379`](../src/wellmanifest/cli.py#L379) | CLI run execution error |
| `WM-RUNTIME-404` | [`src/wellmanifest/runtime.py:209`](../src/wellmanifest/runtime.py#L209) | No process handler registered for {uri} |
| `WM-RUNTIME-500` | [`src/wellmanifest/runtime.py:290`](../src/wellmanifest/runtime.py#L290) | Default runtime execution error code |
| `WM-RUNTIME-DAG` | [`src/wellmanifest/runtime.py:729`](../src/wellmanifest/runtime.py#L729) | Process DAG has a cycle or missing dependency |
| `WM-RUNTIME-RECURSION` | [`src/wellmanifest/runtime.py:708`](../src/wellmanifest/runtime.py#L708) | Nested application runner is forbidden |
| `WM-RUNTIME-STEP` | [`src/wellmanifest/runtime.py:721`](../src/wellmanifest/runtime.py#L721) | Step {step_id} failed |
| `WM-SCHEMA-001` | [`src/wellmanifest/schema.py:29`](../src/wellmanifest/schema.py#L29) | Invalid JSON Schema 2020-12: {exc.message} |
| `WM-SCHEMA-100` | [`src/wellmanifest/schema.py:45`](../src/wellmanifest/schema.py#L45) | JSON Schema validation error |
| `WM-SCHEMA-200` | [`src/wellmanifest/schema.py:59`](../src/wellmanifest/schema.py#L59) | Document conforms to JSON Schema 2020-12. |
| `WM-SCHEMA-COMPAT-001` | [`src/wellmanifest/schema_compat.py:231`](../src/wellmanifest/schema_compat.py#L231) | Schema compatibility finding |
| `WM-SCHEMA-COMPAT-002` | [`src/wellmanifest/schema_compat.py:228`](../src/wellmanifest/schema_compat.py#L228) | Schema compatibility CLI error |
| `WM-SOA-001` | [`src/wellmanifest/runtime.py:666`](../src/wellmanifest/runtime.py#L666) | Unsupported HTTP method |
| `WM-SOA-002` | [`src/wellmanifest/runtime.py:669`](../src/wellmanifest/runtime.py#L669) | HTTP plan only accepts HTTPS or the service.local test origin; execution requires an adapter contract. |
| `WM-TOON-001` | [`src/wellmanifest/dialects/toon.py:69`](../src/wellmanifest/dialects/toon.py#L69) | Invalid TOON/YAML document: {exc} |
| `WM-TOON-101` | [`src/wellmanifest/dialects/toon.py:236`](../src/wellmanifest/dialects/toon.py#L236) | TOON header declares {declared_modules} modules, parsed {len(modules)}. |
| `WM-TOON-102` | [`src/wellmanifest/dialects/toon.py:154`](../src/wellmanifest/dialects/toon.py#L154) | Ignored unexpected top-level TOON line {number}: {stripped} |
| `WM-TOON-103` | [`src/wellmanifest/dialects/toon.py:166`](../src/wellmanifest/dialects/toon.py#L166) | Malformed module row on line {number}: {stripped} |
| `WM-TOON-104` | [`src/wellmanifest/dialects/toon.py:194`](../src/wellmanifest/dialects/toon.py#L194) | Unattached detail row on line {number}: {stripped} |
| `WM-TS-001` | [`src/wellmanifest/dialects/typescript.py:45`](../src/wellmanifest/dialects/typescript.py#L45) | TypeScript import accepts only the canonical WellManifest JSON-object subset |
| `WM-TS-002` | [`src/wellmanifest/dialects/typescript.py:52`](../src/wellmanifest/dialects/typescript.py#L52) | The exported TypeScript value must be an object or array |
| `WM-TS-003` | [`src/wellmanifest/dialects/typescript.py:108`](../src/wellmanifest/dialects/typescript.py#L108) | Expected `export default` in the TypeScript data module |
| `WM-TS-004` | [`src/wellmanifest/dialects/typescript.py:111`](../src/wellmanifest/dialects/typescript.py#L111) | `export default` must be followed by a JSON object or array |
| `WM-TS-005` | [`src/wellmanifest/dialects/typescript.py:135`](../src/wellmanifest/dialects/typescript.py#L135) | Unbalanced object literal in TypeScript module |
| `WM-TS-006` | [`src/wellmanifest/dialects/typescript.py:140`](../src/wellmanifest/dialects/typescript.py#L140) | Unterminated object literal in TypeScript module |
| `WM-TS-007` | [`src/wellmanifest/dialects/typescript.py:154`](../src/wellmanifest/dialects/typescript.py#L154) | Unterminated TypeScript comment |
| `WM-TS-100` | [`src/wellmanifest/dialects/typescript.py:63`](../src/wellmanifest/dialects/typescript.py#L63) | TypeScript dialect parse info diagnostic |
| `WM-TWIN-101` | [`src/wellmanifest/plesk.py:317`](../src/wellmanifest/plesk.py#L317) | Digital twin revision warning during planning |
| `WM-TYPE-101` | [`src/wellmanifest/dialects/structured.py:338`](../src/wellmanifest/dialects/structured.py#L338) | Type annotation info diagnostic |
| `WM-TYPE-102` | [`src/wellmanifest/dialects/structured.py:364`](../src/wellmanifest/dialects/structured.py#L364) | Type hint warning diagnostic |
| `WM-VERSION-001` | [`src/wellmanifest/cli.py:299`](../src/wellmanifest/cli.py#L299) | CLI version check error |
| `WM-WELL-001` | [`src/wellmanifest/integrations/well.py:17`](../src/wellmanifest/integrations/well.py#L17) | Optional Python package `well` is not installed; WellManifest remains standalone. |
| `WM-WELL-INFO` | [`src/wellmanifest/integrations/well.py:30`](../src/wellmanifest/integrations/well.py#L30) | The optional `well` module was detected; install an explicit adapter before invoking its API. |
| `WM-WS-001` | [`src/wellmanifest/server.py:310`](../src/wellmanifest/server.py#L310) | Unknown WebSocket operation |
| `WM-WS-500` | [`src/wellmanifest/server.py:323`](../src/wellmanifest/server.py#L323) | WebSocket handler diagnostic error |

## Additional Codes Documented in `docs/URI_PROCESS.md`

| Code | Reference | Meaning |
|---|---|---|
| `WM-URI-001` | [`docs/URI_PROCESS.md`](../docs/URI_PROCESS.md) | URI is not concrete or has invalid syntax. |
| `WM-IDEMPOTENCY-001` | [`docs/URI_PROCESS.md`](../docs/URI_PROCESS.md) | Run ID is invalid or conflicts. |
| `WM-RUNTIME-001` | [`docs/URI_PROCESS.md`](../docs/URI_PROCESS.md) | Requested runtime/environment is unavailable. |

## See Also

- Documentation index: [`docs/README.md`](../docs/README.md)
- URI process denials: [`docs/URI_PROCESS.md`](../docs/URI_PROCESS.md)
- Protocol diagnostics: [`docs/PROTOCOL.md`](../docs/PROTOCOL.md)
