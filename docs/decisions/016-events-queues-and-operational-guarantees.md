# ADR 016 Events queues and operational guarantees

Status: accepted direction December 2, 2026; narrowed by maintainer scope review December 3, 2026. The prior built-in audit/outbox/operation-ledger requirements were assistant-originated additions and are deferred rather than PHP parity.

## Parity baseline

Preserve settings loading/saving/resolution and selected-variant notifications through Laravel Rust event integration, with safe owned payloads. Keep diagnostics bounded and redact secrets. Notification failure after a commit must not imply a configuration rollback.

Use Laravel's existing queues, worker lifecycle, retries, failure reporting and context handling for queued imports/exports. Do not introduce Fulcrum job storage, worker leases, scope-target tables or checkpoint tables as prerequisites for these existing workflows. Inspect actual framework behavior before making delivery promises. Queued execution is not proof of exactly-once effects or resumable progress.

PHP imports batch records within one enclosing transaction. Preserve the distinction between batching and durable partial commits. The PHP import job explicitly leaves batch idempotency unimplemented; do not advertise a persistent retry/resume guarantee as existing parity.

## Auditing integration direction

The maintainer requests an audit provider/driver boundary so a separate auditing package can own persistence and support different drivers. Fulcrum should supply safe change metadata, not hard-code its own audit table, retention or delivery engine. This is a user-directed integration direction rather than an implemented PHP audit subsystem. No audit package or driver is created by this decision.

Review the provider contract, Laravel integration, transaction participation and failure policy separately. Do not promise atomic external auditing when the provider does not support it. No secret values, reusable credentials or unrestricted targeting context belong in audit metadata.

## Deferred enhancements

Transactional event outboxes, guaranteed replay of committed notifications, persistent business-operation ledgers, resumable chunk commits, custom fencing/leases, durable exposure analytics and delivery deduplication require separate Laravel-aligned planning. They are not baseline requirements for a quality Rust port. Preserve selected-assignment events; a separate exposure product is not implied.

## Follow-up

Review framework event timing, retry/failure behavior, context isolation, import transactions, safe notifications and optional auditing drivers. Compare any future enhancement against Laravel queues/batches/events before proposing custom infrastructure. See the [full parity/scope audit](../reviews/2026-12-03-parity-and-scope-audit.md) and [implementation plan](../implementation-plan.md#d16-events-queues-and-operational-guarantees).
