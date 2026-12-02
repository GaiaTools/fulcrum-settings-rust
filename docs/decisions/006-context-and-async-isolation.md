# ADR 006 Context and async isolation

Status: accepted December 2, 2026.

## Context

Concurrent requests and jobs cannot share mutable current-user, current-tenant, or reveal state. External lookups require async I/O, while D04 requires deterministic ordering, short-circuiting, and propagation of encountered errors.

## Decision

Separate three lifetimes:

| State | Contents | Lifetime |
| --- | --- | --- |
| Shared engine | Immutable validated definitions, registered services, storage clients | Across requests |
| Evaluation context | Tenant, targeting subject, supplied attributes, request inputs, fixed evaluation time | Immutable within one evaluation |
| Evaluation session | Lookup results, diagnostics, deadline, cancellation state | Private to one evaluation |

Convenience scoping methods create new context or scoped handles rather than mutating the shared engine. Laravel adapters build defaults from authenticated subject and tenant resolution, then apply explicit overrides and freeze context. Distinguish unspecified from explicitly anonymous/global so intentional absence never falls back to ambient authentication. Targeting subject, tenant scope, and authorization identity remain separate; evaluating for a user does not grant their authority.

Evaluate rules and conditions in D04 order. Resolve external inputs lazily when reached; keep ordinary CPU comparisons synchronous. Reuse the first successfully resolved lookup value within the session. Do not speculatively evaluate other rules or conditions. Explicitly reached operations may use batching or bounded concurrency only when ordering, error behavior, and other agreed semantics are preserved.

Capture one evaluation time and one immutable ruleset snapshot. External lookups do not imply a transactionally consistent snapshot across services. Separate resolution calls create separate sessions by default; shared batch sessions require an explicit future API.

Use an overall deadline and bound resolver timeouts by remaining budget. Nested work inherits that budget. Cancellation stops owned asynchronous evaluation work without leaving detached tasks. Provider cancellation contracts must acknowledge that abandoning local work does not guarantee remote processing stops. Non-yielding CPU work requires its own resource limits rather than relying on async timeouts. Never hold a synchronous shared-state lock across an await.

Queue jobs carry minimal explicit context and create fresh execution sessions. Do not serialize live request objects, authorization capabilities, or sessions. Capture evaluation time when the job executes unless historical evaluation is explicitly requested. Nested evaluations inherit context/deadline by default and detect dependency cycles.

## Consequences

- Context isolation is explicit rather than dependent on worker cleanup.
- Immutable definitions are shareable; per-evaluation bookkeeping remains isolated.
- Lazy resolution avoids irrelevant I/O and errors from unreached conditions.
- Sequential lazy evaluation can cost latency compared with prefetching; optimize only after measuring without changing semantics.
- Eager whole-ruleset prefetch, speculative concurrent rule evaluation, and mutable ambient identity are rejected as defaults.
- Type signatures, trait bounds, and cross-request cache consistency remain D07 and D11 decisions.

## Follow-up

Verify interleaved requests/jobs, nested and anonymous evaluations, tenant overrides, fixed time/snapshot behavior, lookup reuse, deadlines, cancellation, cycle detection, and authorization separation. Review external resolver implementations for their cancellation and synchronization behavior.

Return to the [implementation plan](../implementation-plan.md#d06-context-and-async-isolation).
