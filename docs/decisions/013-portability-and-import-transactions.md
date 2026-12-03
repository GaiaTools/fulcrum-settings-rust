# ADR 013 Portability formats and import transactions

Status: direction accepted December 2, 2026; December 3 scope audit defers the assistant-originated durable resume/partial-commit subsystem. Other protocol/behavior differences remain explicitly identified for review.

## Decision

Define one versioned portable document model with JSON as its reference encoding. Preserve canonical keys, explicit scopes, type/representation identities, protection flags, rules, conditions, priority/order, rollout algorithm/version/precision/salt/allocation, and temporal/regex metadata. Portable identity does not depend on database-generated IDs. Imports create destination mutations rather than overwriting destination revisions.

Distinguish absent, explicit null, redacted, and concrete values. Preserve numeric type/range fidelity through explicit representations, including large integers. Custom payloads carry stable type and representation versions.

YAML, XML, CSV, and SQL encode the same supported model without silently dropping information. Constrain YAML implicit typing, disable XML external entities, and use documented CSV columns/structured cells for nested definitions. SQL identifies its dialect and schema/export version; imports accept only a documented Fulcrum-generated subset parsed into the portable model, never arbitrary uploaded SQL execution. General database dump restoration remains outside the importer. Gzip wraps a supported format with bounded decompression.

Use a common pipeline for files, commands, HTTP, and jobs: bounded read/decompression, parsing, supported version/legacy conversion, graph/integration validation, scoped change planning, authorization, transactional writes, and after-commit invalidation/events. Return structured paths/codes without secret contents. Reject unknown document versions, executable fields, types, and operators. Reserve explicit metadata extensions rather than silently ignoring potentially executable meaning.

Support explicit insert, upsert, and opt-in skip-conflict policies. Report every skipped setting. Upsert replaces a setting's complete definition, including rules/variants, rather than implicitly merging stale state. Omitted settings do not imply deletion. A separate explicit replace-scope operation can remove absent definitions only within named scopes and under ordinary authorization/immutability checks. Scope remapping is explicit and validated before application. Do not provide an unscoped truncate shortcut.

An explicit redacted marker preserves an existing secret payload; a newly created secret needs a supplied payload before commit. Null is a nullable value, not redaction. Placeholder strings never become replacement secrets. Ciphertext exchange needs a supported provider/envelope workflow; plaintext exports require D12 authorization. Redacted exports are not necessarily complete backups. Anonymization profiles must specify transformations of identities, targeting operands, descriptions, and secrets rather than claiming anonymity from label replacement alone.

Default to all-or-nothing import application: blocking errors leave no applied changes. Use bounded staging for large inputs without automatically relaxing atomicity. PHP-style batching remains inside the overall transaction. Durable resume, per-chunk commits and persistent checkpoint infrastructure are deferred new functionality, not feature parity. Never silently switch to partial application because an import is large.

Dry runs produce proposed changes/errors without writes. They are advisory unless guarded by destination revision checks; concurrent destination changes can invalidate previews.

## Consequences

- Formats share one semantic contract and validation path.
- Rich schemas are more verbose but preserve deterministic, cross-language definitions.
- Generated-subset SQL parsing adds work while keeping authorization and integrity intact.
- Atomic defaults simplify failure handling but can hold larger transactions.
- A separate future proposal may evaluate resumable partial application against Laravel queues/batches; it is not baseline scope.
- Lossy exports, arbitrary SQL execution, implicit merges/deletes, placeholder secrets, and automatic partial imports are rejected.

## Follow-up

Review precise schemas/version conversions, supported SQL subset/dialects, CSV layout, parser/decompression limits, legacy PHP fixtures, scope remapping, secret markers, and anonymization profiles. Test round trips, revision conflicts, dry-run drift, whole-import rollback, cancellation, resource limits, and after-commit behavior. Document unsupported legacy features explicitly rather than silently transforming them.

Return to the [implementation plan](../implementation-plan.md#d13-portability-formats-and-import-transactions).
