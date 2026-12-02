# ADR 005 Comparison compatibility

Status: accepted December 2, 2026.

## Context

PHP comparisons include stringification, boolean casting, numeric conversion to floats, PHP-specific version ordering, and PCRE patterns. D01 permits deliberate improvements while preserving agreed functionality. D02 and D04 require distinct types, absence, and errors.

## Decision

Use explicit operand types and documented semantics. Keep legacy conversions at validated input/import boundaries rather than applying implicit coercion in the evaluator.

- String comparisons are case-sensitive by default without implicit trimming, normalization, or conversion from other types. Parsing and alternative matching behavior must be explicit.
- Boolean comparisons require booleans rather than PHP truthiness.
- Compare integers exactly, and finite floats with ordinary numeric ordering. Float equality has no hidden tolerance. Permit integer-to-float conversion only when exact; reject lossy, out-of-range, and non-finite conversions. Exact decimal domains use dedicated types. Import numeric strings only through explicit, type-directed conversion.
- Missing attributes do not match, including negated comparisons. Explicit null remains distinct: null operators recognize it, while ordinary numeric/string comparisons do not match it. Incompatible present types are validation errors when detectable beforehand and evaluation errors otherwise. Negation does not turn malformed input into a match.
- Preserve PHP-style version ordering for existing version operators through an explicit comparator and cross-language fixtures. Define supported input grammar; do not assume arbitrary strings are valid. Any future SemVer mode must be separately identified; imported PHP rules retain PHP-style ordering.
- Use the Rust regex engine by default. Offer an optional explicitly selected PCRE2 compatibility dialect, subject to verifying required binding capabilities, resource limits, and platforms. Persist dialect identity. Do not silently switch engines or strip PHP delimiters; translate legacy patterns/modifiers only where equivalence is verified. Unsupported patterns are validation errors. Compile reusable patterns during definition preparation and bound pattern/input sizes and relevant execution resources. Encountered execution failures propagate under D04.
- Use typed temporal operands and documented imported date formats. Ranges are inclusive and reversed bounds are invalid. D09 settles timezone, DST, and precise parsing contracts.

## Consequences

- Typed Rust callers receive predictable comparisons without PHP coercion surprises.
- Legacy data may need explicit conversions or corrections.
- Integer precision is preserved rather than silently lost through universal float conversion.
- PHP-style version compatibility requires a maintained comparator and fixtures.
- Optional PCRE2 adds native dependency, resource-control, and testing costs while avoiding that cost in default builds.
- Default Rust regex does not promise full PCRE syntax. PCRE2 availability is a feasibility gate, not an already verified implementation claim.
- No blanket PHP compatibility mode, implicit numeric/string/boolean casting, or automatic regex dialect fallback is introduced.

## Follow-up

Review vectors for Unicode/case, null/missing values, numeric boundaries and exact conversions, version suffixes, invalid versions, regex dialect/modifier differences, resource exhaustion, and inclusive ranges. Document deliberate PHP divergences. Revisit the optional PCRE2 scope if the binding cannot enforce the required contracts before implementing that integration.

Return to the [implementation plan](../implementation-plan.md#d05-comparison-compatibility).
