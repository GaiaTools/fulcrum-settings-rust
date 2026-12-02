# ADR 002 Typed and dynamic settings

Status: accepted December 2, 2026.

## Context

Application code benefits from typed settings, while administration, imports, and database-defined configuration need runtime access to settings whose types are not known at compile time. Both interfaces must preserve Fulcrum's strict type behavior and share evaluation semantics.

The Laravel Rust video demonstrates structs that express input shape and validation constraints. Apply this principle to Fulcrum's input boundaries without assuming that Rust field types alone validate database records or domain constraints.

## Decision

Provide typed handles, illustratively `Setting<T>`, and a structured dynamic interface over one settings engine. Both use the same rules, persistence, and evaluation behavior. Validate each persisted definition against its registered type; matching serialized shape alone is insufficient, especially for custom types.

Use structs and enums to express known input shape. Validate external data and domain constraints before constructing executable definitions. A correctly deserialized input is not necessarily a valid rule. The precise validation mechanism and framework integration remain for D03 and API experiments.

Represent dynamic values without stringifying all values. Preserve the distinctions required for booleans, integers, floats, strings, arrays, objects, dates, and custom types. Decide exact array/JSON representations through consumer examples and portability review.

Keep these outcomes distinct:

| Outcome | Contract |
| --- | --- |
| Missing setting | Explicit absence, separate from an existing nullable setting |
| Existing nullable value | An optional native value, illustratively `Option<T>` |
| Requested and registered types disagree | Type mismatch error |
| Stored payload cannot be decoded or validated | Invalid value error |
| Storage or external resolver fails | Operational error |

Provide required lookup, optional lookup, and lookup with fallback as distinct operations. A fallback handles absence; it does not conceal invalid data, type mismatches, or infrastructure failures. An explicitly null value remains a value rather than absence of the setting.

Custom types declare stable type identifiers, portable representations, validation, and conversion to/from native Rust values. Distinct types remain distinct even if their serialized shapes match.

Start with signed 64-bit integers and finite 64-bit floats. Reject out-of-range and non-finite values. Import conversions must not silently overflow or lose precision. Exact decimal domains such as money use dedicated types with explicit representations.

## Consequences

- Rust checks application use of typed results, while runtime validation checks persisted and external data.
- Dynamic tooling and typed consumers share one semantic engine rather than separate implementations.
- Registration and codecs add design work but centralize validation and diagnostics.
- Typed-only and dynamic-only APIs are rejected as the sole interface because each excludes an important consumer workflow.
- No implementation or final method signatures are approved by this decision.

## Follow-up

Before stabilizing the API, review consumer examples for booleans, nullable values, missing settings, typed groups, custom money types, incompatible registrations, numeric boundaries, and runtime errors. D03 settles rule validation and construction; D07 settles extension trait details; D13 settles portable schemas.

Return to the [implementation plan](../implementation-plan.md#d02-typed-and-dynamic-settings).
