# Fulcrum Settings for Rust

Planned feature flags and configuration management for Rust and Laravel Rust, with rule-based targeting, deterministic rollouts, typed settings, and multi-tenancy.

**Status: design review; 17 directions recorded with the December 3 migration correction. Concrete database changes remain under review.** Implementation has not started and requires separate authorization.

The [December 3 parity/scope audit](docs/reviews/2026-12-03-parity-and-scope-audit.md) identifies scope expansion and behavior changes in the earlier plan. Read it before treating previous accepted recommendations as implementation requirements. Built-in audit storage, outbox delivery and resumable operation ledgers are not part of the PHP parity baseline.

Read the [comprehensive implementation plan](docs/implementation-plan.md) for the agreed scope, dependency audit, Rust design principles, difficult design decisions, delivery milestones, and review checklist.

Each accepted decision links to its architecture decision record. Start the next review with [remaining work before implementation](docs/implementation-plan.md#remaining-work-before-implementation), including API/schema proposals and optional integration feasibility gates.

The [PHP package](https://github.com/GaiaTools/fulcrum-settings) remains independently maintained. This repository is solely for the Rust Fulcrum Settings package; dependencies remain external Cargo dependencies.

Fulcrum settings migrations are ordinary Laravel migrations with Fulcrum helpers, using Laravel's existing runner and history table. See the [proposed schema diagrams](docs/schema/003-relationships.md); there is no separate Fulcrum migration ledger or runner.
