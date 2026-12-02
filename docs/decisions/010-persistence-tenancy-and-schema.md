# ADR 010 Persistence tenancy and schema

Status: accepted December 2, 2026.

## Decision

Use an independent Rust-owned relational schema and portable PHP/Rust interchange. Sharing database infrastructure does not imply shared Fulcrum tables. Do not initially promise live compatibility with PHP's schema, polymorphic identifiers, encryption envelopes, or invalidation mechanisms.

Treat a setting and its rules, conditions, and variants as one scope-owned aggregate. Resolve a tenant definition first and use the global definition only when the tenant definition is absent. Do not implicitly merge tenant and global rules. Explicit null is an override; invalid tenant data is an error, not permission to fall back. Writes name their scope explicitly and never modify a global definition merely because a tenant read used fallback. Global-only and administrative cross-tenant operations require explicit APIs.

Organize persistence around scopes, settings, rules, conditions, and variants. Store owner-specific typed values directly with their owning setting/rule/variant using a common versioned representation rather than PHP class-name polymorphism. Keep validated domain definitions independent of ORM models. Structured operands/values require application validation; relational ownership requires foreign keys.

Use one canonical setting key unique within its scope. Groups organize/qualify keys without adding a competing identity. Enforce explicit case-sensitive semantics consistently across supported databases. Represent global and tenant scopes explicitly with non-null unique scope identities rather than relying on nullable tenant columns in unique indexes. Settings are unique by scope and key; children inherit scope through parent ownership rather than duplicated mutable tenant fields.

Preserve stable rule/variant sequence metadata and logical identifiers required for portable continuity. Enforce parent ownership and deletion behavior through database constraints. Exact columns, foreign keys, indexes, and type encodings require schema review before implementation.

Validate and authorize logical mutations, enforce immutability, update the aggregate atomically, and increment its revision. Publish invalidation/events only after commit. Use optimistic concurrency for administrative saves against an expected revision; report conflicts rather than silently overwrite. Read coherent aggregates through appropriate transactions or revision-checked retry so definitions cannot combine incompatible revisions of related records.

Target PostgreSQL, MySQL, and SQLite with real backend-specific integration tests. Verify uniqueness, collation, timestamp precision, transactions, concurrency, and constraints. Enable and verify SQLite foreign-key enforcement. Preserve validated configurable table names and connections. Keep database schema, package, and portable document versions separate. Timestamp storage must preserve D09's supported precision.

## Consequences

- Rust can evolve independently with stronger ownership and integrity constraints.
- PHP configuration transfer uses explicit interchange/synchronization rather than automatic shared tables.
- Whole-definition overrides can duplicate configuration but avoid hidden inheritance.
- Structured values simplify ownership at the cost of arbitrary SQL inspection/query convenience.
- Revision conflicts require caller handling but prevent silent lost updates.
- Supported databases require independent verification rather than SQLite-only tests.
- Shared live tables, implicit rule merging, nullable-scope uniqueness assumptions, and last-write-wins edits are rejected as defaults.

## Follow-up

Review concrete schema/index proposals and scope identity encoding; test concurrent create/update/delete, fallback, explicit null, invalid tenant definitions, aggregate read consistency, imports, cascades, and configurable identifiers. D11 settles revisions and cache invalidation; D12 settles secrets/authorization details; D13 settles portable representations.

Return to the [implementation plan](../implementation-plan.md#d10-persistence-tenancy-and-schema).
