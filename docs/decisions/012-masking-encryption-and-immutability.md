# ADR 012 Masking encryption and immutability

Status: accepted December 2, 2026.

## Decision

Treat output redaction, encryption at rest, operation authorization, and write protection as separate concerns. A convenient secret-setting policy enables redaction and encrypted persistence by default without conflating the underlying mechanisms.

Use typed secret wrappers with redacted debug output, no automatic plaintext serialization, explicit inner-value access, restricted cloning where practical, and clearing of supported owned buffers. Evaluate established secrecy/zeroization libraries rather than reinventing them. A presentation placeholder is not a typed setting value. Do not claim protection against trusted code copying/logging plaintext or that clearing an owned buffer erases all intermediate/external copies.

Authorize reveal explicitly against the actual actor, setting/scope, and requested operation. Keep targeting identity separate from authorization identity. Reveal does not imply export or write permission. Missing authorization configuration denies privileged operations; trusted applications may explicitly configure a service identity. No process-wide reveal flag or automatic privilege because execution is in a CLI. Check authorization close to the operation rather than relying on broadly reusable capabilities.

Use established authenticated encryption through a provider contract. Laravel integration may use its framework provider; core consumers can provide another supported implementation. Do not implement cryptographic primitives. Persist a versioned provider/format envelope and key reference, keeping keys outside Fulcrum storage. Where supported, bind payloads cryptographically to expected setting/scope/value-owner identity; verify this capability during provider selection. Decryption failures are errors, not ciphertext values or defaults. Independent Rust storage does not promise PHP envelope compatibility.

Support staged rotation: read with active/explicitly retained keys, write with the active key, re-encrypt through an authorized maintenance operation, verify completion, then retire old keys. Re-encryption changes storage rather than logical values and needs a narrow maintenance capability, not a general immutability bypass. Coordinate revisions and cache invalidation under D10/D11.

Keep plaintext secrets out of broadly shared definition/result caches and avoid long-lived plaintext caches initially. Decrypt only when required for an authorized operation; never reuse another actor's reveal authorization. Protect diagnostics, validation errors, events, and job payloads from secret leakage.

Immutability protects the whole effective definition: defaults, rule/variant values, conditions, weights, salts, type/scope changes, deletion, and removal of the immutable flag. Overrides require explicit operation-scoped authorization and a reason; normal revision checks still apply. Supply safe actor/scope/action/reason metadata to a configured auditing provider without secret contents. December 3 scope correction: provider storage belongs to a separate auditing package/driver, not a built-in Fulcrum audit ledger. D16 records delivery limitations; no unconditional atomic/durable external audit guarantee is implied.

Default exports omit or structurally redact secret payloads. Redacted placeholders never import as replacement secrets. Plaintext exports require explicit authorization and selection; D13 defines portable representations.

## Consequences

- Security properties have separate, testable contracts rather than relying on masking alone.
- Typed wrappers make plaintext use deliberate while adding consumer friction.
- Providers and envelopes support rotation at the cost of integration and metadata complexity.
- Immutability covers indirect value changes and requires deliberate maintenance/override paths.
- CLI privilege, global force/reveal state, silent decryption fallback, broadly cached plaintext, and placeholder import are rejected.

## Follow-up

Verify logs/errors/events/serialization/caches/exports/jobs for leaks; test actor separation, default-denied privilege, overrides, revision conflicts, unavailable keys, tampering, rotation, and provider identity binding. Review custom type zeroization limits, secret payload lifetime, and authorized operational workflows before implementation.

Return to the [implementation plan](../implementation-plan.md#d12-masking-encryption-and-immutability).
