# ADR 009 Dates schedules and holidays

Status: accepted December 2, 2026.

## Decision

Distinguish UTC instants, calendar dates, recurring local times, elapsed durations, and calendar arithmetic. Use Jiff native temporal types consistent with Laravel Rust; core evaluation uses an injected clock and adapter conveniences remain in Laravel integration. Capture time once per evaluation under D06.

Store instants in UTC and retain named IANA timezones for recurring schedules. Timezone precedence is explicit condition zone, explicit evaluation configuration default, then UTC. Never implicitly use the host timezone. Accept documented ISO input formats; interpreting a local date-time as an instant requires an offset or explicit timezone. Reject nonexistent/ambiguous local date-times unless a caller supplies an explicit disambiguation policy. Legacy import conversions must disclose resolved assumptions. Do not store natural-language dates as executable definitions.

Keep activation and ordinary temporal ranges inclusive, rejecting reversed instant/date bounds. Recurring local windows explicitly support crossing midnight: 22:00–06:00 means time at/after 22:00 or at/before 06:00. Equal endpoints mean the exact boundary rather than an implicit all-day window. Endpoints are precise: 17:00 means 17:00:00, not the whole minute. Define supported precision and preserve it through storage/interchange without silent truncation.

Evaluate recurring windows by deriving local wall-clock time from the actual evaluation instant. Spring-forward local times that never occur do not match; repeated fall-back times may match twice. Fixed-duration use cases use instants/durations instead. A one-time timestamp identifies one unambiguous instant.

Start with a verified PHP-compatible five-field cron dialect and minute-level matching. A matching minute remains true throughout the minute. Constrain the candidate Croner implementation to documented syntax and verify day-of-month/day-of-week behavior, aliases, special syntax, timezone transitions, and invalid expressions. Do not expose seconds/year extensions implicitly.

Use Spatie Holidays as a replaceable calendar adapter, converting Jiff to Chrono dates inside the adapter. Determine the queried date in the selected timezone, with explicit country/subdivision or documented configuration defaults. Locale changes labels rather than calendar identity. Match entries in the selected provider calendar by default, allowing explicit holiday-type filtering. Validate invalid configuration and propagate reported unavailable-calendar/year errors rather than treating them as non-holidays. Broad coverage is sufficient; document partial calendars and provider limits without claiming universal completeness.

Preserve business day as Monday–Friday initially. Holiday exclusion and alternate workweeks require explicit calendar policies rather than silently changing the operator.

Under D11, result caches must expire before the next possible temporal change. If no safe boundary is available, do not cache that resolved result initially.

## Consequences

- Explicit temporal types and zones make evaluations reproducible across deployments.
- Strict parsing requires more deliberate input preparation than permissive date parsing.
- Recurring windows can span different elapsed durations across DST changes.
- Holiday coverage remains bounded by the selected upstream provider.
- Implicit server timezones, silent DST resolution, natural-language stored dates, and silent precision truncation are rejected.

## Follow-up

Test DST gaps/folds, inclusive precise boundaries, midnight/year transitions, equal endpoints, cron minute windows/dialects, holiday regions/types, unsupported years, imports, and serialization precision. Verify safe next-transition calculations or disable result caching for affected conditions. Resolve actual database precision under D10 and caching mechanics under D11.

Return to the [implementation plan](../implementation-plan.md#d09-dates-schedules-and-holidays).
