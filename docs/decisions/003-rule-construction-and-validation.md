# ADR 003 Rule construction and validation

Status: accepted December 2, 2026.

## Context

Rule construction must support both typed Rust application code and externally supplied configuration. Extensive typestate can prevent incomplete constructions at compile time but complicates loops, branches, extensions, and diagnostics. Purely dynamic construction leaves useful type guarantees unused.

## Decision

Use typed condition constructors and ordinary builders returning `Result` to produce validated definitions. Separate incomplete input/drafts from executable definitions. Keep validated fields encapsulated and require mutation to pass through validation again.

Structs and enums establish external input shape; successful deserialization alone does not establish domain validity. Dynamic input and Rust builders use the same domain checks. Validate persisted definitions before execution, including records written outside supported application paths.

Validation covers individual values, type/operator compatibility, bounds, rollout configuration, output types, and registrations. Persistence uniqueness/references and authorization checks belong at the relevant storage or operation boundaries; constructing an ordinary rule must not inherently require a database connection.

Collect independent validation errors with stable codes and field paths. Skip dependent checks when a prerequisite is invalid. Exclude sensitive values from diagnostic payloads by default. Distinguish blocking errors from warnings about potentially unintended but valid definitions.

Reject ambiguous invalid input rather than silently swapping bounds, clamping weights, or substituting operators. Explicit compatibility conversions may occur before domain validation under D01. Valid rules that are expired or currently match no users remain representable.

Prepare reusable execution artifacts, such as compiled patterns, when building an executable ruleset. Rebuild or revalidate when relevant data or registrations change. External operational failures remain possible after validation and require a separate evaluation policy.

Use typestate only where a demonstrated ergonomic or safety benefit warrants its complexity. Exact builder signatures and domain policies, such as rollout allocation requirements, remain subject to their own reviews.

## Consequences

- Typed callers receive local compile-time checks and composable runtime builders.
- Imports and administrative tools receive useful collections of validation errors.
- Some invalid combinations fail at build time through `Result` rather than compilation.
- Encapsulation preserves validated invariants across ordinary operations.
- Validation logic must be shared across commands, imports, migrations, APIs, and storage loading.
- Dynamic-only construction and extensive typestate are rejected as the default designs.

## Follow-up

Review examples for every operator family, malformed ranges, incompatible outputs, invalid registrations, and construction through loops/branches. Verify field paths, error codes, redaction, and the separation between valid nonmatching rules and invalid rules. Resolve evaluation ordering under D04 and domain-specific validity requirements in later decisions.

Return to the [implementation plan](../implementation-plan.md#d03-rule-construction-and-validation).
