# ADR 008 Deterministic rollouts

Status: accepted December 2, 2026.

## Decision

Make assignment a deterministic, versioned calculation without hidden randomness or a requirement to persist per-subject assignments. Equivalent identifiers, effective salts, algorithm versions, precision, distribution strategies, and ordered allocations produce equivalent buckets/variants across supported platforms and languages.

Default to the existing unsigned CRC32 calculation over the exact bytes of `identifier + ":" + salt`, modulo precision. Do not trim, case-fold, or normalize Unicode implicitly. Follow unsigned behavior matching current 64-bit PHP rather than platform-dependent signed results from 32-bit PHP.

An explicit rollout identifier takes precedence over the evaluation context's targeting subject identifier. No identifier means no assignment. `"0"` is valid; an explicitly supplied empty identifier is invalid. Anonymous callers can supply stable session identifiers. Adapters translate identifier sources into explicit context; evaluation does not generate random identities or stringify arbitrary objects.

Persist an explicit salt for new rollouts, generated once at definition creation. Imported PHP rollouts preserve their effective salt, including materializing the setting-key fallback so later renames do not reshuffle users. Salt changes are explicit assignment-reset operations. Shared salts may intentionally correlate assignments. Do not silently add tenant identity to hash input; callers may explicitly namespace identifiers.

Use integer bucket allocations with default precision 100,000, equivalent to 0.001% increments. Precision must be positive and within a documented supported bound. Weights are nonnegative, zero-weight variants are permitted, and their sum must not exceed precision. Percentage builders convert exactly or return validation errors rather than silently rounding or normalizing. Unallocated buckets yield no candidate and continue under D04; they are distinct from an explicit false variant.

Retain weighted contiguous allocation as the default and the PHP stratified permutation as an alternative. Preserve variant order explicitly across persistence and interchange, not through regenerated database IDs. Both strategies allocate exact numbers of buckets, not guaranteed exact percentages of real users.

Identifier, salt, precision, algorithm, variant ordering, and allocation-boundary changes can change assignments. Expanding one enabled variant into an uncovered remainder can retain existing enabled assignments; arbitrary multi-variant edits do not promise this. Do not add persistent sticky assignments initially.

Persist stable algorithm/strategy identifiers and versions, including custom implementations. Replacement implementations under an existing identifier must preserve its contract. Use overflow-safe arithmetic and explicit precision limits. CRC32 bucketing is not a security boundary against callers controlling identifiers; authorization remains separate.

## Consequences

- Existing compatible PHP assignments can continue in Rust through explicit metadata and golden vectors.
- Persisted salts/order avoid accidental reshuffling caused by renames or imports.
- Partial rollouts compose with lower-priority rules and defaults.
- Integer allocations reject percentages unrepresentable at the chosen precision.
- Hash compatibility, versioning, and permutation invariants require dedicated tests.
- Hidden random identity, automatic allocation normalization, implicit tenant hashing, and persistent stickiness are rejected as defaults.

## Follow-up

Require PHP/Rust vectors for Unicode, high-bit CRC32 values, salts, custom precisions, and assignment boundaries. Property-test valid ranges and determinism; exhaustively check representative permutation domains and allocation counts. Specify precision bounds and exact arithmetic before implementation. Document all assignment-affecting edits and verify that exported/imported definitions preserve relevant metadata.

Return to the [implementation plan](../implementation-plan.md#d08-deterministic-rollouts).
