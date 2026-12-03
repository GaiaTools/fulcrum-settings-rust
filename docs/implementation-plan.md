# Fulcrum Settings Rust implementation plan

**Scope audit December 3, 2026:** [Feature parity and scope audit](reviews/2026-12-03-parity-and-scope-audit.md) distinguishes PHP parity, Rust adaptations, behavioral differences, user-directed extensions and assistant-originated additions across all 17 decisions. Earlier accepted-direction labels do not make additions parity requirements. Built-in audit persistence, outbox and operation/resume infrastructure are outside the parity baseline; concrete amendments and the remaining database design need review. Auditing should integrate separate providers/drivers rather than hard-code Fulcrum storage. Do not implement from the prior expanded baseline.

Status: 17 design directions recorded; D14 migration and D12/D13/D16 operational scope corrected December 3, 2026. Concrete database proposals remain under review. Updated December 3, 2026. Implementation has not been authorized; the remaining gates are listed under [Remaining work before implementation](#remaining-work-before-implementation).

Fulcrum Settings for Rust will provide Fulcrum's settings and feature-management capabilities through APIs designed for Rust. Preserve the useful domain concepts and intentional behavior of the PHP package while using types, ownership, explicit context, and asynchronous I/O to improve correctness and usability.

This plan authorizes no implementation or dependency experiments. D01–D17 and their linked architecture decision records are accepted direction. Exact signatures, schemas, limits, and dependency feasibility still need evidence before the affected implementation is stabilized. Illustrative names/layouts are not finalized public APIs.

## Agreed direction

- Develop in [GaiaTools/fulcrum-settings-rust](https://github.com/GaiaTools/fulcrum-settings-rust), independently of the PHP repository. Keep releases, CI, dependencies, and documentation separate.
- Start with one published Fulcrum Settings crate. Separate core behavior and optional integrations through internal modules and Cargo features. Do not vendor dependencies or create a package family in this repository.
- Support standalone consumption by default, including an in-memory store and JSON portability. Keep Laravel, database drivers, external integrations, and PCRE2 optional; features add capabilities without silently changing semantics.
- Maintain independent Rust tables with portable PHP interchange. Do not promise shared live PHP/Rust tables or encryption-envelope compatibility.
- Cache definitions by immutable identity/revision with authoritative selection by default; make cross-evaluation decision caching opt-in with complete context dependencies and safe expiration.
- Separate resolved group snapshots from definition edits. Use validated patches, explicit scopes, revision checks, and atomic aggregate/group operations.
- Preserve existing events and queued imports/exports using Laravel facilities. Audit persistence integrates separate providers/drivers. Outbox delivery, persistent operation ledgers, resumable chunk commits and custom worker infrastructure are deferred new functionality, not parity requirements.
- Fulcrum settings migrations use ordinary Laravel migrations and Fulcrum helpers. Reuse Laravel execution/history; do not add a separate Fulcrum migration ledger, runner, checksum registry or rollback system.
- Preserve functionality, while reconsidering each API in the context of Rust. Avoid mechanical translation of PHP classes, reflection, mutable global context, and framework machinery.
- Use Spatie Holidays for broad holiday coverage. Exact Yasumi country/subdivision equivalence is not a release requirement. Document provider limitations and keep the resolver replaceable.
- Exclude the Spatie Laravel Settings migration command. It serves PHP applications adopting Fulcrum and is not needed in the Rust package.
- Defer Telescope and Horizon adapters. Retain events, tracing hooks, and queue integration that can support future adapters.
- Keep the potential Modules for Laravel Rust project, working abbreviation MLR, entirely separate. Fulcrum must not depend on its completion.
- Review this plan before starting implementation. Release dates and performance claims will follow evidence rather than estimates made before the design is settled.

## Product principles

Taylor Otwell's Laravel Rust introduction emphasizes expressive APIs, deliberate reconsideration of familiar functionality, and correctness enforced by the language. Apply those principles to Fulcrum:

1. Make common operations readable, with a small public API and useful errors.
2. Represent valid domain states explicitly. Validate dynamic input before converting it into executable definitions.
3. Use compile-time guarantees where application code supplies types; retain runtime validation for database records, external inputs, and custom handlers.
4. Separate immutable definitions from per-evaluation context. Shared state must be safe under concurrent requests and jobs.
5. Keep CPU-only comparisons synchronous where practical; await storage and external services at explicit boundaries.
6. Make secrets difficult to expose accidentally through debugging, serialization, tracing, and exports.
7. Keep extension points usable without macros. Consider generated conveniences only after the underlying API is sound.
8. Optimize measured workloads without sacrificing deterministic behavior or understandable contracts.

Do not carry forward a PHP mechanism simply because the PHP implementation needs it. For example, Rust structs can replace runtime property discovery, and explicit context can replace worker cleanup of mutable resolver state. Familiar concepts should survive even where implementation and syntax change.

## Functional scope and parity matrix

The baseline is the PHP repository at commit `a68dbbfcef9259db47ea84a3c1241ad3e61aebcd`. Source code and tests determine existing behavior; documentation and configuration claims must be checked against actual implementations. Later PHP features require explicit additions to the matrix.

| Capability | Rust target | Acceptance evidence |
| --- | --- | --- |
| Settings resolution | Key lookup, defaults, active checks, groups, source/provenance | Missing keys, explicit null, false values, and fallback tests |
| Built-in types | Boolean, integer, float, string, array, JSON, native date/time equivalents | Boundary and round-trip cases; compatibility treatment of PHP type aliases |
| Custom types | Replaceable validation and conversion contracts | Example consumer-defined type; invalid registrations and values |
| Typed settings groups | Eager resolved snapshots; separate definition editors and explicit patches; atomic revision-checked saves | No accidental persistence of targeted values; nullable patch, readonly, secret and concurrent-save cases |
| Rules | Ascending priority, first-match/prefer-false/prefer-true tie policies, inclusive bounds, AND conditions, alternative direct/rollout outcomes | Stable portable ordering, boolean-only preferences, errors versus nonmatches, uncovered rollout fallthrough |
| Comparisons | String, numeric, date, version, segment, boolean, null, and schedule operators | Every PHP operator classified as preserved or deliberately changed |
| Targeting | Subject attributes, custom attributes, segments, geography, user agent, date/time | Missing versus null, custom handlers, and resolver failure cases |
| Geographic resolver | Default IP-only result and custom-provider extension | No claim of built-in geolocation data; explicit request inputs |
| User-agent resolver | Device, browser, OS, versions, and bot classification | Representative current behavior and documented intentional changes |
| Rollouts | CRC32 bucketing, configurable precision, identifier resolution, salts, weighted and stratified distribution | Cross-language vectors and distribution invariants |
| Multi-tenancy | Tenant overrides, global fallback, grouped lookups, relationship isolation | Concurrent requests, jobs, imports, and cache isolation |
| Persistence | Explicit scopes, Rust-owned schema, directly owned values, rules/conditions/variants, proposed revisions and configurable tables/connections; all schema changes remain under review | PostgreSQL/MySQL/SQLite constraints, coherent reads, atomic writes and scope isolation |
| Caching | Revision-keyed definitions, authoritative selection, explicit bounded-staleness mode and opt-in dependency-keyed decisions | Fallback/absence changes, race resistance, temporal/external freshness, no shared plaintext |
| Immutability | Protected writes/deletes and authorized explicit overrides | Every mutation path, including imports and migrations |
| Masking and encryption | Redacted reads, deliberate reveal, encrypted storage policy | Authorization and secret-leak tests |
| Laravel settings migrations | Ordinary Laravel migrations calling fluent Fulcrum helpers for settings/rules/conditions/variants; existing Laravel runner/history | Helper transaction participation, protection checks, framework-tracked execution and forward corrections |
| Data portability | JSON, CSV, XML, YAML, SQL; gzip; supported import/export options | Format round trips, malformed inputs, and dialect limits |
| Commands | Get, set, list, import, export, migration generation | Typed parsing, exit status, tenant/group selection, interactive and scripted use |
| HTTP portability | Optional authorized routes, validation, responses, and any supported forms | Access control, upload validation, error and download behavior |
| Jobs | Queued imports/exports and queue configuration | Retries, idempotency, context propagation, shutdown behavior |
| Events | Existing lifecycle/resolution/assignment notifications via Laravel; optional external auditing provider direction | Framework event timing, context isolation and redaction; no built-in durable-delivery ledger |
| Permission integration | Optional Spatie roles/permissions as segments | Role-or-permission matching and relevant scope/guard behavior |
| Holidays | Optional Spatie holiday adapter | Representative national, regional, observed-day and unsupported-year cases |
| Native feature flags | Optional Laravel Rust adapter if its contract supports Fulcrum semantics | Context and freshness proof before committing to integration |
| Module integration | Future adapter boundary only | Deferred until separate MLR design and API exist |
| Telescope and Horizon | Deferred | No initial-release dependency or parity claim |
| Spatie Settings migration | Excluded | No Rust command or dependency required |

Inventory the exact operators, commands, configuration options, exceptions, contracts, and events before implementation. Configuration alone does not establish that a storage backend is already supported. Do not promise a standalone Redis settings backend merely because a PHP configuration entry names one.

## Dependency audit and selection

Upstream availability was reviewed December 1, 2026. Existence of a package does not establish API compatibility, supported platforms, or a working combination of versions.

| PHP dependency or facility | Rust direction | Status and next check |
| --- | --- | --- |
| Illuminate contracts/database/support | `laravel-rust` behind Laravel integration | Official framework; verify provider, models, transactions, migrations, and service lifetimes |
| Spatie Permission | `spatie-laravel-permission` | Official Spatie port; verify required role and permission operations |
| Laravel Pennant | Laravel Rust built-in feature flags | Comparable facility; integration semantics need a focused experiment |
| Yasumi | `spatie-holidays` | Selected direction for broad coverage; document regions, date conversion, and year limits |
| Cron expression | `croner` candidate | Verify PHP five-field syntax, aliases, day matching, and due-time semantics |
| Carbon and DateTime | Jiff and Laravel Rust time APIs | Native replacement; preserve agreed serialized values rather than object APIs |
| PCRE matching | Rust regex by default; optional explicit PCRE2 dialect | D05 accepted; verify binding capabilities, resource controls and supported platforms |
| JSON/CSV/XML/YAML/gzip | Maintained Rust libraries | Select based on format compatibility, maintenance, licensing, and input limits |
| Symfony Finder/reflection | Explicit Rust registration | Runtime PHP class discovery does not transfer |
| Framework cache/encryption/events/queues/HTTP | Laravel Rust facilities | Validate each integration against pinned upstream versions |
| Spatie Package Tools | Optional development aid | Upstream port exists; adopt only if it meaningfully simplifies the package |
| Telescope/Horizon/nWidart Modules | Deferred | No initial substitute package or speculative adapter |

Use ordinary external Cargo dependencies. Choose an MSRV and edition after verifying the supported Laravel Rust release and the feature combinations we promise. Laravel and Spatie are early Rust offerings, so maintain a tested version matrix and recheck assumptions before fixing dependency constraints.

PHP tooling maps to Rust unit/integration/doc tests, Laravel package tests, rustfmt, Clippy, coverage tooling, and dependency/advisory checks. No PHP tooling should become a runtime Rust dependency.

## Package organization and feature boundaries

Proposed internal organization, subject to API review:

```text
src/
  lib.rs
  settings/
  rules/
  targeting/
  rollout/
  context/
  storage/
  cache/
  portability/
  integrations/
    laravel/
    permission/
    holidays/
tests/
  fixtures/
  integration/
examples/
docs/
```

The accepted default is a useful standalone engine: typed/dynamic settings, validated built-in comparisons, context/extensions, both rollout strategies, in-memory storage, JSON, native temporal types, and Rust regex. No Laravel, SQL driver, Permission, Holidays, or PCRE2 dependency is enabled by default.

Proposed optional feature names include `laravel`, explicit database drivers, `permission`, `holidays`, format features, `pcre2`, and feasibility-gated `native-flags`. Permission implies required Laravel capabilities; Holidays does not inherently require Laravel. Multiple database drivers may coexist with explicit runtime connection selection. Validate exact names and graph against actual dependencies before publishing.

Compilation makes a capability available; registration configures it; explicit application/definition choices activate behavior. Enabling a feature must not silently register public routes, run migrations, reveal values, change regex dialects, or reinterpret business days. Definitions requiring unavailable capabilities fail validation.

The core should not import framework request, authentication, ORM, or container types. Laravel translates those into Fulcrum context and trait implementations. Disable Laravel dependency defaults and enable only required framework features, following its package guidance.

Begin with explicit typed APIs and registration. A procedural derive macro requires a separate proc-macro crate; defer it unless review establishes that the ergonomic benefit warrants changing the one-crate starting point. Do not create empty integrations, placeholder crates, or unimplemented public APIs to suggest completeness.

## Difficult design decisions

All 17 directions below are accepted and linked to numbered architecture decision records. Verification evidence remains work to complete before affected contracts stabilize. Reopen accepted direction only when evidence exposes a conflict or feasibility issue, documenting the proposed change rather than silently weakening a guarantee. Proposed type names are illustrative.

### D01 Compatibility boundaries

**Status:** Settled December 2, 2026. See [ADR 001](decisions/001-compatibility-boundaries.md).

**Question:** Which observable PHP behaviors are contracts, and which are incidental implementation behavior?

**Decision:** Provide comparable functionality and agreed domain behavior using Rust-native APIs and implementation. Preserve intentional semantics for valid supported definitions and equivalent context. Review PHP bugs, ambiguity, unsafe behavior, and coercions rather than automatically reproducing them. Document and test meaningful differences; support narrow explicit import conversions where justified. Do not introduce a general PHP emulation mode initially.

**Verification and refinement:** A reviewed behavior matrix covering defaults, missing/null distinctions, errors, aliases, serialization, ordering, and invalid inputs. Record each divergence with an example and migration guidance. API syntax compatibility is not a goal.

### D02 Typed and dynamic settings

**Status:** Settled December 2, 2026. See [ADR 002](decisions/002-typed-and-dynamic-settings.md). Exact API signatures remain subject to consumer-example review.

**Question:** How can typed application code coexist with database-defined settings and custom types?

**Decision:** Provide typed setting handles and a validated dynamic interface over one engine. Check persisted definitions against registered types at runtime, including custom type identity. Use structs/enums for input shape and validate domain constraints before constructing executable definitions. Distinguish missing settings, nullable values, type mismatches, invalid data, and operational failures. Defaults apply to absence, not errors. Custom types use stable identifiers and explicit portable codecs. Start with signed 64-bit integers and finite 64-bit floats; exact decimals use a dedicated type.

**Verification and refinement:** Consumer examples for booleans, optional values, typed groups, custom money types, and mismatched registrations. Verify accepted integer/finite-float limits and refine public error types. Compiler checks cannot guarantee the validity of persisted external data.

### D03 Rule construction and validation

**Status:** Settled December 2, 2026. See [ADR 003](decisions/003-rule-construction-and-validation.md).

**Question:** Which invalid rules should be impossible through Rust APIs and which require validation at runtime?

**Decision:** Use typed condition constructors and ordinary fallible builders to produce validated, encapsulated definitions. Dynamic input passes through the same domain validation before evaluation. Collect independent errors with stable codes and field paths, without exposing secrets. Keep persistence and authorization checks at the relevant boundaries. Use typestate selectively only when its benefit justifies complexity. Exact domain policies remain decisions in their respective sections.

**Verification and refinement:** Examples for every operator family and negative tests for bad ranges, unknown condition types, incompatible values, and unsupported operators. Define validation errors at the exact field/path that failed.

### D04 Ordering and evaluation semantics

**Status:** Settled December 2, 2026. See [ADR 004](decisions/004-ordering-and-evaluation.md).

**Question:** What makes evaluation deterministic when priorities tie or conditions fail?

**Decision:** Evaluate priority groups in ascending numeric order using a persisted creation-order sequence within each group. Support per-setting first-match (default), prefer-false, and prefer-true policies; boolean preferences require non-nullable boolean settings. A candidate in a higher-priority group prevents lower-priority evaluation. Conditions use short-circuiting AND; empty conditions match; time bounds are inclusive against one evaluation time. Direct values and rollouts are alternative outcomes. Unassigned rollouts produce no candidate. Encountered errors propagate; only the winning result supplies assignment provenance.

**Verification and refinement:** Small truth tables and source-derived cases, including errors versus ordinary non-matches. Verify that ordinary diagnostics follow actual execution and any separate exhaustive mode preserves results and event rules.

### D05 Comparison compatibility

**Status:** Settled December 2, 2026. See [ADR 005](decisions/005-comparison-compatibility.md).

**Question:** How much PHP casting, version comparison, and regex syntax should Rust accept?

**Decision:** Use explicit typed operands and boundary conversions rather than evaluator coercion. Strings are case-sensitive without implicit normalization; booleans require booleans. Preserve exact integers, allow only exact integer-to-float conversions, and reject non-finite or lossy numeric input. Missing attributes do not match even negated comparisons; incompatible present types cause validation/evaluation errors. Preserve PHP-style ordering for existing version operators. Default to Rust regex with an explicit optional PCRE2 dialect subject to feasibility verification. Invalid definitions are rejected and encountered execution failures propagate. Use typed dates and inclusive ranges; reject reversed bounds.

**Verification and refinement:** Vectors for PHP truthiness, numeric strings, large numbers, prerelease versions, null, empty arrays/objects, invalid patterns, and execution limits. Verify that invalid imported rules are rejected rather than silently changing meaning.

### D06 Context and async isolation

**Status:** Settled December 2, 2026. See [ADR 006](decisions/006-context-and-async-isolation.md).

**Question:** What context is fixed for one evaluation, and what may a resolver fetch asynchronously?

**Decision:** Share immutable definitions and services; pass immutable explicit context and keep execution state private to each evaluation. Explicit subject/tenant overrides take precedence over adapter defaults, distinguishing unspecified from explicitly anonymous/global. Resolve external data lazily in deterministic order, reuse successful lookup results within the session, and use a fixed clock/ruleset snapshot. Propagate deadlines/cancellation without detached evaluation tasks. Separate targeting identity from authorization identity. Jobs create fresh sessions and nested evaluations inherit context/deadlines with cycle detection.

**Verification and refinement:** Interleaved requests/jobs for different tenants, nested evaluations, cancellation, and scoped overrides. Verify lazy async boundaries with synchronous comparisons, deadline propagation, bounded permitted concurrency, lookup reuse, and cancellation cleanup.

### D07 Extension traits and ownership

**Status:** Settled December 2, 2026. See [ADR 007](decisions/007-extension-traits-and-ownership.md).

**Question:** How do custom handlers compose without exposing excessive generics or unnecessary allocations?

**Decision:** Publish small capability-specific traits. Use runtime trait objects for registered integrations and generics for typed values/codecs. Keep synchronous work synchronous and use explicit boxed futures at dynamic async boundaries without requiring consumer macros. The engine owns shared providers, borrowing context per call, with thread-safety bounds where sharing requires them. Preserve structured errors and keep implementation traits private.

**Verification and refinement:** External example implementations of type, condition, segment, holiday, tenant, geo, cache-context, bucket, and distribution contracts. Verify consumers can implement supported extensions without macros or framework access.

### D08 Deterministic rollouts

**Status:** Settled December 2, 2026. See [ADR 008](decisions/008-deterministic-rollouts.md).

**Question:** Which assignments must remain identical across languages and versions?

**Decision:** Preserve versioned unsigned CRC32 bucketing and weighted/stratified distribution. Use explicit stable identifiers, persisted salts and variant order, integer weights, and positive bounded precision (100,000 by default). Preserve imported PHP effective salts; no implicit tenant hashing or normalization. Allow partial allocation to fall through under D04. Guarantee unchanged assignments for unchanged algorithm inputs, document reshuffling changes, and defer persistent stickiness.

**Verification and refinement:** PHP/Rust golden vectors for normal and custom precision, Unicode, salts, high-bit hashes, boundary buckets, and both strategies. Use property tests for bijection and exact allocated bucket counts. Version algorithm changes; no silent reshuffling of existing users.

### D09 Dates schedules and holidays

**Status:** Settled December 2, 2026. See [ADR 009](decisions/009-dates-schedules-and-holidays.md).

**Question:** How are instants, local dates, recurring windows, and calendar availability represented?

**Decision:** Distinguish instants, dates, recurring local times, and durations using native Jiff types and an injected clock. Store instants in UTC; resolve zones from condition, evaluation configuration, then UTC. Use strict documented parsing, inclusive bounds, explicit overnight windows, and wall-clock recurring schedules with documented DST behavior. Start with verified five-field minute-level cron semantics. Use replaceable Spatie holiday calendars with explicit country/region selection and reported coverage errors. Preserve weekday-only business-day behavior and require safe temporal result-cache expiry.

**Verification and refinement:** DST gap/fold tests, year boundaries, observed holidays, representative regions, invalid regions, and unavailable years. Broad coverage is accepted; exact Yasumi equivalence is not required. Verify reported unavailable-calendar errors propagate distinctly from ordinary non-holidays.

### D10 Persistence tenancy and schema

**Status:** Settled December 2, 2026. See [ADR 010](decisions/010-persistence-tenancy-and-schema.md).

**Question:** Is the Rust schema independent, or must PHP and Rust operate on the same database?

**Decision:** Own an independent Rust schema with portable PHP interchange, not shared live tables. Use explicit scopes, whole-definition tenant overrides, normalized ownership, database-enforced constraints, transactional aggregate writes, revision-based optimistic concurrency, and coherent reads. Keep domain types separate from ORM models, preserve configurable tables/connections, and verify PostgreSQL/MySQL/SQLite independently.

**Verification and refinement:** Schema proposal and SQL backend matrix for supported PostgreSQL/MySQL/SQLite configurations. Review direct value ownership, independent schema identities and portable PHP conversion boundaries. Test concurrent writes and migrations, not only SQLite behavior.

### D11 Caching and consistency

**Status:** Settled December 2, 2026. See [ADR 011](decisions/011-caching-and-consistency.md).

**Question:** What can be cached without returning another context's result or stale scheduled values?

**Decision:** Cache immutable validated definitions by identity/revision and default to authoritative definition selection with a fixed evaluation snapshot. Make bounded staleness explicit and final-result caching opt-in. Require complete typed dependency keys and safe expiration boundaries or bypass result caching. Invalidation optimizes rather than establishes fresh-definition correctness. Preserve tenant fallback, use after-commit invalidation, and propagate authoritative-store failures rather than silently serving expired configuration.

**Verification and refinement:** A consistency model covering read-after-write, ruleset snapshots/revisions, stampede protection, concurrent invalidation, cache failure fallback, and sequential jobs. Never hold a synchronous lock across awaited I/O.

### D12 Masking encryption and immutability

**Status:** Settled December 2, 2026. See [ADR 012](decisions/012-masking-encryption-and-immutability.md).

**Question:** How do redaction, storage encryption, authorization, and write protection interact?

**Decision:** Separate masking, encryption, authorization, and immutability, with secret-setting defaults enabling redaction and encrypted persistence. Use typed secret wrappers, explicit actor-authorized reveal/export, versioned authenticated encryption through providers, and controlled key rotation. Protect the whole immutable definition with narrowly scoped authorized overrides and metadata-only auditing. No global reveal/force flags or automatic CLI privilege; no shared plaintext caches or placeholder secrets on import.

**Verification and refinement:** Threat-focused tests for logs, errors, events, cache values, exports, jobs, and authorization failures. Verify accepted key rotation, override auditing, and operation-specific authorization through concrete provider/API designs. Rust cannot prevent an explicitly authorized consumer from copying revealed plaintext; document that boundary accurately.

### D13 Portability formats and import transactions

**Status:** Settled December 2, 2026. See [ADR 013](decisions/013-portability-and-import-transactions.md).

**Question:** What is the canonical portable document, and what guarantees survive each format?

**Decision:** Define one versioned neutral model with JSON as reference encoding and loss-aware YAML/XML/CSV/SQL adapters plus gzip. Validate/authorize every import through domain writes; parse only a documented generated SQL subset rather than executing uploads. Preserve missing/null/redacted/value distinctions and stable identities. Use explicit insert/upsert/skip and scope-replacement policies. Preserve atomic imports with processing batches; durable resumable partial commits are deferred new functionality. Redacted exports are not complete backups and placeholders never replace secrets.

**Verification and refinement:** Bidirectional supported-format fixtures, per-dialect SQL policy, bounded decompression and upload sizes, XML parser limits, and transaction/cancellation tests. Verify atomic default imports and explicit chunk commits with recoverable partial results. Anonymization must specify treatment of targeting data and secrets, not merely descriptions.

### D14 Typed groups and migration ergonomics

**Status:** Settled December 2, 2026; migration integration corrected by maintainer December 3, 2026. See [ADR 014](decisions/014-typed-groups-and-migrations.md).

**Question:** How do loading, dirty tracking, saving, readonly fields, and migrations work without reflection or magical property access?

**Decision:** Load typed groups as explicit eager snapshots with coherent definitions/context. Separate resolved values from editable definitions; use explicit patches and nullable-change states rather than automatic dirty tracking. Group writes are atomic with scope/expected-revision checks. Settings migrations are ordinary Laravel migrations using Fulcrum helpers and Laravel's existing runner/tracking; no separate ledger, checksum registry or rollback system. Helpers use the migration transaction/connection and normal validated writes; forward corrections follow Laravel. Defer derive macros pending demonstrated benefit.

**Verification and refinement:** Complete consumer workflows for groups/patches, concurrent saves, readonly fields and scope switching; ordinary Laravel migrations invoking helpers with framework history/transactions, destructive operations and forward corrections. Keep derive macros deferred unless a later reviewed change demonstrates their benefit.

### D15 Laravel feature flag integration

**Status:** Settled December 2, 2026. See [ADR 015](decisions/015-laravel-feature-flag-integration.md), including native/Fulcrum cache coordination.

**Question:** Can native Laravel Rust flags expose live contextual Fulcrum decisions correctly?

**Decision:** Keep an optional feasibility-gated read-only native adapter, initially for explicit mappings to non-nullable non-secret boolean settings. Preserve Fulcrum context, errors, provenance, and configured freshness. Native decision caching is allowed only when coordinated with Fulcrum's complete dependency keys, revision invalidation, scope selection, and expiry. Reject unsupported mutations and defer the adapter if upstream cannot satisfy these contracts; direct Fulcrum APIs remain authoritative.

**Verification and refinement:** A focused spike covering changing rules, time transitions, tenants, rich values, batching, and unsupported mutation methods. If upstream cannot support correct integration, document the limitation and use Fulcrum directly rather than shipping misleading behavior. Review any resulting scope change before release.

### D16 Events queues and operational guarantees

**Status:** Recorded December 2, 2026; narrowed by December 3 scope review. See [ADR 016](decisions/016-events-queues-and-operational-guarantees.md).

**Question:** When are events observable, and what happens during retries, process shutdown, or failure?

**Decision:** Preserve existing events and queued imports/exports via Laravel. Use safe metadata and a provider boundary for a separate auditing package/driver. Built-in auditing, outbox dispatch, persistent operation/checkpoint tables, custom leases and durable exposure/resume guarantees are deferred enhancements. Review actual framework event/job behavior rather than treating new infrastructure as parity.

**Verification and refinement:** Event ordering and redaction tests, import/export idempotency, job context serialization, retries/backoff, authorization lifetime, cancellation, and graceful shutdown. Verify Laravel event/queue integration and optional audit-provider contracts without inventing durable replay/exactly-once guarantees.

### D17 Feature combinations and public stability

**Status:** Settled December 2, 2026. See [ADR 017](decisions/017-feature-combinations-and-public-stability.md).

**Question:** What is the smallest useful install, and which combinations are supported?

**Decision:** Publish one crate with a useful standalone default and additive optional integrations. Separate compiled availability from registration and enabled behavior. Test minimal/default/individual/interacting/all-feature builds, supported SQL backends and platform coverage. Declare one verified crate-wide MSRV, minimize public implementation exposure, and independently version persistent contracts. Use a documented 0.x feedback period with breaking changes in minor releases, stable patches, and migration guidance before 1.0.

**Verification and refinement:** Minimal/no-default build, each supported integration and backend, all compatible features, documentation builds, and a consumer fixture. Decide the crate name after checking registry availability. Optional integrations must not silently alter core semantics.

## Cross-language specification and fixtures

Keep language-neutral fixtures in this repository with a versioned schema, origin PHP commit, input definitions/context, fixed clock, expected result, provenance, and expected errors. Include rollout assignment vectors and supported import/export examples.

Arrange a PHP-side runner in the independently maintained PHP repository when implementation work is approved. Pin fixtures by release or commit; avoid moving remote fixtures in CI. No monorepo, Git submodule, or runtime PHP dependency is required. Fixture synchronization should be an explicit reviewed update.

Fixtures define agreed behavior, not automatic fidelity to every PHP edge case. Approved Rust divergences need separate expectations and explanation. Add independent invariant tests so two implementations cannot validate the same incorrect assumption merely by agreeing.

## Delivery milestones

| Milestone | Deliverables | Exit criteria |
| --- | --- | --- |
| M0 Plan review | Accepted D01–D17, reconciled scope and remaining-work register | Design directions accepted; maintainer reviews outstanding gates and separately authorizes M1; no implementation or experiments yet |
| M1 Inventory and experiments | Exact parity inventory, external consumer API examples, dependency/MSRV/feature matrix, schema/portable-format proposals, framework/holiday/cron/flag/encryption experiments | Evidence for foundational contracts; reviewed API/data designs; explicit feasibility disposition of native flags and PCRE2; no production API stability claim |
| M2 Settings and rules | Validated domain model, typed/dynamic reads, built-in comparisons, errors, custom handlers, in-memory store | Operator fixtures and external extension example pass; no production database required |
| M3 Targeting and rollouts | Context, default resolvers, Permission/Holidays adapters, both rollout strategies | Async isolation, calendar cases, and deterministic vectors/invariants pass |
| M4 Persistence and cache | Laravel provider, explicit scopes/constraints/revisions, schema migrations, supported databases, tenancy, secrets/immutability, reviewed cache protocol and external audit integration boundaries | Transactions, isolation, concurrent writes, secret handling, authoritative selection, fallback changes meet reviewed contracts without mandatory operational ledgers |
| M5 Complete workflows | Typed snapshots/editors, Laravel migration helpers, commands, HTTP portability, formats, Laravel jobs/events, optional audit-provider integration and native flags if proven | Complete user workflows plus crash/retry/cancellation tests; adapter limitations explicitly reviewed; no silent atomicity or authorization downgrade |
| M6 Release candidate | Documentation, examples, quality checks, benchmarks, packaging and upgrade guidance | Release checklist passes; maintainer reviews API and remaining limitations before publishing |

The order can adapt to dependency findings, but each vertical slice must include its public behavior, tests, documentation, and error paths. Do not accumulate placeholder integrations for a final cleanup phase.

## Verification and quality requirements

- Unit tests for domain behavior and every operator; compile-fail tests only for intentional public type guarantees.
- Property tests for rollout ranges, determinism, permutation behavior, and serialization invariants.
- Integration tests against each promised SQL backend and relevant cache capabilities.
- Concurrent request/job tests for tenant, user, group, reveal, clock, and cache isolation.
- Fuzz or adversarial input tests for parsers, imports, regex boundaries, nested definitions, and compressed input.
- Consumer examples that compile outside the crate and demonstrate custom types/resolvers and Laravel setup.
- Documentation tests, rustfmt, Clippy, dependency/license/advisory review, package-content inspection, and MSRV checks.
- Feature-matrix coverage for the minimal install, individual optional integrations, supported backends, and compatible combinations. All-features alone is insufficient.
- Benchmarks for cold/warm reads, rule/condition counts, rollout throughput, tenant volume, large imports, concurrent external resolvers, allocations, and latency. Record hardware/data/configuration; establish budgets after measuring. Do not reuse Laravel framework speed claims as Fulcrum claims.

Coverage helps find gaps but is not the sole quality target. Prioritize failure behavior, invariants, isolation, and realistic consumer workflows over tests that merely repeat implementation details.

## Documentation and release readiness

Before the first stable release, publish installation and feature-selection guidance, typed/dynamic settings examples, targeting/operator reference, rollout continuity guarantees, custom extension examples, tenancy/cache behavior, secrets/authorization guidance, migration and portability instructions, queue/event semantics, and troubleshooting.

Publish the tested framework/dependency/backend/MSRV matrix, holiday coverage limitations, PHP interoperability promises and deliberate differences, and deferred integrations. Keep Telescope, Horizon, and MLR out of the supported-feature list until real adapters exist.

Use independent Rust semantic versions under D17: during 0.x, breaking changes require a new minor release and migration guidance; patch releases preserve supported APIs/behavior. After 1.0, apply the published stable semver contract. Review extension trait compatibility, error evolution, defaults, MSRV changes, and behavioral guarantees, not only compilation. Independently version database schema, portable documents, rollout algorithms, events, and job payloads. Library updates must not silently reshuffle subjects or reinterpret persisted definitions/work.

Declare one crate-wide verified MSRV and test it with current stable Rust. No silent patch-level MSRV increases. Begin with core tests on Linux/macOS/Windows and real database/durability tests on Linux, documenting native integration requirements and architecture/backend versions actually verified. Review registry name availability, edition, license/notices, repository metadata and package contents before publication.

Brand the package as Fulcrum Settings for Rust and describe Laravel support without suggesting official Laravel ownership. The separate Modules for Laravel Rust project follows its own branding and trademark review.

## Review checklist

- [x] Accept D01–D17 and record their rationale in individual ADRs.
- [x] Confirm one published crate, standalone default, and additive optional integrations.
- [x] Confirm independent Rust persistence and portable PHP interchange.
- [x] Confirm broad holiday coverage, deferred Telescope/Horizon/MLR, and excluded Spatie Settings migration.
- [x] Confirm explicit Rust semantics with documented PHP differences rather than blanket emulation.
- [x] Confirm SQL/platform coverage direction and a verified single-MSRV policy.
- [ ] Review the remaining-work register and intended M1 outputs.
- [ ] Separately authorize M1 inventory, consumer prototypes, and dependency experiments.
- [ ] Review M1 evidence before committing to production APIs/schema and implementing affected integrations.

## Remaining work before implementation

The architectural directions are settled. The rows below are refinements and evidence gates, not a request to repeat all 17 decisions. No production Rust code, Cargo manifest, schema migrations, dependency installation, or experiments have been added. The next authorization would cover M1 only; implementation remains pending.

### Review gates

Consumer API review has accepted [typed lookup](api/001-typed-lookup.md), [typed groups/editing](api/002-typed-groups-and-editing.md), and [custom types/async providers](api/003-custom-types-and-async-providers.md): explicit lookup outcomes, required defaults, eager complete snapshots, separate scoped editors, atomic patches, stable custom identities/codecs, explicit custom comparisons and borrowed async provider calls. R02's reviewed contract direction is settled; exact registration/signature/error designs and examples still require compilation and refinement during M1.

The [schema direction](schema/001-schema-direction.md) records the prior discussion with the December 3 migration correction. The [table packet](schema/002-tables-columns-constraints-indexes.md) and [ERDs](schema/003-relationships.md) retain only configuration proposals under review. Operational storage proposals were removed from baseline; the integration diagram shows framework/provider boundaries instead. No blanket approval of remaining database changes is inferred. Settings migrations reuse Laravel; concrete SQL mappings, constraints, limits and operational protocols remain unverified.

| ID | Remaining question or evidence | Accepted constraints | Output and timing |
| --- | --- | --- | --- |
| R01 | Exact parity inventory and intentional PHP divergences | D01/D02/D05: comparable capabilities, strict Rust types, explicit conversions | Operator/command/config/event inventory plus approved fixture expectations before affected engine behavior |
| R02 | Public API shapes and ownership ergonomics | D02/D03/D06/D07/D14: typed/dynamic interfaces, validated builders, borrowed context, boxed async boundaries, snapshots versus patches | Consumer examples for typed/custom/nullable/secret values, extensions, groups, and async errors during M1; review before API commitment |
| R03 | Dependency versions, Cargo graph, MSRV, edition, backend/platform versions and architectures | D17: standalone default, additive features, one verified MSRV, Linux/macOS/Windows core and real Linux backend tests | Compiled compatibility matrix during M1; registry name availability before packaging |
| R04 | Concrete schema, scope encoding, canonical key/group mapping, IDs, indexes, sequence assignment and snapshot loading | D04/D08/D10: deterministic order, whole-definition overrides, independent tables, revisions and constraints | Reviewed schema/index/transaction proposal; backend constraint/concurrency evidence before persistence implementation |
| R05 | Portable document and custom payload schema, conversion rules, CSV layout, generated SQL subset, redacted markers | D02/D05/D08/D09/D13: typed fidelity, explicit dialects, assignment metadata, no arbitrary SQL execution or placeholder secrets | Representative documents, PHP conversion map and round-trip fixtures during M1/data-format design; review before parser implementation |
| R06 | Native flag extension-point feasibility | D15: complete context, coordinated cache/revision/expiry, explicit mappings, supported read-only behavior | Upstream source review plus consumer experiment; ship only if proven, otherwise defer as accepted |
| R07 | PCRE2 binding capability and resource controls | D05: explicit optional dialect; no fallback reinterpretation | Compatibility/resource/platform experiment; review a scope adjustment if required capabilities are unavailable |
| R08 | Cron dialect details, timestamp precision, timezone-data version behavior, supported calendar limits | D09: five fields, minute matching, strict zones/DST policy, inclusive precise bounds | Syntax/temporal specification, compatibility vectors and provider evidence before temporal integration stabilization |
| R09 | Encryption provider/envelope, owner binding, key management, secret codec lifetime and authorizer integration | D12: explicit privilege, authenticated encryption, no shared plaintext, protected whole definitions | Provider capability experiment and threat-focused API review before secrets persistence/reveal implementation |
| R10 | Definition selection/cache-key encoding, next-transition calculations and provider freshness metadata | D06/D11/D15: authoritative default, fixed snapshots, complete dependencies, opt-in decisions | Concrete cache protocol and race/expiry tests before result caching or native adapter support |
| R11 | Laravel event/queue behavior and separate auditing provider/driver integration | Corrected D12/D13/D16: no built-in audit/outbox/operation ledger; no inferred resumable partial commits | Framework capability and provider contract review; new reliability subsystems need separate planning |
| R12 | Precision bounds, parser/decompression/depth limits, deadlines, recursion, concurrency and staging budgets | D03/D06/D08/D13: validated bounded work, no silent rounding or partial-mode switch | Proposed defaults/configurability and adversarial tests during affected slice; do not promise invented performance thresholds |
| R13 | Laravel migration helper transaction/connection integration, group transaction policy and forward-correction workflow | Corrected D14: existing Laravel runner/history, explicit helper scopes, no separate ledger/checksum/rollback subsystem | Ordinary framework migration examples, transaction/protection checks and standalone builder use before helper implementation |
| R14 | External PHP fixture runner and supported legacy interchange boundary | D01/D10/D13: separate repos, pinned fixtures, no runtime PHP, no shared live tables | Plan coordinated PHP runner/format work separately; do not promise bidirectional compatibility with unmodified PHP tooling where its format lacks metadata |

R01–R05 and R08–R09 require concrete proposals or prototypes during M1. R06/R07 are optional-integration feasibility gates. R10–R13 must be resolved before their slices stabilize; their operational invariants are already accepted. R14 may require separately coordinated PHP repository work. New evidence that conflicts with an ADR requires a documented amendment and review.

### Proposed next review sequence

1. Confirm the consolidated plan and authorize the bounded M1 inventory/prototype work, without authorizing a production implementation.
2. Review a small consumer API packet: typed/dynamic lookup, null/missing/error handling, secret access, custom async provider, and group snapshot/edit examples.
3. Review the persistence and portable-document proposals together so scope/key/type/order/salt identities agree across both representations.
4. Review dependency feasibility and supported versions, including native flags, PCRE2, cron and encryption provider limitations.
5. Approve the first production vertical slice only after the relevant evidence and contracts are concrete. Revisit additional slices at their evidence gates rather than requiring every operational tuning value up front.

### Deferred work remains separate

Built-in audit storage, event outbox dispatch, operation ledgers, resumable partial commits and custom queue/lease infrastructure are new-functionality proposals, now deferred. Separate auditing provider/driver integration follows the maintainer's direction and needs its own contract review.

Telescope, Horizon and the separate Modules for Laravel Rust project remain deferred. Shared live PHP tables, persistent sticky rollout assignments, and derive macros remain outside the accepted starting approach. Native flags and PCRE2 are conditional on their explicit feasibility gates. Full capability parity is a release target; early slices or prereleases must state their implemented subset rather than claim completion.

## References

- [PHP source baseline](https://github.com/GaiaTools/fulcrum-settings/tree/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd): `composer.json`, `config/fulcrum.php`, enums, contracts, rule evaluator, setting resolver, rollout strategies, typed settings, portability managers, tests, and integration guides.
- [Introducing Laravel Rust](https://laravel.com/blog/introducing-laravel-for-rust) and the maintainer-supplied Taylor Otwell video transcript: first-principles APIs, compiler-supported correctness, expressiveness, and async design. The transcript is design context, not a Fulcrum performance benchmark.
- [Laravel Rust package development](https://laravel.com/rust/docs/packages): providers, feature selection, migrations, commands, and package testing.
- [Laravel Rust installation](https://laravel.com/rust/docs/installation): framework status and toolchain requirements.
- [Laravel Rust feature flags](https://laravel.com/rust/docs/feature-flags): persisted resolution and custom stores.
- [Laravel Rust dates and time](https://laravel.com/rust/docs/time): Jiff integration and clock behavior.
- [Laravel Rust encryption](https://laravel.com/rust/docs/encryption): framework integration to validate against the required payload contract.
- [Spatie Rust packages](https://spatie.be/open-source/rust) and [Permission source](https://github.com/spatie/laravel-permission-rust): upstream integration candidates.
- [Spatie Holidays introduction](https://spatie.be/docs/holidays-rust/v1/introduction), [installation](https://spatie.be/docs/holidays-rust/v1/installation-and-setup), and [usage](https://spatie.be/docs/holidays-rust/v1/usage): broad coverage, Chrono dates, regions, and year-specific limitations.
- [Yasumi providers](https://www.yasumi.dev/providers/providers.html): context for the PHP holiday implementation.
- [Croner](https://docs.rs/croner/latest/croner/) and [PCRE2 bindings](https://docs.rs/pcre2/latest/pcre2/): candidates requiring compatibility decisions.
- [Laravel trademark policy](https://laravel.com/legal/trademark): descriptive community project naming and restrictions.
