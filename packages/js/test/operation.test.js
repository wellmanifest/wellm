// STD-03 cross-language golden vectors: the JS SDK must reproduce what
// wellmanifest.identity and wellmanifest.operation produce in Python.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import test from "node:test";

import {canonicalJsonV1, createEnvelope, idempotencyFingerprint, operationViolations, taggedDigest} from "../src/index.js";

const fixture = (name) => JSON.parse(readFileSync(new URL(`../../../tests/fixtures/${name}`, import.meta.url), "utf8"));
const identity = fixture("identity-vectors.json");
const operation = fixture("operation-vectors.json");
const sha256 = (text) => createHash("sha256").update(text, "utf8").digest("hex");

for (const vector of [...identity.canonical, ...operation.canonical]) {
  test(`canonical: ${vector.name}`, () => {
    assert.equal(canonicalJsonV1(vector.input), vector.canonical);
    assert.equal(sha256(vector.canonical), vector.sha256);
  });
}

for (const vector of identity.refused) {
  // JSON.parse cannot express every refused Python input (e.g. two keys that only
  // differ before NFC survive, an integer above 2^53 is rounded); both must still refuse.
  test(`refused: ${vector.name}`, () => {
    assert.throws(() => canonicalJsonV1(vector.input));
  });
}

for (const vector of identity.tagged) {
  test(`tagged: ${vector.name}`, async () => {
    assert.equal(await taggedDigest(vector.kind, vector.input), vector.digest);
  });
}

for (const vector of operation.fingerprints) {
  test(`fingerprint: ${vector.name}`, async () => {
    assert.equal(await idempotencyFingerprint(vector.envelope), vector.fingerprint);
  });
}

for (const vector of operation.envelopes.filter((item) => item.schemaValid)) {
  test(`semantic rules: ${vector.name}`, () => {
    assert.deepEqual(operationViolations(vector.envelope), vector.semanticViolations);
  });
}

test("createEnvelope refuses a mutating effect without an idempotency key", () => {
  const options = {operation: "plesk://host/site/domains/create", effects: {class: "write"}};
  assert.throws(() => createEnvelope(options), /wellmanifest_operation_invalid:WM-OP-003/);
  const envelope = createEnvelope({...options, idempotencyKey: "create-1"});
  assert.deepEqual(envelope.effects, {class: "write"});
  assert.equal("evidence" in createEnvelope({operation: "plesk://host/site/domains/list", kind: "query"}), false);
});
