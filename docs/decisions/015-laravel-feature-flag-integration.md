# ADR 015 Laravel feature flag integration

Status: accepted December 2, 2026.

## Context

Laravel's native feature flag contract retains initialized values and offers a custom store boundary. Fulcrum resolves context-sensitive definitions with revision-aware selection, targeted decision caching, and temporal expiry. Native extension points must be verified before claiming equivalent behavior. Laravel providers, persistence, commands, and queues do not depend on this optional adapter.

## Decision

Keep Fulcrum APIs authoritative. Offer an optional feasibility-gated native adapter with explicit flag-to-setting mappings and read-only support initially for non-nullable non-secret booleans. Rich values require later verification of types/serialization; secrets remain behind explicit authorized Fulcrum APIs.

Preserve tenant, subject, attributes, request inputs, anonymous/global distinctions, typed outcomes, encountered errors, winning provenance, and D11 configured freshness. Do not reconstruct context through hidden mutable global state. Require a supported explicit context bridge or defer integration if upstream lacks the needed information. Avoid duplicate selected-assignment events.

Caching is supported and desirable where correct. D11 distinguishes shared definition caching from opt-in decision caching. A native retained decision is acceptable only when it participates in equivalent context/dependency keys, revision invalidation, scope-selection changes, and expiry, or reliably delegates these controls to Fulcrum.

Decision dependencies include setting identity/revision, requesting tenant, effective scope, subject/rollout identity, relevant attributes, and external dependency versions/freshness contracts. Invalidation covers values, rules, conditions, rollouts, tenant-override creation/deletion, and dependency changes. Schedule boundaries constrain expiry. Per-user storage alone does not account for changing roles, attributes, rules, or time. No independently retained native result may bypass the agreed freshness policy.

Use normal Fulcrum validated/authorized APIs for mutations. Explicitly reject unsupported native activate/update/purge operations; do not ignore them or reinterpret purging as deleting definitions. Do not maintain a second authoritative configuration in native feature tables. Verify native initialization writes and memoization behavior; a read-only adapter cannot claim correctness if ordinary reads require incompatible mutation semantics.

Inspect upstream source and compile consumer examples during the approved experiment. Verify changing definitions, temporal boundaries, same subject IDs across tenants, anonymous contexts, batching, eager loading, repeated/native-memoized reads, errors, unknown mappings, types, and jobs. If contracts cannot be satisfied, defer the adapter and document direct usage rather than weaken engine guarantees.

## Consequences

- Consumers can gain native ergonomics where equivalent semantics are demonstrable.
- Context wiring and cache coordination add integration work and upstream coupling.
- Initial adapter scope is narrower than the complete Fulcrum API.
- A naive one-time initializer wrapper, hidden context, unsupported mutation no-ops, and uncoordinated native caching are rejected.
- Adapter feasibility remains unverified implementation work; accepting this decision does not assert upstream compatibility.

## Follow-up

Record tested framework versions, extension-point evidence, cache lifecycle behavior, and supported APIs. Include negative tests for initializer/default escape on errors and native cache staleness. Review any required scope change before release.

Return to the [implementation plan](../implementation-plan.md#d15-laravel-feature-flag-integration).
