# Proposed schema relationships

Updated December 3, 2026. These diagrams describe the remaining database proposals, not implemented tables or blanket approval of the changes. Selected columns are shown for readability. Fixed-color PNGs avoid theme-dependent diagram contrast.

## Configuration ownership

![Proposed configuration ownership](diagrams/configuration-erd.png)

The proposal stores defaults on settings, direct outcomes on rules and variant results on variants. Child scope follows parent foreign keys. These changes remain part of the maintainer's database review.

## Framework and provider integration

![Operational integration boundaries, not database tables](diagrams/operations-erd.png)

No operational tables are part of the parity schema. Auditing uses a provider boundary to separate packages/drivers. Existing events and queued imports/exports use Laravel facilities. Outbox delivery, persistent operation ledgers and resumable partial-commit workflows are deferred new functionality requiring separate Laravel-aligned planning. See the [source audit](../reviews/2026-12-03-parity-and-scope-audit.md).

## Settings migrations use Laravel

A Fulcrum settings migration is an ordinary Laravel migration calling Fulcrum helpers. Laravel owns discovery, execution and migration history. No separate Fulcrum migration table, runner, checksum registry, per-tenant ledger or custom rollback system belongs in this schema or ERD. Laravel's existing history table is framework infrastructure, not another proposed Fulcrum table.

Helpers use the migration's transaction/connection, normal validation/protection checks and safe notifications to configured auditing/event providers. For standalone consumers, the same builders are available through explicit application code without another migration framework.

The diagram sources are [configuration SVG](diagrams/configuration-erd.svg) and [integration SVG](diagrams/operations-erd.svg). [render_erd.py](diagrams/render_erd.py) regenerates the fixed-color SVG sources; PNGs are their rendered previews. See the [table packet](002-tables-columns-constraints-indexes.md) for the proposed constraints/indexes and [corrected ADR 014](../decisions/014-typed-groups-and-migrations.md).
