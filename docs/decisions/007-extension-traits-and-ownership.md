# ADR 007 Extension traits and ownership

Status: accepted December 2, 2026.

## Decision

Expose small capability-specific extension traits at real consumer customization boundaries. Keep internal implementation traits private. Do not require unrelated methods through a monolithic provider interface.

Use synchronous contracts for CPU-only bucket calculation, distribution, type validation, and portable conversion. Provide async boundaries for external resolver I/O. Built-in holiday calculation stays synchronous; external holiday services may use an async adapter. Custom conditions separate validated preparation from evaluation and use explicit supported lookup facilities.

Use runtime trait objects for heterogeneously registered integrations. Preserve concrete types and generics for typed values and codecs, adapting registrations to the engine's internal dynamic representation. Retain explicit custom type identity under D02; ordinary consumers must not need arbitrary `Any` downcasts.

At dynamic async boundaries, use explicit boxed futures with a public convenience alias. Consumers can implement providers without an attribute macro. Final signatures must compile on the chosen MSRV. Synchronous comparisons and rollout calculations must not incur async future allocations.

The engine owns registered providers and shares them through `Arc` where appropriate. Shared providers support `Send + Sync`; methods ordinarily borrow `&self` and relevant context. Futures may borrow those inputs rather than requiring a static context. Registered providers retained by the engine may require static ownership, but this does not impose static lifetimes on every argument/result. Retained session values own their data or hold suitable shared ownership.

Providers own reusable clients and configuration, not mutable current-user or tenant state. `Arc` supplies ownership rather than making otherwise unsafe shared state thread-safe. Do not provide a separate local-only provider API initially.

Use structured Fulcrum errors at extension boundaries, preserving underlying causes where useful without leaking sensitive data. Distinguish unsupported configuration, invalid data, unavailable services, and cancellation. Providers receive only necessary context/capabilities and must not mutate definitions, emit winning-assignment events, or bypass D06 isolation.

Document behavioral obligations for determinism, concurrent calls, read-only resolution, cancellation, and resource handling. Types alone cannot enforce these contracts.

## Consequences

- Integrations compose without making every engine type generic over all providers.
- Typed values retain useful compiler guarantees.
- Dynamic calls add indirection, and boxed async futures add allocations; this is accepted initially at external I/O boundaries.
- Thread-safety requirements exclude some single-threaded implementations but fit concurrent Laravel Rust execution.
- Generics everywhere, type erasure everywhere, mandatory extension macros, and a monolithic provider trait are rejected as defaults.

## Follow-up

Compile external consumer examples for type, condition, segment, holiday, tenant, geo, cache-context, bucket, and distribution extensions. Check lifetimes, bounds, custom errors, async object compatibility, cancellation, and use without framework types or macros. Benchmark before introducing specialized dispatch paths.

Return to the [implementation plan](../implementation-plan.md#d07-extension-traits-and-ownership).
