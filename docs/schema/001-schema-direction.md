# Persistence and portable schema direction

Status: direction recorded December 2, 2026; migration integration corrected December 3, 2026. Concrete database changes remain under maintainer review; this note is not blanket approval of the table packet. No implementation is authorized.

Use one canonical domain representation mapped to normalized Rust-owned relational storage and a versioned portable aggregate document. Neither representation depends on ORM classes or matching physical database IDs across installations.

Proposed configuration entities include explicit scopes, settings, rules and ordered conditions/variants. Their differences from PHP storage remain under review. Built-in audit, outbox and operations/checkpoint tables were removed from the baseline after the December 3 scope audit; external auditing uses provider/driver integration, and reliable outbox/resume enhancements need separate planning. Values belong directly to owners through versioned typed envelopes; relational identity/ordering/revisions remain queryable columns. These database changes are proposals still under review, not automatically necessary for Rust parity. Domain validation supplements database constraints.

Fulcrum settings migrations are ordinary Laravel migrations using Fulcrum helpers, tracked by Laravel's existing migration system/table. There is no separate Fulcrum migration ledger, runner or checksum mechanism. Standalone applications use the same builders through explicit code without a new migration framework.

Use one canonical full key within a scope. Group mapping cannot create a competing mutable identity. Distinguish physical row IDs, owner-local portable rule/variant identities and ordering sequences. Children inherit scope through parent ownership. Scope identity is explicit/non-null, including global versus opaque tenant identity, without requiring an application tenant-table foreign key.

Preserve registered type/version, nullability, default/protection policies, priority/tie-breaking, condition order, temporal/regex modes, and complete rollout algorithm/salt/precision/strategy/allocation metadata. A rule explicitly selects direct or rollout outcome. Canonical encoded payloads preserve numeric fidelity rather than relying on backend JSON number handling.

Portable documents identify their format/version and contain whole setting aggregates. Distinguish omitted fields, explicit value/null, redacted and supported encrypted envelopes. Redaction never supplies a replacement value. Destination revisions are local concurrency tokens, not source revisions copied from exports. Do not export compiled artifacts, cache entries, authorization capabilities, worker leases or physical ORM identifiers.

Use microsecond timestamp precision initially and reject unrepresentable higher-precision values rather than truncating. Exact SQL encodings require backend/framework verification. Foreign keys, unique identities/sequences and basic row checks complement domain validation of codecs, operators, allocation totals, schedules, authorization and immutability.

Review [tables, columns, constraints and indexes](002-tables-columns-constraints-indexes.md) before migrations. Complete portable examples and import identity/scope rules follow separately. Return to the [remaining-work register](../implementation-plan.md#remaining-work-before-implementation).
