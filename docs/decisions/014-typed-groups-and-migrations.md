# ADR 014 Typed groups and migration ergonomics

Status: accepted December 2, 2026.

## Decision

Use explicit typed structs/mappings for group reads, explicit change sets for definition writes, and versioned definition migrations over normal validated write operations. A contextually resolved value must never accidentally become a persisted default through saving a group snapshot.

Group loading is explicit, fallible, and async. Eagerly resolve declared fields under one evaluation context/time and a coherent set of definitions, preserving secret wrappers. Field access after loading performs no hidden I/O. Large-group callers may request explicit subsets. Refreshing or changing tenant/subject creates a new snapshot rather than mutating prior results. Coherent definition reads do not promise a transactional snapshot across independent external services.

Separate reading effective values from editing defaults, metadata, rules, and other configuration. Edits express named domain operations, leaving unrelated settings unchanged. Use explicit patches rather than automatic dirty tracking, avoiding required equality for custom types, secret comparisons, and inference from stale snapshots. Nullable patches distinguish no change, set value, and set null.

Readonly fields have no ordinary editing setter, with runtime constraints checked for dynamic definitions. D12 authorization/immutability remain enforced at commit. Group writes are atomic by default and check expected revisions for edited definitions, returning conflicts rather than partial saves. Tenant editors cannot modify a global fallback implicitly; tenant-override creation is explicit and checks concurrent creation. Do not automatically three-way merge.

Definition migrations are distinct from database schema migrations. Give each a stable unique identifier and recorded checksum, target explicit scopes, construct validated domain operations, enforce authorization/immutability/concurrency, and record completion transactionally with changes where supported. Completed migrations are no-ops on rerun; modified applied migrations cause checksum errors. Corrections use new migrations. Do not run migrations automatically during provider boot or ordinary requests.

Make destructive deletion, renaming, rule replacement, and assignment-reset operations explicit. Rollback is explicit where safe, checks revision/provenance, and refuses to overwrite later edits. Prefer forward corrective migrations for ordinary production recovery. Do not promise automatic reversal of all deletions or secret changes.

Begin without derive macros. Add generated conveniences only after explicit API consumer examples demonstrate repetitive work worth changing the one-crate starting point.

## Consequences

- Group reads have predictable I/O, errors, and context but may load unused fields.
- Explicit patches add verbosity while preserving persistence intent and avoiding accidental default changes.
- Atomic group edits require conflict handling.
- Migration checksums/ledgers improve repeatability but require explicit deployment orchestration.
- Magical lazy properties, whole resolved-group saves, automatic dirty tracking/merging, provider-boot migrations, and unconditional rollback are rejected as defaults.

## Follow-up

Compile workflows for typed and nullable fields, secrets, explicit subsets, readonly edits, rule/default distinction, scope switching, concurrent writes/override creation, idempotent migrations, checksum conflicts, and guarded rollback. Verify completion-record atomicity and explain exceptions before supporting a migration backend.

Return to the [implementation plan](../implementation-plan.md#d14-typed-groups-and-migration-ergonomics).
