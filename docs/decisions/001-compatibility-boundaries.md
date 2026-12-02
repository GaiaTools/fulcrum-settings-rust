# ADR 001 Compatibility boundaries

Status: accepted December 2, 2026.

## Context

Fulcrum Settings for Rust needs comparable functionality to the PHP package while taking advantage of Rust's types, ownership, concurrency, and error handling. Exact PHP runtime emulation would carry incidental behavior into the Rust design. Independently changing business semantics would undermine cross-language consistency.

## Decision

Preserve capabilities and agreed domain behavior for valid supported definitions and equivalent evaluation context. Design public APIs and implementation for Rust, including stronger validation and safer defaults.

Treat compatibility in three categories:

1. Intentional domain semantics are shared contracts with tests in both languages.
2. Legacy representations may receive documented, explicit conversions at import boundaries.
3. Bugs, ambiguities, unsafe behavior, and incidental coercions require a deliberate decision rather than automatic reproduction.

Document and test meaningful behavioral differences, with migration guidance where existing definitions are affected. Consider corresponding PHP improvements through that package's own release process. Do not introduce a blanket PHP emulation mode initially; any future narrow compatibility option needs a concrete use case and separate review.

Source API equivalence, shared live database access, and encryption-envelope compatibility do not follow from capability parity. Storage and encryption promises remain decisions D10 and D12.

## Consequences

- Consumers receive familiar Fulcrum capabilities through Rust-native APIs.
- The behavior matrix and fixtures must distinguish shared semantics, import conversions, and deliberate differences.
- Compiler guarantees complement runtime validation; external data still needs validation.
- PHP quirks do not dictate the internal Rust architecture.
- Additional review is required when an apparent improvement changes observable behavior.
- Exact PHP emulation and completely independent Rust semantics are rejected as the default approaches.

## Follow-up

Under D04, review configurable equal-priority rule resolution: stable creation order by default, prefer false, or prefer true. Per-setting configuration, boolean-only preference policies, ordering identity, and evaluation costs remain open. These proposals are not settled by this ADR.

Return to the [implementation plan](../implementation-plan.md#d01-compatibility-boundaries).
