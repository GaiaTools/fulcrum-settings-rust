# ADR 017 Feature combinations and public stability

Status: accepted December 2, 2026.

## Decision

Publish one crate with a useful standalone default: typed/dynamic settings, validated rules/built-in comparisons, explicit context/extensions, both rollout strategies, in-memory storage, JSON portability, native temporal types, and Rust regex. Do not enable Laravel, database drivers, Permission, Holidays, or PCRE2 automatically.

Optional features add Laravel integration, explicit database drivers, Permission, Holidays, additional formats/compression, PCRE2, and native flags only after D15 feasibility verification. Exact feature names await manifest review. Permission implies necessary Laravel support; Holidays does not inherently require Laravel. Allow multiple SQL drivers in one build and select configured connections explicitly.

Keep features additive under Cargo unification. Compiled availability, provider registration, and enabled behavior are separate. Feature activation must not silently register routes, run migrations, reveal secrets, reinterpret regex patterns, or change business-day semantics. Definitions requiring unavailable integrations fail validation.

Test default, minimal/no-default, individual integrations/backends, multiple database drivers, important interactions, all supported features, external consumer examples, and documentation. Check disabled dependencies are actually excluded. All-features alone is insufficient. Begin with core tests on Linux/macOS/Windows and real backend/durable-operation tests on Linux; document native/platform requirements rather than assuming every target supports every integration.

Declare one crate-wide MSRV/edition after verifying the supported dependency graph, including Laravel's toolchain requirements. Test the MSRV and current stable; do not silently raise MSRV in a patch release. Announce increases under the published compatibility policy rather than promising separate feature-specific MSRVs initially.

Minimize public surface: private validated fields, invariant-preserving builders, stable error codes, non-exhaustive errors where evolution warrants it, and intentional extension traits. Avoid exposing ORM/dependency internals unnecessarily. Trait signatures and required methods are expensive compatibility contracts. Do not mark every domain enum non-exhaustive indiscriminately.

Use a documented 0.x feedback period: breaking changes in a new minor, compatible supported behavior/APIs in patches, and migration guidance for breaks. Before 1.0, review external usage, traits, combinations, and failure behavior. Optional supported features are public contracts, not semver exemptions.

Version crate API, schema, portable documents, rollout algorithms, event envelopes, and job payloads independently. Code-compatible updates must not silently reshuffle assignments, reinterpret comparisons, or invalidate queued work. Verify registry name availability rather than claiming a proposed name is reserved.

## Consequences

- Core-only consumers avoid framework/native integration costs; Laravel users select features explicitly.
- Additive capabilities compose without implicit semantic changes.
- A feature/platform/backend matrix costs CI effort but prevents default/all-feature blind spots.
- One MSRV simplifies support even if isolated core code could compile on an older compiler.
- Small public APIs preserve evolution options while requiring deliberate consumer ergonomics.
- Unannounced behavioral changes, patch-level MSRV surprises, mutually exclusive driver defaults, and optional-feature stability exemptions are rejected.

## Follow-up

Verify dependency compatibility and exact feature graph, edition/MSRV, backend versions, architectures, registry name, and CI matrix before publishing supported combinations. Compile consumer examples and review semver/data migration policies before stabilization. No implementation is authorized by accepting this direction.

Return to the [implementation plan](../implementation-plan.md#d17-feature-combinations-and-public-stability).
