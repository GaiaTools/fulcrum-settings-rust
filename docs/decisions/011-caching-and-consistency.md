# ADR 011 Caching and consistency

Status: accepted December 2, 2026.

## Decision

Separate evaluation-session lookup reuse, immutable definition/compiled-artifact caching, and final-result caching. Retain D06 session isolation. Cache definitions by identity and revision; leave final-result caching off by default and enable it only with known dependencies and freshness limits.

Default to fresh-definition selection: resolve the applicable tenant/global definition and current revision from the authoritative database, retrieve that exact revision from cache, and load/validate a coherent aggregate on a miss. Each evaluation pins its selected snapshot; concurrent commits do not restart it. Subsequent authoritative lookups observe committed updates. Replica lag cannot silently weaken this contract.

An explicitly configured bounded-staleness mode may cache revision/selection lookups with a documented permitted delay. It is a distinct consistency policy, not an implicit cache optimization.

Definition cache keys include application/store namespace, representation version, scope/setting identity, and definition revision. Identity distinguishes deletion/recreation. Slow old readers can populate only their own revision keys. After-commit invalidation/notifications improve efficiency and expiry cleans obsolete entries; successful invalidation is not the correctness mechanism in fresh-definition mode.

Selection freshness includes creation/deletion of tenant overrides, global fallback, and missing definitions. An explicit null tenant definition remains an override. Bounded-staleness mode must bound/invalidate cached absence and fallback decisions. Result caching retains requesting tenant identity even when the selected definition is global.

Final-result caching requires canonical typed dependency keys covering definition identity/revision, requested tenant/effective scope, subject/rollout identity, relevant attributes/request inputs, and resolver configuration/dependency versions where needed. Missing, null, integer 1, and string "1" remain distinct. Custom conditions declare dependencies and freshness constraints; unknown dependencies disable result caching. External membership changes require provider invalidation/versioning or an explicitly accepted freshness limit.

Expiration is bounded by maximum TTL, the next possible temporal transition, and external freshness limits. Consider rules that may become relevant later, not only the winner. Respect inclusive endpoints and never serve stale-while-revalidate results across known temporal boundaries. If safe expiry cannot be established, skip result caching.

Treat unavailable/malformed cache data as a miss and reload from authoritative storage. Authoritative-store failure is an operational error by default, not permission to serve expired data or return absence. Do not cache operational failures as ordinary results. Do not broadly share revealed plaintext or authorization decisions in result caches; D12 sets secret handling.

Coalesce concurrent definition misses. Distributed locks are optional efficiency mechanisms; correctness survives duplicate loaders or lock loss. Avoid mandatory cache tags or a mandatory backend. Never hold synchronous shared-state locks across awaited I/O.

## Consequences

- Authoritative revision selection retains a small database read but provides explicit cross-process freshness.
- Definition caching avoids repeated aggregate loading, validation, and compilation.
- Opt-in bounded staleness reduces database reads with an explicit delayed-update tradeoff.
- Result caching needs a complete dependency/freshness contract and is conservatively bypassed otherwise.
- Immutable revision keys avoid stale-reader overwrite races; invalidation failure does not corrupt fresh-definition selection.
- Silent stale serving, incomplete result keys, broadly cached plaintext, and invalidation-only correctness are rejected as defaults.

## Follow-up

Test concurrent mutation/load races, deletion/recreation, cross-process invalidation failures, tenant override creation/deletion, negative lookups, temporal boundaries, custom dependencies, provider freshness, cache failures, and authoritative-store outages. Verify backend serialization and lock capabilities independently. Decide concrete bounds/keys through implementation examples without weakening these contracts.

Return to the [implementation plan](../implementation-plan.md#d11-caching-and-consistency).
