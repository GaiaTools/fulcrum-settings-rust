# Fulcrum Settings Rust implementation plan

Status: draft for review. Updated December 2, 2026. D01 through D16 are settled; D17 remains under review.

Fulcrum Settings for Rust will provide Fulcrum's settings and feature-management capabilities through APIs designed for Rust. Preserve the useful domain concepts and intentional behavior of the PHP package while using types, ownership, explicit context, and asynchronous I/O to improve correctness and usability.

This plan authorizes no implementation. Review the scope, API direction, and difficult decisions before beginning code or dependency experiments. Recommendations below are starting points for review, not finalized public contracts.

## Agreed direction

- Develop in [GaiaTools/fulcrum-settings-rust](https://github.com/GaiaTools/fulcrum-settings-rust), independently of the PHP repository. Keep releases, CI, dependencies, and documentation separate.
- Start with one published Fulcrum Settings crate. Separate core behavior and optional integrations through internal modules and Cargo features. Do not vendor dependencies or create a package family in this repository.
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
| Typed settings groups | Typed structs, explicit registration, loading, saving, serialization, readonly behavior | Consumer examples and compile-fail tests where guarantees apply |
| Rules | Priority, time bounds, condition conjunction, fallback, direct values and variants | Stable ordering, boundaries, no-match and empty-condition cases |
| Comparisons | String, numeric, date, version, segment, boolean, null, and schedule operators | Every PHP operator classified as preserved or deliberately changed |
| Targeting | Subject attributes, custom attributes, segments, geography, user agent, date/time | Missing versus null, custom handlers, and resolver failure cases |
| Geographic resolver | Default IP-only result and custom-provider extension | No claim of built-in geolocation data; explicit request inputs |
| User-agent resolver | Device, browser, OS, versions, and bot classification | Representative current behavior and documented intentional changes |
| Rollouts | CRC32 bucketing, configurable precision, identifier resolution, salts, weighted and stratified distribution | Cross-language vectors and distribution invariants |
| Multi-tenancy | Tenant overrides, global fallback, grouped lookups, relationship isolation | Concurrent requests, jobs, imports, and cache isolation |
| Persistence | Settings, values, rules, conditions, variants, configurable tables/connections | Database integration tests and transactional behavior |
| Caching | Context-dependent resolution caching and invalidation | Cold/warm equivalence, mutation invalidation, time-sensitive expiration |
| Immutability | Protected writes/deletes and authorized explicit overrides | Every mutation path, including imports and migrations |
| Masking and encryption | Redacted reads, deliberate reveal, encrypted storage policy | Authorization and secret-leak tests |
| Definition migrations | Fluent definitions/modifiers for settings, rules, conditions, variants | Create/update/delete behavior, repeat runs, rollback policy |
| Data portability | JSON, CSV, XML, YAML, SQL; gzip; supported import/export options | Format round trips, malformed inputs, and dialect limits |
| Commands | Get, set, list, import, export, migration generation | Typed parsing, exit status, tenant/group selection, interactive and scripted use |
| HTTP portability | Optional authorized routes, validation, responses, and any supported forms | Access control, upload validation, error and download behavior |
| Jobs | Queued imports/exports and queue configuration | Retries, idempotency, context propagation, shutdown behavior |
| Events | Loading, saving, resolution, and assignment lifecycle concepts | Event order, transaction timing, safe payloads |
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
| PCRE matching | PCRE2 binding candidate | Decide pattern compatibility, limits, portability, and failure handling |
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

Proposed feature names include `laravel`, `permission`, `holidays`, and format-specific features where optional dependencies justify them. Decide default features during review. Dependencies required by an integration must be optional and activated through its feature. Permission integration may imply Laravel support; holidays should not inherently require Laravel.

The core should not import framework request, authentication, ORM, or container types. Laravel translates those into Fulcrum context and trait implementations. Disable Laravel dependency defaults and enable only required framework features, following its package guidance.

Begin with explicit typed APIs and registration. A procedural derive macro requires a separate proc-macro crate; defer it unless review establishes that the ergonomic benefit warrants changing the one-crate starting point. Do not create empty integrations, placeholder crates, or unimplemented public APIs to suggest completeness.

## Difficult design decisions

Each decision below needs a recorded outcome, rationale, rejected alternatives, public API impact, compatibility impact, and verification evidence before the affected implementation is stabilized. Record approved outcomes as numbered architecture decision records linked from this plan. Proposed type names are illustrative.

### D01 Compatibility boundaries

**Status:** Settled December 2, 2026. See [ADR 001](decisions/001-compatibility-boundaries.md).

**Question:** Which observable PHP behaviors are contracts, and which are incidental implementation behavior?

**Decision:** Provide comparable functionality and agreed domain behavior using Rust-native APIs and implementation. Preserve intentional semantics for valid supported definitions and equivalent context. Review PHP bugs, ambiguity, unsafe behavior, and coercions rather than automatically reproducing them. Document and test meaningful differences; support narrow explicit import conversions where justified. Do not introduce a general PHP emulation mode initially.

**Resolve with:** A reviewed behavior matrix covering defaults, missing/null distinctions, errors, aliases, serialization, ordering, and invalid inputs. Record each divergence with an example and migration guidance. API syntax compatibility is not a goal.

### D02 Typed and dynamic settings

**Status:** Settled December 2, 2026. See [ADR 002](decisions/002-typed-and-dynamic-settings.md). Exact API signatures remain subject to consumer-example review.

**Question:** How can typed application code coexist with database-defined settings and custom types?

**Decision:** Provide typed setting handles and a validated dynamic interface over one engine. Check persisted definitions against registered types at runtime, including custom type identity. Use structs/enums for input shape and validate domain constraints before constructing executable definitions. Distinguish missing settings, nullable values, type mismatches, invalid data, and operational failures. Defaults apply to absence, not errors. Custom types use stable identifiers and explicit portable codecs. Start with signed 64-bit integers and finite 64-bit floats; exact decimals use a dedicated type.

**Resolve with:** Consumer examples for booleans, optional values, typed groups, custom money types, and mismatched registrations. Define integer ranges, float precision/non-finite policy, and public error types. Compiler checks cannot guarantee the validity of persisted external data.

### D03 Rule construction and validation

**Status:** Settled December 2, 2026. See [ADR 003](decisions/003-rule-construction-and-validation.md).

**Question:** Which invalid rules should be impossible through Rust APIs and which require validation at runtime?

**Decision:** Use typed condition constructors and ordinary fallible builders to produce validated, encapsulated definitions. Dynamic input passes through the same domain validation before evaluation. Collect independent errors with stable codes and field paths, without exposing secrets. Keep persistence and authorization checks at the relevant boundaries. Use typestate selectively only when its benefit justifies complexity. Exact domain policies remain decisions in their respective sections.

**Resolve with:** Examples for every operator family and negative tests for bad ranges, unknown condition types, incompatible values, and unsupported operators. Define validation errors at the exact field/path that failed.

### D04 Ordering and evaluation semantics

**Status:** Settled December 2, 2026. See [ADR 004](decisions/004-ordering-and-evaluation.md).

**Question:** What makes evaluation deterministic when priorities tie or conditions fail?

**Decision:** Evaluate priority groups in ascending numeric order using a persisted creation-order sequence within each group. Support per-setting first-match (default), prefer-false, and prefer-true policies; boolean preferences require non-nullable boolean settings. A candidate in a higher-priority group prevents lower-priority evaluation. Conditions use short-circuiting AND; empty conditions match; time bounds are inclusive against one evaluation time. Direct values and rollouts are alternative outcomes. Unassigned rollouts produce no candidate. Encountered errors propagate; only the winning result supplies assignment provenance.

**Resolve with:** Small truth tables and source-derived cases, including errors versus ordinary non-matches. Decide whether diagnostics collect all failures or follow production short-circuiting, without changing the resolved result.

### D05 Comparison compatibility

**Status:** Settled December 2, 2026. See [ADR 005](decisions/005-comparison-compatibility.md).

**Question:** How much PHP casting, version comparison, and regex syntax should Rust accept?

**Decision:** Use explicit typed operands and boundary conversions rather than evaluator coercion. Strings are case-sensitive without implicit normalization; booleans require booleans. Preserve exact integers, allow only exact integer-to-float conversions, and reject non-finite or lossy numeric input. Missing attributes do not match even negated comparisons; incompatible present types cause validation/evaluation errors. Preserve PHP-style ordering for existing version operators. Default to Rust regex with an explicit optional PCRE2 dialect subject to feasibility verification. Invalid definitions are rejected and encountered execution failures propagate. Use typed dates and inclusive ranges; reject reversed bounds.

**Resolve with:** Vectors for PHP truthiness, numeric strings, large numbers, prerelease versions, null, empty arrays/objects, invalid patterns, and execution limits. Define whether invalid imported rules are rejected rather than silently changing meaning.

### D06 Context and async isolation

**Status:** Settled December 2, 2026. See [ADR 006](decisions/006-context-and-async-isolation.md).

**Question:** What context is fixed for one evaluation, and what may a resolver fetch asynchronously?

**Decision:** Share immutable definitions and services; pass immutable explicit context and keep execution state private to each evaluation. Explicit subject/tenant overrides take precedence over adapter defaults, distinguishing unspecified from explicitly anonymous/global. Resolve external data lazily in deterministic order, reuse successful lookup results within the session, and use a fixed clock/ruleset snapshot. Propagate deadlines/cancellation without detached evaluation tasks. Separate targeting identity from authorization identity. Jobs create fresh sessions and nested evaluations inherit context/deadlines with cycle detection.

**Resolve with:** Interleaved requests/jobs for different tenants, nested evaluations, cancellation, and scoped overrides. Compare async preparation followed by synchronous evaluation with async resolver traits. Define deadlines, bounded parallelism, lookup reuse, and cancellation cleanup.

### D07 Extension traits and ownership

**Status:** Settled December 2, 2026. See [ADR 007](decisions/007-extension-traits-and-ownership.md).

**Question:** How do custom handlers compose without exposing excessive generics or unnecessary allocations?

**Decision:** Publish small capability-specific traits. Use runtime trait objects for registered integrations and generics for typed values/codecs. Keep synchronous work synchronous and use explicit boxed futures at dynamic async boundaries without requiring consumer macros. The engine owns shared providers, borrowing context per call, with thread-safety bounds where sharing requires them. Preserve structured errors and keep implementation traits private.

**Resolve with:** External example implementations of type, condition, segment, holiday, tenant, geo, cache-context, bucket, and distribution contracts. Verify consumers can implement supported extensions without macros or framework access.

### D08 Deterministic rollouts

**Status:** Settled December 2, 2026. See [ADR 008](decisions/008-deterministic-rollouts.md).

**Question:** Which assignments must remain identical across languages and versions?

**Decision:** Preserve versioned unsigned CRC32 bucketing and weighted/stratified distribution. Use explicit stable identifiers, persisted salts and variant order, integer weights, and positive bounded precision (100,000 by default). Preserve imported PHP effective salts; no implicit tenant hashing or normalization. Allow partial allocation to fall through under D04. Guarantee unchanged assignments for unchanged algorithm inputs, document reshuffling changes, and defer persistent stickiness.

**Resolve with:** PHP/Rust golden vectors for normal and custom precision, Unicode, salts, high-bit hashes, boundary buckets, and both strategies. Use property tests for bijection and exact allocated bucket counts. Version algorithm changes; no silent reshuffling of existing users.

### D09 Dates schedules and holidays

**Status:** Settled December 2, 2026. See [ADR 009](decisions/009-dates-schedules-and-holidays.md).

**Question:** How are instants, local dates, recurring windows, and calendar availability represented?

**Decision:** Distinguish instants, dates, recurring local times, and durations using native Jiff types and an injected clock. Store instants in UTC; resolve zones from condition, evaluation configuration, then UTC. Use strict documented parsing, inclusive bounds, explicit overnight windows, and wall-clock recurring schedules with documented DST behavior. Start with verified five-field minute-level cron semantics. Use replaceable Spatie holiday calendars with explicit country/region selection and reported coverage errors. Preserve weekday-only business-day behavior and require safe temporal result-cache expiry.

**Resolve with:** DST gap/fold tests, year boundaries, observed holidays, representative regions, invalid regions, and unavailable years. Broad coverage is accepted; exact Yasumi equivalence is not required. Decide how unavailable calendar data affects resolution, with diagnostics distinct from an ordinary non-holiday.

### D10 Persistence tenancy and schema

**Status:** Settled December 2, 2026. See [ADR 010](decisions/010-persistence-tenancy-and-schema.md).

**Question:** Is the Rust schema independent, or must PHP and Rust operate on the same database?

**Decision:** Own an independent Rust schema with portable PHP interchange, not shared live tables. Use explicit scopes, whole-definition tenant overrides, normalized ownership, database-enforced constraints, transactional aggregate writes, revision-based optimistic concurrency, and coherent reads. Keep domain types separate from ORM models, preserve configurable tables/connections, and verify PostgreSQL/MySQL/SQLite independently.

**Resolve with:** Schema proposal and SQL backend matrix for supported PostgreSQL/MySQL/SQLite configurations. Check polymorphic type identifiers if sharing PHP storage is approved. Test concurrent writes and migrations, not only SQLite behavior.

### D11 Caching and consistency

**Status:** Settled December 2, 2026. See [ADR 011](decisions/011-caching-and-consistency.md).

**Question:** What can be cached without returning another context's result or stale scheduled values?

**Decision:** Cache immutable validated definitions by identity/revision and default to authoritative definition selection with a fixed evaluation snapshot. Make bounded staleness explicit and final-result caching opt-in. Require complete typed dependency keys and safe expiration boundaries or bypass result caching. Invalidation optimizes rather than establishes fresh-definition correctness. Preserve tenant fallback, use after-commit invalidation, and propagate authoritative-store failures rather than silently serving expired configuration.

**Resolve with:** A consistency model covering read-after-write, ruleset snapshots/revisions, stampede protection, concurrent invalidation, cache failure fallback, and sequential jobs. Never hold a synchronous lock across awaited I/O.

### D12 Masking encryption and immutability

**Status:** Settled December 2, 2026. See [ADR 012](decisions/012-masking-encryption-and-immutability.md).

**Question:** How do redaction, storage encryption, authorization, and write protection interact?

**Decision:** Separate masking, encryption, authorization, and immutability, with secret-setting defaults enabling redaction and encrypted persistence. Use typed secret wrappers, explicit actor-authorized reveal/export, versioned authenticated encryption through providers, and controlled key rotation. Protect the whole immutable definition with narrowly scoped authorized overrides and metadata-only auditing. No global reveal/force flags or automatic CLI privilege; no shared plaintext caches or placeholder secrets on import.

**Resolve with:** Threat-focused tests for logs, errors, events, cache values, exports, jobs, and authorization failures. Define key rotation, override auditing, and which operations need authorization. Rust cannot prevent an explicitly authorized consumer from copying revealed plaintext; document that boundary accurately.

### D13 Portability formats and import transactions

**Status:** Settled December 2, 2026. See [ADR 013](decisions/013-portability-and-import-transactions.md).

**Question:** What is the canonical portable document, and what guarantees survive each format?

**Decision:** Define one versioned neutral model with JSON as reference encoding and loss-aware YAML/XML/CSV/SQL adapters plus gzip. Validate/authorize every import through domain writes; parse only a documented generated SQL subset rather than executing uploads. Preserve missing/null/redacted/value distinctions and stable identities. Use explicit insert/upsert/skip and scope-replacement policies. Default to atomic imports, with opt-in resumable chunking preserving per-setting atomicity. Redacted exports are not complete backups and placeholders never replace secrets.

**Resolve with:** Bidirectional supported-format fixtures, per-dialect SQL policy, bounded decompression and upload sizes, XML parser limits, and transaction/cancellation tests. Decide whole-import atomicity versus explicit chunk commits and recoverable partial results. Anonymization must specify treatment of targeting data and secrets, not merely descriptions.

### D14 Typed groups and migration ergonomics

**Status:** Settled December 2, 2026. See [ADR 014](decisions/014-typed-groups-and-migrations.md).

**Question:** How do loading, dirty tracking, saving, readonly fields, and migrations work without reflection or magical property access?

**Decision:** Load typed groups as explicit eager snapshots with coherent definitions/context. Separate resolved values from editable definitions; use explicit patches and nullable-change states rather than automatic dirty tracking. Group writes are atomic with scope/expected-revision checks. Definition migrations use validated operations, stable identifiers/checksums, transactional completion records where supported, and deliberate rollback behavior. Defer derive macros pending demonstrated benefit.

**Resolve with:** Complete consumer workflows for a typed group, partial updates, concurrent saves, readonly fields, group/tenant switching, idempotent migrations, destructive operations, and rollback behavior. Add derive macros only after reviewing the explicit API.

### D15 Laravel feature flag integration

**Status:** Settled December 2, 2026. See [ADR 015](decisions/015-laravel-feature-flag-integration.md), including native/Fulcrum cache coordination.

**Question:** Can native Laravel Rust flags expose live contextual Fulcrum decisions correctly?

**Decision:** Keep an optional feasibility-gated read-only native adapter, initially for explicit mappings to non-nullable non-secret boolean settings. Preserve Fulcrum context, errors, provenance, and configured freshness. Native decision caching is allowed only when coordinated with Fulcrum's complete dependency keys, revision invalidation, scope selection, and expiry. Reject unsupported mutations and defer the adapter if upstream cannot satisfy these contracts; direct Fulcrum APIs remain authoritative.

**Resolve with:** A focused spike covering changing rules, time transitions, tenants, rich values, batching, and unsupported mutation methods. If upstream cannot support correct integration, document the limitation and use Fulcrum directly rather than shipping misleading behavior. Review any resulting scope change before release.

### D16 Events queues and operational guarantees

**Status:** Settled December 2, 2026. See [ADR 016](decisions/016-events-queues-and-operational-guarantees.md).

**Question:** When are events observable, and what happens during retries, process shutdown, or failure?

**Decision:** Record configuration audit metadata/outgoing events transactionally using an outbox for database-backed delivery. Deliver durable notifications at least once with stable IDs and idempotent consumers/jobs, not global ordering or exactly-once promises. Keep evaluation diagnostics bounded/best-effort and exposure explicit. Persist important operation requests, recheck execution authorization, classify retries, and make cancellation respect committed transaction/chunk boundaries.

**Resolve with:** Event ordering and redaction tests, import/export idempotency, job context serialization, retries/backoff, authorization lifetime, cancellation, and graceful shutdown. Decide whether guaranteed event delivery requires an outbox; do not imply exactly-once delivery without a mechanism.

### D17 Feature combinations and public stability

**Question:** What is the smallest useful install, and which combinations are supported?

**Direction:** Keep one crate with internal modules and optional dependencies. Define defaults, platform support, MSRV, edition, backend features, errors, and semver expectations. Evaluate build cost and accidental feature activation through Cargo unification.

**Resolve with:** Minimal/no-default build, each supported integration and backend, all compatible features, documentation builds, and a consumer fixture. Decide the crate name after checking registry availability. Optional integrations must not silently alter core semantics.

## Cross-language specification and fixtures

Keep language-neutral fixtures in this repository with a versioned schema, origin PHP commit, input definitions/context, fixed clock, expected result, provenance, and expected errors. Include rollout assignment vectors and supported import/export examples.

Arrange a PHP-side runner in the independently maintained PHP repository when implementation work is approved. Pin fixtures by release or commit; avoid moving remote fixtures in CI. No monorepo, Git submodule, or runtime PHP dependency is required. Fixture synchronization should be an explicit reviewed update.

Fixtures define agreed behavior, not automatic fidelity to every PHP edge case. Approved Rust divergences need separate expectations and explanation. Add independent invariant tests so two implementations cannot validate the same incorrect assumption merely by agreeing.

## Delivery milestones

| Milestone | Deliverables | Exit criteria |
| --- | --- | --- |
| M0 Plan review | Scope, priorities, architecture direction, decision register | Maintainer approves the plan and identifies decisions needed for the first spike; no implementation before this review |
| M1 Inventory and experiments | Exact parity inventory, API examples, dependency/version matrix, framework/holiday/cron/flag experiments | Verified dependencies and representative consumer APIs; decisions D01–D07 and foundational parts of D09/D17 reviewed |
| M2 Settings and rules | Validated domain model, typed/dynamic reads, built-in comparisons, errors, custom handlers, in-memory store | Operator fixtures and external extension example pass; no production database required |
| M3 Targeting and rollouts | Context, default resolvers, Permission/Holidays adapters, both rollout strategies | Async isolation, calendar cases, and deterministic vectors/invariants pass |
| M4 Persistence and cache | Laravel provider, migrations/models, supported databases, tenancy, masking/encryption, immutability, invalidation | Transactions, isolation, concurrent writes, secret handling, and cache consistency meet recorded decisions |
| M5 Complete workflows | Typed groups, definition migrations, commands, HTTP portability, all supported formats, jobs/events, native flags if proven | End-to-end user workflows and compatibility matrix complete; any unsupported integration explicitly reviewed |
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

Use independent Rust semantic versions. Plan a prerelease feedback period before stabilizing the extension traits and portable schema. Define deprecation, data migration, and rollout-algorithm upgrade policies. Review the crate name, license/notices for reused code, repository metadata, and package contents before registry publication.

Brand the package as Fulcrum Settings for Rust and describe Laravel support without suggesting official Laravel ownership. The separate Modules for Laravel Rust project follows its own branding and trademark review.

## Review checklist

- [ ] Confirm the parity matrix and excluded/deferred work.
- [ ] Confirm one published crate and optional integration boundaries.
- [ ] Decide whether core-only consumption is a supported public use case and which features default on.
- [ ] Confirm portable interchange as the initial direction or explicitly require shared live PHP/Rust storage.
- [ ] Confirm broad holiday coverage without exact Yasumi parity.
- [ ] Prioritize difficult decisions and approve the first API/dependency experiments.
- [ ] Agree on deliberate behavioral changes rather than inheriting PHP coercions automatically.
- [ ] Confirm supported database/platform targets and how version/MSRV commitments will be established.
- [ ] Approve progression from planning to implementation as a separate step.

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
