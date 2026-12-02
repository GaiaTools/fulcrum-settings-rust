# ADR 016 Events queues and operational guarantees

Status: accepted December 2, 2026.

## Decision

Separate durable configuration-change/privileged-operation metadata, outgoing notifications, best-effort evaluation diagnostics, explicit experiment exposures, and pre-write validation. Notification listeners observe committed changes; post-commit listener failure must not imply rollback. Pre-write validation is a separate fallible operation.

For database-backed writes, validate/authorize, mutate configuration/revision, and record safe audit metadata plus an outgoing event envelope in one transaction. After commit, an outbox dispatcher delivers pending events and records progress. Include stable event/operation IDs, setting/scope identity, revision, timestamp, and safe actor metadata, not secret payloads or unrestricted targeting context. Custom/in-memory stores disclose their actual durability; do not claim unavailable transactional guarantees.

Promise at-least-once durable delivery. Consumers deduplicate event IDs and handle revision order, older messages, and gaps. Do not promise global delivery ordering or exactly-once external effects. Audit persistence can be atomic with a mutation while downstream notification is delayed. Define retention, retry, monitoring, and dispatch behavior during implementation.

Resolution diagnostics describe actual calls, cache status, and winning provenance; keep them bounded, best-effort, and optionally sampled. Selected-assignment notifications concern only winning rollouts. Cache hits retain provenance without claiming rule execution occurred again. Experiment exposure is an explicit application action when using/presenting the experience, not an automatic count of every evaluation. Accept exposure idempotency keys; durable analytics delivery is opt-in with explicit write/retention costs.

Use durable queues for imports, exports, and important operations. Persist operation requests before acknowledging acceptance and bridge queue submission through an outbox or equivalent durable mechanism. Payloads contain operation identity/version, explicit target scope, immutable input reference/checksum, relevant expected revisions, actor/service identity references, and options. Do not serialize reusable authorization grants or live request/session state. Recheck authorization at execution and defined long-running commit boundaries.

Record stable operation identity/progress for idempotent delivery and resume. Retry transient failures with bounded backoff; validation, authorization, and revision conflicts are not automatically retryable. Duplicate delivery must not repeat completed mutations. Chunked imports resume committed checkpoints under D13. Export retries retain operation identity and expose only completed artifacts. Do not silently apply old imports against newer revisions. Use external provider idempotency where available without universal exactly-once claims.

During shutdown, stop accepting work and allow bounded active completion. Cancellation rolls back uncommitted atomic imports, retains committed chunks with interrupted status, hides incomplete exports, and leaves unacknowledged outbox work retryable. It cannot undo committed transactions. Operation status distinguishes completed, failed, cancelled, and partial completion.

## Consequences

- Outbox and operation ledgers add schema, dispatch, cleanup, and monitoring work but survive post-commit process loss.
- Diagnostics do not add a durable database write to every evaluation.
- Explicit exposures add application work but clarify experiment meaning.
- Jobs and consumers must handle duplicates and revision conflicts.
- Exactly-once external effects, global delivery order, process-local durable work, automatic exposure on every read, and misleading post-commit rollback errors are rejected.

## Follow-up

Test crash points before/after commit, dispatch/ack loss, duplicate delivery, revision order/gaps, cache-hit diagnostics, losing assignments, exposure keys, queue-submission gaps, authorization revocation, resumable imports/exports, cancellation, shutdown, and redaction. Inspect upstream event/queue semantics against these requirements. Define operation leases, ownership, durable progress transitions, retention, and event-envelope versioning before shipping.

Return to the [implementation plan](../implementation-plan.md#d16-events-queues-and-operational-guarantees).
