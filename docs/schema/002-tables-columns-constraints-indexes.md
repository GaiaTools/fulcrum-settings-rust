# Tables columns constraints and indexes

Status: proposed for review December 2, 2026; corrected December 3, 2026 to use Laravel migration infrastructure. The [schema direction](001-schema-direction.md) does not imply approval of concrete database changes. Encodings, limits and remaining table details remain proposals. No production SQL or Cargo code is included.

The packet now proposes ten Fulcrum tables. [Readable relationship diagrams](003-relationships.md) show the remaining proposals. Each structural addition/change must justify its need relative to the PHP package; a Rust implementation alone is not a reason to introduce a subsystem.

Operational-table review must also compare the proposals with Laravel's existing queues, batches, retry/worker lifecycle and events. Operation records would represent business-level import/export status/idempotency, not replace framework job storage. Separate lease/fencing machinery, multi-scope targets, chunk receipts and outbox delivery must each justify guarantees the existing framework cannot already supply. Their presence in this packet is not approval to build duplicate infrastructure.

## Common encodings

Use a configurable `fulcrum_` prefix below. Validate configured SQL identifiers separately from bound values. The application uses database credentials with ordinary supported privileges; database constraints do not replace authorization.

| Logical type | Proposed storage and rules |
| --- | --- |
| `Id` | Application-generated random UUID, canonical lowercase 36-character representation; initial portable physical mapping uses fixed ASCII-compatible text, with native/binary optimization deferred |
| `Identity` | Bounded UTF-8 identifier with exact equality; initial proposed ceiling 255 UTF-8 bytes, validated before persistence |
| `Key` | Canonical full setting key, proposed ceiling 255 UTF-8 bytes; no implicit trimming/case-folding/Unicode normalization; finalize grammar separately |
| `Count` | Signed 64-bit integer with nonnegative/positive checks as appropriate; checked arithmetic, no wraparound |
| `Instant` | Signed epoch microseconds in a 64-bit integer, restricted to supported temporal-library range; no server timezone or silent truncation |
| `Flag` | Boolean, mapped to strict 0/1 where needed |
| `Payload` | Canonical versioned JSON envelope encoded as text; never rely on untyped database JSON numbers; MySQL needs a large-text mapping for payload capacity |
| `Checksum` | Algorithm-tagged digest over specified canonical bytes, proposed SHA-256; detects changed input, not proof of trusted authorship |

All columns are NOT NULL unless marked `?`. UTC creation/update instants use the same microsecond representation. Human labels/descriptions are not identities and may be nullable text. Payload byte/depth limits remain the resource-budget review; a large SQL type does not authorize unbounded input.

Require exact key/identity equality across backends. Test case, accents, Unicode normalization and trailing-space behavior; merely choosing a collation named binary is insufficient evidence. Prefer backend-specific exact-equality mappings (including binary storage where required) over changing key meaning. SQLite types/boolean constraints need enforcement; consider STRICT tables if compatible with the selected minimum SQLite/framework version. Minimum backend versions remain M1 outputs.

## Scopes

`fulcrum_scopes`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Internal scope identity |
| `kind` | Identity | `global` or `tenant` |
| `tenant_key` | Identity | Empty only for global; opaque nonempty tenant key otherwise |
| `created_at_us` | Instant | Creation time |

Constraints: unique `(kind, tenant_key)`; CHECK accepted kind; CHECK `(kind = global AND tenant_key = '') OR (kind = tenant AND tenant_key <> '')`. The unique identity permits only one global row. Tenant identities do not reference host-application tenant tables.

No additional index initially: the identity unique index supports selection. Scope deletion is restricted while definitions or operation targets refer to it. Do not silently cascade deletion of all tenant configuration. Retain the global scope.

## Settings

`fulcrum_settings`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Definition incarnation; changes on delete/recreate |
| `scope_id` | Id, foreign key | Owner scope |
| `key` | Key | One canonical full setting identity |
| `type_id` | Identity | Registered built-in/custom value type |
| `representation_version` | Count | Positive version for newly written typed payloads |
| `nullable` | Flag | Whether explicit null is valid |
| `default_payload` | Payload | Required default; logical null is an encoded value, never SQL NULL |
| `tie_policy` | Identity | `first_match`, `prefer_false` or `prefer_true` |
| `masked` | Flag | Redacted presentation policy |
| `encrypted` | Flag | Encrypted owner-value persistence policy, independent of masking |
| `immutable` | Flag | Whole-definition mutation protection |
| `description` | text? | Administrative description, not a secret payload |
| `revision` | Count | Positive aggregate concurrency/cache revision |
| `next_rule_sequence` | Count | Positive monotonic allocator, not derived by unsafe MAX+1 |
| `created_at_us`, `updated_at_us` | Instant | Administrative timestamps |

Constraints: FK `scope_id` to scopes ON DELETE RESTRICT; unique `(scope_id, key)`; positive revision/version/allocator; accepted tie policy; boolean-preference CHECK requires built-in boolean type and nonnullable setting. Validate codec/type identity and encryption envelope in domain code, including historical representation decoding during upgrades.

The scope/key unique index handles exact lookups and ordered scope listing. Group selection must use a reviewed canonical prefix/mapping; no separate mutable group identity is added. Add a separate group acceleration index only after that mapping and query plans justify it. Do not add a redundant standalone `scope_id` index without a backend need.

## Rules

`fulcrum_rules`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Internal relationship identity |
| `setting_id` | Id, foreign key | Owning setting aggregate |
| `logical_id` | Identity | Portable identity unique within setting; not display name |
| `name` | text? | Human-readable label |
| `priority` | signed 64-bit integer | Lower executes first, negatives permitted |
| `creation_sequence` | Count | Positive stable tie order |
| `starts_at_us`, `ends_at_us` | Instant? | Inclusive one-time bounds |
| `outcome_kind` | Identity | `direct` or `rollout` |
| `direct_payload` | Payload? | Present only for direct outcomes |
| `bucket_algorithm`, `distribution_strategy` | Identity? | Required only for rollouts |
| `bucket_algorithm_version`, `distribution_version` | Count? | Positive algorithm versions |
| `bucket_precision` | Count? | Positive precision within reviewed application maximum |
| `rollout_salt` | bounded text? | Explicit, byte-preserving salt, non-null for rollouts |
| `next_condition_sequence`, `next_variant_sequence` | Count | Positive monotonic allocators |

Constraints: FK setting ON DELETE CASCADE; unique `(setting_id, logical_id)` and `(setting_id, creation_sequence)`; positive sequences; CHECK ordered bounds when both exist. Direct outcome requires non-null direct payload and ALL rollout columns null. Rollout requires null direct payload and ALL rollout metadata present with positive versions/precision. Express checks explicitly with IS NULL/IS NOT NULL so SQL's unknown truth value cannot allow incomplete rows.

Index `(setting_id, priority, creation_sequence)` supports evaluation ordering. Creation order is immutable for ordinary edits and preserved through imports; imported allocator values advance beyond preserved sequences. Changing priorities does not replace creation sequences.

Domain checks: outcomes agree with setting type; direct values decode; rollout providers/versions exist; salts and precision are bounded; variants belong only to rollout rules; total weights do not exceed precision. The last two are cross-row invariants, not guaranteed by a basic FK/CHECK.

## Conditions

`fulcrum_conditions`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Internal row identity |
| `rule_id` | Id, foreign key | Parent rule |
| `logical_id` | Identity | Owner-local identity for diagnostics/editing |
| `evaluation_sequence` | Count | Positive short-circuit order |
| `handler_id` | Identity | Built-in/custom condition handler |
| `definition_version` | Count | Positive handler representation version |
| `attribute_path` | bounded text? | Handler-defined attribute selector when applicable |
| `operator_id` | Identity | Stable built-in/custom comparison identifier |
| `operand_payload` | Payload | Versioned condition envelope; explicit no-operand marker when operator needs none |

Constraints: FK rule ON DELETE CASCADE; unique `(rule_id, logical_id)` and `(rule_id, evaluation_sequence)`; positive version/sequence. The sequence unique index supports ordered loads; no duplicate rule-only index initially.

The envelope preserves operand types, comparison mode/version, regex dialect/flags and local schedule/timezone options. Compiled patterns are not stored. Domain validation checks required/forbidden operands, selectors, handler/operator compatibility and registered dependencies. Unknown custom handlers cannot be encoded as a fixed database enum.

## Variants

`fulcrum_variants`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Internal row identity |
| `rule_id` | Id, foreign key | Parent rollout rule |
| `logical_id` | Identity | Stable owner-local portable identity |
| `name` | text? | Display name |
| `allocation_sequence` | Count | Positive deterministic allocation order |
| `weight` | Count | Nonnegative bucket count |
| `value_payload` | Payload | Typed value, encrypted when required by owner policy |

Constraints: FK rule ON DELETE CASCADE; unique `(rule_id, logical_id)` and `(rule_id, allocation_sequence)`; positive sequence; nonnegative weight. The ordering unique index supports allocation loads.

Aggregate validation checks parent outcome is rollout, value type/nullability/protection, sum(weights) <= precision and accepted algorithm behavior. Do not require sum = precision: uncovered buckets fall through. Whether an empty/all-zero rollout deserves a warning belongs to diagnostics; do not silently invent positive allocations.

## Audit history

`fulcrum_audit_records`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Audit identity |
| `operation_id` | Id | Correlates inline or queued operation without requiring a queued-operation row |
| `scope_identity`, `setting_key` | bounded text | Safe identity snapshots surviving deletion |
| `setting_id` | Id? | Former/current incarnation as metadata, no cascading FK |
| `before_revision`, `after_revision` | Count? | Positive revisions when applicable; deletion may have no after revision |
| `actor_reference`, `action` | bounded text | Safe actor and operation classification |
| `reason` | bounded text? | Required by domain policy for privileged override |
| `record_version` | Count | Positive audit representation version |
| `metadata` | Payload | Allowlisted nonsecret metadata, not arbitrary before/after values |
| `occurred_at_us` | Instant | Commit-associated timestamp |

Indexes: `(operation_id)` and `(scope_identity, setting_key, occurred_at_us, id)` for correlated history. No FK from audit history to deletable definitions. Administrative retention is explicit; outbox cleanup does not remove audit history. A settings delete and its safe audit record commit atomically.

## Outbox

`fulcrum_outbox`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Stable event ID for consumer deduplication |
| `operation_id` | Id | Producer-operation correlation |
| `event_sequence` | Count | Nonnegative producer-assigned sequence within operation |
| `event_type`, `event_version` | Identity, Count | Stable envelope contract |
| `aggregate_identity`, `aggregate_revision` | bounded text?, Count? | Routing/projection metadata, not a deletable FK |
| `payload` | Payload | Owned, redacted event data |
| `status` | Identity | `pending`, `leased`, `delivered` or `dead_letter` |
| `available_at_us`, `created_at_us` | Instant | Dispatch timing |
| `attempts`, `lease_generation` | Count | Nonnegative attempts and fencing generation |
| `lease_owner`, `lease_until_us` | Id?, Instant? | Both present only while leased |
| `delivered_at_us` | Instant? | Present only when delivered |
| `last_error` | Payload? | Sanitized classified error, not raw provider output |

Constraints: unique `(operation_id, event_sequence)`; accepted status; positive event version; nonnegative counters; paired lease fields and status-consistent delivered fields. Indexes `(status, available_at_us, id)` for pending work and `(status, lease_until_us, id)` for expired leases. Retention index `(status, delivered_at_us, id)` only when cleanup volume justifies it.

Claim/acknowledge with conditional updates and generation checks so stale workers cannot mark another worker's lease complete. A lease cannot prevent a duplicate external delivery after acknowledgment loss; at-least-once remains the contract. Outbox event payloads are not permanent audit storage.

## Durable operations and targets

`fulcrum_operations`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Id, primary key | Stable operation identity/idempotency handle |
| `kind`, `payload_version` | Identity, Count | Import/export/other supported operation contract |
| `actor_reference` | bounded text | Reauthorizable identity, not credentials |
| `request_fingerprint` | Checksum | Detect reuse of ID with different input/options/scopes |
| `input_reference`, `input_checksum` | bounded text?, Checksum? | Immutable staged input for imports |
| `options_payload`, `preconditions_payload` | Payload | Validated intent and expected revisions |
| `status` | Identity | `queued`, `running`, `completed`, `failed`, `cancelled` or `partially_completed` |
| `cancel_requested` | Flag | Request distinct from terminal outcome |
| `progress_payload`, `result_payload` | Payload, Payload? | Versioned checkpoint summary and final safe receipt |
| `attempts`, `lease_generation` | Count | Nonnegative counters |
| `lease_owner`, `lease_until_us` | Id?, Instant? | Paired lease fields while running |
| `created_at_us`, `updated_at_us` | Instant | Operation timing |
| `finished_at_us` | Instant? | Terminal completion time |
| `last_error` | Payload? | Sanitized failure classification |

Constraints: positive payload version, nonnegative counters, accepted status, valid terminal/lease field shapes; imports require paired input reference/checksum. Public callers do not set actor references directly without authentication. An operation ID reused with a different fingerprint is a conflict, not a new run. An optional caller-token-to-operation-ID API can be added without inventing nullable-token uniqueness here.

Indexes `(status, updated_at_us, id)` for recovery/listing and `(status, lease_until_us, id)` for expired workers. Add actor-history indexes only for actual administrative query requirements. State-transition legality, takeover, authorization refresh and effect fencing require the operation protocol review; row shape checks alone do not enforce them.

`fulcrum_operation_scopes`: `operation_id` FK CASCADE, `scope_id` FK RESTRICT; composite primary key `(operation_id, scope_id)`, reverse index `(scope_id, operation_id)`. Supports explicit multi-scope intent without a magic all-tenants marker. Input settings must target only those authorized scopes. Empty/oversized target sets are validated before acceptance.

`fulcrum_operation_chunks`: `operation_id` FK CASCADE, `chunk_sequence` nonnegative Count, `input_checksum` Checksum, `receipt_payload` Payload, `committed_at_us` Instant; primary key `(operation_id, chunk_sequence)`. A chunk record denotes a committed chunk, not speculative progress. Insert it in the same transaction as its configuration effects and audit/outbox writes; retries verify checksum/receipt and skip completed effects. Atomic operations use one terminal transaction/checkpoint where applicable. Resource-limited staging manifest details remain D13 workflow refinement.

## Laravel migration integration

Fulcrum settings migrations are ordinary Laravel migrations with Fulcrum helpers. Laravel owns migration discovery, execution and its existing migration table. Do not create a separate Fulcrum migration table/runner/checksum registry or repurpose the operation tables as a migration ledger.

Scopes are explicit helper arguments within a migration; Laravel's migration record is per database/connection, not a Fulcrum per-tenant history. Helpers participate in the supplied migration transaction/connection and perform normal validation/protection checks. Resulting changes can produce audit records/outbox entries under the ordinary write contract, but audit records do not determine whether a migration has run.

Follow the framework's forward-only correction model; no custom rollback runner. Verify helper transaction participation and after-commit behavior during the framework integration experiment. Standalone applications can use domain builders without adopting another migration system. See [Laravel Rust migrations](https://laravel.com/rust/docs/migrations).

## Transactional invariants and deletion policy

All supported writers operate through validated domain commands. Conditional root revision updates and deterministic lock order serialize edits to a setting aggregate before child writes; group/import transactions acquire roots/scopes consistently. Revision and sequence exhaustion are errors, never wraparound. Concurrent sequence allocation must not use unprotected MAX+1. Administrative explicit replacement preserves validated imported ordering and advances allocators.

Database-enforced: primary/foreign keys, owner-local identity/order uniqueness, basic row-shape checks, scope/key uniqueness and scalar bounds. Transactionally enforced: allocation totals, parent outcome compatibility, registered codecs, protection consistency, authorization/immutability, revision preconditions, chunk effect/receipt atomicity and audit/outbox recording. Do not mislabel cross-row checks as database-enforced by the initial schema.

Delete a setting only through authorized domain operations; its rules/conditions/variants cascade together. Scope deletion is restricted. Audit, outbox and durable receipts retain identity snapshots independently. Avoid soft deletes initially; setting recreation receives a fresh incarnation and cannot reuse stale cache identity. Hard deletion does not imply ciphertext is erased from backups or retained exports; retention is a separate policy.

Loads obtain a coherent definition under the D10/D11 protocol; multi-query aggregate loading must not mix revisions. Do not add per-child revisions initially; root revision covers the whole aggregate. No cross-setting references inside conditions are promised until reference/cycle/schema behavior is explicitly designed.

## Review choices and tradeoffs

| Proposal | Benefit | Cost or remaining verification |
| --- | --- | --- |
| UUID text row IDs | Common mapping and fresh incarnation identity | Larger indexes than numeric/native binary IDs; benchmark before optimization |
| Epoch-microsecond instants | Exact cross-backend ordering and no SQL timezone/precision ambiguity | Less convenient manual SQL; conversion helpers and range checks required |
| Text payload envelopes | Consistent codec/version/numeric semantics | Application validation; limited ad hoc JSON indexing |
| Root revision and monotonic sequences | Coherent updates and deterministic ordering | Root contention for concurrent edits; bounded retry/conflict handling |
| Normalized ownership plus cascade | Clear cleanup and relational constraints | Aggregate joins; authorization still belongs in domain commands |
| Audit/outbox/operation tables | Durable review and recovery contracts | More migrations, retention and worker machinery |
| Explicit operational checkpoints | Resume without replaying committed effects | Requires carefully reviewed transaction/fencing protocol |

Before approval, review identifier/key/salt limits, exact equality mappings, UUID representation, epoch-microsecond storage, schema names, explicit outcome fields and operational ledger shape. Backend migrations and query plans must verify the packet after M1 is authorized. Remaining packets cover complete portable examples, import identity/remapping and runtime state diagrams; they are not implicitly settled by this table proposal.

## Database references

- [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html): row checks, ownership and uniqueness tools.
- [MySQL CHECK constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html): verify actual enforced capabilities of the selected version.
- [MySQL binary collations](https://dev.mysql.com/doc/refman/8.4/en/charset-binary-collations.html): exact-equality and trailing-space behavior need explicit mapping/tests.
- [SQLite datatypes](https://sqlite.org/datatype3.html): type affinity and available STRICT behavior require deliberate mappings.

Return to the [implementation plan](../implementation-plan.md#remaining-work-before-implementation).
