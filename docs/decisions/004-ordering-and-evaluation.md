# ADR 004 Ordering and evaluation semantics

Status: accepted December 2, 2026.

## Decision

Evaluate rules by ascending numeric priority, preserving the PHP convention that lower numbers take precedence. Within a priority group, use a persisted sequence assigned on creation and preserved through export/import. Editing retains the sequence; deleting and recreating assigns a new position. Sequence assignment must be stable under concurrent creation and validation must prevent ambiguous ordering within a setting. Do not rely on timestamps, incidental database order, or regenerated database IDs.

Configure tie-breaking per setting:

- First match, the default: the first matching rule producing a candidate wins.
- Prefer false: the first false candidate wins; if none exists, use the first candidate.
- Prefer true: the first true candidate wins; if none exists, use the first candidate.

Boolean preference policies require non-nullable boolean settings. Reject them for other types. Preference operates only within the earliest priority group producing candidates; it never overrides a higher-priority result. Stop at the first preferred candidate, or after exhausting the group when only nonpreferred candidates exist.

A rule produces a candidate when its time bounds permit evaluation, all conditions match, and it supplies a direct value or an assigned rollout variant. Conditions are ANDed with short-circuiting; an empty list matches. Time bounds are inclusive and use one fixed evaluation time throughout resolution.

Direct values and rollouts are alternative rule outcomes; reject definitions containing both. Missing rollout identifiers and uncovered buckets produce no candidate, allowing evaluation to continue. An explicit null direct value is a candidate for a nullable setting. If no rule produces a candidate, use the setting default according to its validated definition.

For boolean rollouts, preference compares the actual assigned variant value. Only the winning result supplies the selected rule/variant provenance. Examining a losing candidate must not emit an exposure or selected-assignment event. D16 defines the full event contract.

Encountered evaluation errors propagate rather than becoming nonmatches or defaults. Unreached rules do not affect the result. Normal diagnostics describe actual execution and skipped work. Any exhaustive explanation mode must be separate and must not alter production results or emit assignment events.

## Consequences

- First-match remains efficient and deterministic.
- Boolean preferences can require additional rule evaluations, external lookups, and error handling.
- Persisted ordering adds storage and import validation requirements.
- Prefer-false is not a global emergency-disable policy; higher-priority candidates retain precedence.
- Implicit truthiness, lower-priority preference overrides, timestamp ordering, and silent error fallback are rejected.

## Follow-up

Test truth tables for every policy, tied creation order, priority boundaries, empty conditions, inclusive time bounds, direct and rollout candidates, missing identifiers, uncovered buckets, explicit nulls, and encountered versus unreached errors. Verify losing candidates do not emit selected-assignment events. Exact time representations, distribution invariants, storage schema, and event delivery remain D09, D08, D10, and D16 concerns respectively.

Return to the [implementation plan](../implementation-plan.md#d04-ordering-and-evaluation-semantics).
