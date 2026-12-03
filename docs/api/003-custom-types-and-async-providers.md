# Custom types and async providers API

Status: accepted December 2, 2026. Illustrative API shapes require consumer compilation during M1; no implementation is authorized.

## Custom values

Register synchronous deterministic codecs with stable namespaced type identity, portable representation version, fallible encode/decode and domain validation. Preserve private-field invariants through validated constructors. Serialization shape alone never establishes custom type identity; successful deserialization alone never establishes domain validity.

A money type can use integer minor units and a validated currency value. Its portable representation explicitly identifies the type/version and can encode the integer as a decimal string for exact interchange. Ordinary `Setting<Money>` lookup returns the native type after checking registered identity.

Reject conflicting registrations rather than last-registration-wins behavior. Map Rust types to registered identities explicitly. Upgrade representations through explicit version conversions. Do not require Clone, equality or ordering unless an operation needs them.

Custom comparison behavior is a separate explicit contract. Registering a value type does not imply numeric/string operator support. Reject unsupported comparisons during definition validation. Support custom values for storage, lookup, defaults and variants without forcing every type to implement every operator.

## Async external providers

Publish small capability-specific Send + Sync traits at shared runtime registration boundaries, using boxed Send futures that may borrow provider, inputs and call context. The engine owns provider registrations and providers own reusable clients/configuration. Call arguments need not be static merely because registrations are retained.

Illustrative segment call shape:

```rust
type ProviderFuture<'a, T> =
    Pin<Box<dyn Future<Output = Result<T, ProviderError>> + Send + 'a>>;

trait SegmentProvider: Send + Sync {
    fn is_member<'a>(
        &'a self,
        subject: &'a Subject,
        segment: &'a SegmentKey,
        call: &'a ProviderCall,
    ) -> ProviderFuture<'a, bool>;
}
```

Names/imports are illustrative. Implementations can return Box::pin(async move { ... }) without an attribute macro, context-wide cloning or per-call task spawning. ProviderCall exposes relevant scope/context, remaining deadline and cancellation, not unrestricted mutable engine/session access.

Distinguish confirmed false/missing data from unavailable services, invalid responses, deadlines and cancellation. Do not map operational uncertainty to false, especially for negated conditions. Retain structured error classifications without leaking credentials or sensitive raw responses.

## Execution and caching

Declare context dependencies, session reuse behavior, cross-evaluation cache eligibility and relevant freshness/version metadata. Unknown dependencies disable shared result caching. The engine controls deterministic ordering and session reuse under D06/D11. Providers do not mutate definitions, emit selected-assignment events, keep mutable current identities, spawn detached lookup work or hide unbounded retries. All retries fit the remaining deadline.

## Tradeoffs and verification

Explicit codecs and comparison contracts add setup but preserve domain meaning and upgrades. Boxed futures add allocation/indirection at I/O boundaries while avoiding generic proliferation and forced static context. Thread-safe shared providers fit concurrent execution but exclude some local-only implementations.

Compile consumer examples for money storage/lookup, explicit custom comparisons, a remote segment service, and geographic responses with legitimate missing fields. Verify identity conflicts, representation upgrades, integer fidelity, error redaction, borrowed lifetimes, cancellation, retries and cache declarations. See [ADR 007](../decisions/007-extension-traits-and-ownership.md) and the [remaining-work register](../implementation-plan.md#remaining-work-before-implementation).
