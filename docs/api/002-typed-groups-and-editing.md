# Typed groups and editing API

Status: accepted December 2, 2026. Illustrative APIs are not compiled signatures. No implementation is authorized.

## Group reads

Use explicit typed structs and registration mapping fields to typed setting handles. Defer derive macros. `load_group::<G>(&context).await` returns a snapshot containing typed values, safe per-field provenance, evaluation time and relevant definition revisions. Access through methods such as `values()` performs no hidden I/O. Refresh or scope/subject changes require a new load.

Require every declared setting to exist and match its registered type. Nullable fields permit present null values, not absent settings. Return errors rather than partially populated groups. Collect independent definition/type errors where practical while preserving deterministic short-circuit/error behavior for external evaluation. Do not infer missing-definition fallbacks from Rust `Default`.

## Definition editing

Keep resolved snapshots separate from editors; provide no snapshot-save operation. An editor names explicit global/tenant scope and authorization actor, loads persisted definitions in that scope, and records explicit patches. Targeting subject and actor remain separate.

```rust
// Illustrative call shapes.
let mut edit = fulcrum
    .edit_group::<GeneralSettings>(&scope, &actor)
    .await?;
edit.set_default(&DASHBOARD_ENABLED, true)?;
edit.set_default(&SUPPORT_EMAIL, None)?;
let receipt = edit.commit().await?;
```

No operation means unchanged; setting `Some(value)` stores a concrete nullable value; setting `None` stores explicit null. Do not infer changes by comparing structs or require custom-type equality for editing. Secret contents need not be compared.

Setting a default changes only that default, leaving targeting rules intact. Rule replacement, deletion, renaming and assignment resets use explicit named operations. Typed readonly handles expose no ordinary write operations; dynamic restrictions still validate at commit.

Tenant editors cannot modify global fallback definitions implicitly. Create tenant overrides explicitly and expose copying a global definition as a separate named operation. Check concurrent override creation.

## Commit and concurrency

Validate proposed changes, reauthorize/check immutability, verify expected revisions/creation preconditions, and apply all changes atomically. Supply safe change metadata to configured providers/events without requiring built-in audit/outbox storage. By default check edited definitions; permit explicit revision preconditions for other settings on which an edit depends. Report structured conflicts without automatic merge or partial save.

Return a receipt with changed identities, new revisions and operation ID. Resolving a fresh group is a separate explicit operation rather than an implicit post-save evaluation.

## Tradeoffs and verification

Eager reads can load unused fields but provide predictable I/O. Separate read/edit workflows and explicit patches add verbosity while avoiding accidental persistence of targeted values. Atomic optimistic saves require conflict handling. Registration ergonomics, readonly-handle signatures, field ownership and receipts require consumer prototypes without weakening these contracts.

Verify null/missing/error cases, secrets, no hidden I/O, targeted versus default values, unchanged fields, readonly restrictions, scope/actor separation, explicit overrides, concurrent creation, revision preconditions and atomic failure. See [ADR 014](../decisions/014-typed-groups-and-migrations.md) and the [remaining-work register](../implementation-plan.md#remaining-work-before-implementation).
