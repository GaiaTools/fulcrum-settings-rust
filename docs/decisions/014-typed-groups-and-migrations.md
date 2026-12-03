# ADR 014 Typed groups and migration ergonomics

Status: accepted December 2, 2026; migration integration corrected by maintainer December 3, 2026. This correction supersedes the proposed separate migration ledger/runner.

## Decision

Use explicit typed structs/mappings for group reads and explicit change sets for definition writes. Fulcrum settings migrations are ordinary Laravel migrations that call Fulcrum helpers over validated domain operations. A contextually resolved value must never accidentally become a persisted default through saving a group snapshot.

Group loading is explicit, fallible, and async. Eagerly resolve declared fields under one evaluation context/time and a coherent set of definitions, preserving secret wrappers. Field access after loading performs no hidden I/O. Large-group callers may request explicit subsets. Refreshing or changing tenant/subject creates a new snapshot rather than mutating prior results. Coherent definition reads do not promise a transactional snapshot across independent external services.

Separate reading effective values from editing defaults, metadata, rules, and other configuration. Edits express named domain operations, leaving unrelated settings unchanged. Use explicit patches rather than automatic dirty tracking, avoiding required equality for custom types, secret comparisons, and inference from stale snapshots. Nullable patches distinguish no change, set value, and set null.

Readonly fields have no ordinary editing setter, with runtime constraints checked for dynamic definitions. D12 authorization/immutability remain enforced at commit. Group writes are atomic by default and check expected revisions for edited definitions, returning conflicts rather than partial saves. Tenant editors cannot modify a global fallback implicitly; tenant-override creation is explicit and checks concurrent creation. Do not automatically three-way merge.

Use Laravel's existing migration files, discovery, runner, migration table, connection selection and transaction facilities. Fulcrum supplies helpers for settings/rules/conditions/variants, not a migration subsystem. Do not add a Fulcrum migration tracking table, runner, checksum registry, per-scope execution ledger or migration-specific operation jobs. Scopes are explicit arguments to helper calls inside an ordinary migration; Laravel tracks the migration once per database/connection rather than once per tenant. Existing/new-tenant provisioning is application orchestration, not an implicit Fulcrum migration runner.

Helpers validate definitions and enforce applicable authorization, immutability and concurrency protections. Use the migration transaction/connection rather than independently committing helper changes. Audit records describe resulting configuration changes without substituting for Laravel migration history. Verify transaction participation and after-commit work against the selected Laravel version/database. Do not run migrations automatically during provider boot or requests.

Make deletion, renaming, rule replacement and assignment resets explicit helper operations. Follow Laravel Rust's forward-only migration model: corrections/undo operations use a new normal Laravel migration, with applicable revision/protection checks. Do not implement a custom down/rollback system or promise automatic restoration of deleted/secret data. Standalone consumers may call the same domain builders directly; no separate migration framework is introduced for them.

Begin without derive macros. Add generated conveniences only after explicit API consumer examples demonstrate repetitive work worth changing the one-crate starting point.

## Consequences

- Group reads have predictable I/O, errors, and context but may load unused fields.
- Explicit patches add verbosity while preserving persistence intent and avoiding accidental default changes.
- Atomic group edits require conflict handling.
- Laravel owns migration execution/history; Fulcrum adds only domain helpers and ordinary change auditing.
- Magical lazy properties, whole resolved-group saves, automatic dirty tracking/merging, provider-boot migrations, and unconditional rollback are rejected as defaults.

## Follow-up

Compile workflows for typed/nullable fields, secrets, subsets, readonly edits, rule/default distinction, scope switching and concurrent writes. Verify ordinary Laravel migrations can call helpers on the migration transaction, record normal migration history, enforce protection policies and emit change records only for committed effects. Test forward corrections and standalone builder usage without a Fulcrum migration ledger/runner.

Reference: [Laravel Rust migrations](https://laravel.com/rust/docs/migrations).

Return to the [implementation plan](../implementation-plan.md#d14-typed-groups-and-migration-ergonomics).
