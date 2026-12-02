# Typed lookup API

Status: accepted December 2, 2026. This records API direction and semantics; examples have not been compiled and exact signatures require M1 consumer prototypes. No implementation is authorized.

## Typed handles

Use `Setting<T>` handles carrying a validated canonical key and expected registered type identity. Constructing a handle neither creates nor loads a definition and does not supply a fallback. `Setting<bool>` expects a non-nullable boolean; `Setting<Option<String>>` expects a nullable string. Custom types preserve registered identity. Runtime reads verify persisted definitions against handles; compiler checks alone cannot validate external configuration.

## Operations

| Operation | Conceptual result | Contract |
| --- | --- | --- |
| `lookup(&setting, &context)` | `Result<Lookup<T>, Error>` | Explicit absence or a resolved value with provenance |
| `get(&setting, &context)` | `Result<T, Error>` | Required lookup; absence is a missing-setting error |
| `get_or(&setting, &context, fallback)` | `Result<T, Error>` | Caller fallback applies only to absence |

Conceptually, `Lookup<T>` has `Missing` and `Found(Resolved<T>)` variants. `Resolved<T>` exposes typed value and safe provenance through methods rather than public mutable fields. Provenance includes relevant revision, default/rule/rollout source and selected rule/variant identity without leaking secret contents.

```rust
// Illustrative call shapes, not compiled implementation signatures.
let dashboard = Setting::<bool>::new("features.new_dashboard")?;
let enabled = fulcrum.get(&dashboard, &context).await?;
let enabled = fulcrum.get_or(&dashboard, &context, false).await?;
```

## Missing and null

Missing means the definition is absent after the applicable tenant/global selection. It is distinct from a present nullable definition whose resolved value is `None`. `lookup` distinguishes these without requiring consumers to interpret nested options. Do not introduce an ambiguously named optional-get operation initially.

For a nullable string, absent yields `Lookup::Missing`; explicit null yields `Lookup::Found` containing a resolved `None`; a string yields a resolved `Some(value)`. `get` maps only absence to a missing-setting error. `get_or` returns an explicit present null unchanged rather than using the fallback.

## Defaults and errors

Require a validated definition default initially. A nullable definition may explicitly default to null. The definition default handles an existing setting without a winning rule. A caller fallback handles an absent setting. A winning null value is a candidate and does not fall through.

Keep missing-setting, type mismatch, invalid persisted data, authorization, resolver/storage, deadline and cancellation errors structurally distinguishable without parsing display strings. Fallbacks do not conceal those failures. Apply D12 redaction to error/provenance output.

## Tradeoffs and verification

The explicit lookup enum adds verbosity but clarifies absence, nullable values and metadata. `get` deliberately offers concise value-only access. Required defaults avoid an additional existing-but-unresolved state. Exact type names, error layout, value borrowing/consumption methods and lifetimes require external consumer review without weakening the accepted semantics.

Verify booleans, nullable strings, custom type mismatches, tenant fallback, explicit null defaults/rule results, all error categories, secret wrappers and safe provenance. Return to the [remaining-work register](../implementation-plan.md#remaining-work-before-implementation).
