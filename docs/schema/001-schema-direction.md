# Persistence and portable schema direction

Status: accepted December 2, 2026. Concrete table definitions and portable document examples remain separate review packets. No implementation is authorized.

Use one canonical domain representation mapped to normalized Rust-owned relational storage and a versioned portable aggregate document. Neither representation depends on ORM classes or matching physical database IDs across installations.

Database entities include explicit scopes, settings, rules, ordered conditions/variants, outbox, operations and definition-migration records. Audit history has independent access/retention rather than depending on outbox cleanup. Values belong directly to owners through versioned typed envelopes; relational identity/ordering/revisions remain queryable columns. Domain validation supplements database constraints.

Use one canonical full key within a scope. Group mapping cannot create a competing mutable identity. Distinguish physical row IDs, owner-local portable rule/variant identities and ordering sequences. Children inherit scope through parent ownership. Scope identity is explicit/non-null, including global versus opaque tenant identity, without requiring an application tenant-table foreign key.

Preserve registered type/version, nullability, default/protection policies, priority/tie-breaking, condition order, temporal/regex modes, and complete rollout algorithm/salt/precision/strategy/allocation metadata. A rule explicitly selects direct or rollout outcome. Canonical encoded payloads preserve numeric fidelity rather than relying on backend JSON number handling.

Portable documents identify their format/version and contain whole setting aggregates. Distinguish omitted fields, explicit value/null, redacted and supported encrypted envelopes. Redaction never supplies a replacement value. Destination revisions are local concurrency tokens, not source revisions copied from exports. Do not export compiled artifacts, cache entries, authorization capabilities, worker leases or physical ORM identifiers.

Use microsecond timestamp precision initially and reject unrepresentable higher-precision values rather than truncating. Exact SQL encodings require backend/framework verification. Foreign keys, unique identities/sequences and basic row checks complement domain validation of codecs, operators, allocation totals, schedules, authorization and immutability.

Review [tables, columns, constraints and indexes](002-tables-columns-constraints-indexes.md) before migrations. Complete portable examples and import identity/scope rules follow separately. Return to the [remaining-work register](../implementation-plan.md#remaining-work-before-implementation).
