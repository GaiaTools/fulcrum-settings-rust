# Feature parity and scope audit

Date: December 3, 2026. Status: source audit for maintainer review; no implementation authorized.

## Finding

The plan mixes existing capabilities, reasonable Rust adaptations, deliberately different behavior, optional architecture proposals and new product subsystems. Earlier acceptance of a design recommendation did not establish that it was PHP feature parity. The assistant failed to keep these categories visible and added substantial infrastructure without first proving it was needed.

The largest additions were a separate settings-migration ledger/runner, built-in audit storage, transactional outbox, durable operation/checkpoint infrastructure, aggregate optimistic concurrency and an authoritative database-read cache model. The migration subsystem was removed first. This audit also removes the five operational storage proposals from the active baseline; remaining configuration-table changes are still proposals, not parity requirements.

## Evidence and limits

Audited the plan, D01–D17, consumer API notes and schema packet against PHP commit `a68dbbfcef9259db47ea84a3c1241ad3e61aebcd`, which is also the current local HEAD. Reviewed relevant implementations and test cases. This was a static audit: PHP/Rust tests, prototypes and database checks were not executed. A configured queue name or TODO comment is not evidence of an implemented subsystem.

PHP links below are pinned to that commit with single-line anchors. Negative findings mean no implementation was found in the audited runtime/schema/tests, not a claim about every historical release or future roadmap.

## Classification

- **P — parity:** implemented PHP behavior/capability to preserve.
- **R — Rust adaptation:** different code/API for the same capability. Does not itself require a new product subsystem or schema.
- **B — behavior change:** existing capability with changed observable semantics or removed convenience; may be useful but must be explicit.
- **A — assistant-originated addition:** architecture/capability not established by PHP parity, even if subsequently discussed and accepted in principle.
- **U — user-directed scope:** a user-requested extension or intentional omission; identify it separately from PHP parity.

An item may have multiple classifications. Recommended dispositions below are audit recommendations, not permission to silently reverse earlier accepted API choices.

## Existing capability baseline

| Capability | Classification and source evidence | Port direction |
| --- | --- | --- |
| Resolve/get/set, active checks, default/rule/rollout sources | P: [SettingResolver](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/SettingResolver.php#L47) | Preserve capability with typed outcomes; separately label changed missing/null behavior |
| Built-in and custom value handlers | P: [handler contract](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Contracts/SettingTypeHandler.php#L5) | R: native types/traits, fallible conversions, typed handles |
| Condition handlers and comparison families | P: [RuleEvaluator](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/RuleEvaluator.php#L67) | R: typed constructors; B for strict operands/error policies |
| Priority, short-circuit AND, empty-condition match, variant fallthrough | P: [rule selection](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/SettingResolver.php#L150) and RuleEvaluator | Preserve; U for newly requested boolean tie policies |
| Direct versus rollout builder outcomes | P: [RuleDefinition](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Database/Migrations/RuleDefinition.php#L404) | Typed enums strengthen an already intended distinction; not an invented product feature |
| Tenant-first lookup/global fallback and grouped access | P: [queries](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/Concerns/ResolvesSettingQueries.php#L53) | R: explicit context. Separate scope table is A, not required for this capability |
| Typed classes, eager/lazy load, reload, defaults, readonly fields, saves and serialization | P: [SettingProperty](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Attributes/SettingProperty.php#L15), [loader](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Support/Settings/SettingsLoader.php#L28), [saver](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Support/Settings/SettingsSaver.php#L18) | R: structs and explicit async access. Eager-only/no group defaults/no snapshot-save are B, not complete parity |
| Context-keyed result caching and after-commit invalidation | P: [cached resolver](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/CachedSettingResolver.php#L51), [invalidation](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Support/Cache/CacheInvalidator.php#L89) | Preserve. It is not a missing PHP feature |
| CRC32, salts, resets, partial weighted/stratified rollouts | P: [CRC32](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/Crc32BucketCalculator.php#L36), [salt/reset](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Models/SettingRule.php#L235), strategy classes | Preserve exact assignment semantics. Random salt creation already occurs in rollout builders; not wholly new |
| Time bounds, overnight windows, cron, weekdays and holidays | P: [date operators](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/RuleEvaluator.php#L185), [weekday/cron](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Services/RuleEvaluator.php#L387) | R: Jiff/Spatie adapter; B for parsing/error/DST contracts not currently specified identically |
| Geo/user-agent/segment extension points | P: contracts and default drivers; geo default supplies IP without a built-in location database | Preserve capabilities; R for async external I/O |
| Masking and encryption | P: [masking](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Models/Concerns/HasMaskedValue.php#L23), [encryption](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Models/SettingValue.php#L237) | Encryption already exists and is coupled to masked settings. R: redacted wrappers; independent encryption policies/rotation tooling are additions |
| Immutability, force and deletion authorization | P: [Setting guards](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Models/Setting.php#L102) plus child/value guards | Preserve protection; actor-scoped override/reason requirements change the workflow |
| Laravel migrations with Fulcrum helpers | P: [SettingMigration extends Migration](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Database/Migrations/SettingMigration.php#L59) | Reuse framework runner/history; separate ledger was an error, now removed |
| JSON/CSV/XML/YAML/SQL, gzip, dry runs, insert/upsert/conflict modes and replacement rules | P: [ImportManager](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Support/DataPortability/ImportManager.php#L50), formatter classes | Preserve capability. New document envelopes, SQL subset and redaction markers are B/A protocol work |
| Queued imports/exports, retry settings, tenant context and job tags | P: [base job](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Jobs/FulcrumJob.php#L14), [import job](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Jobs/ImportSettingsJob.php#L59), export job and job concern | Use Laravel Rust facilities. Not evidence for a new job-management subsystem |
| Loading/saving/resolution/variant assignment events | P: src/Events and resolver/saver dispatch sites | Preserve events with safe owned Rust payloads. Not evidence for durable event delivery or a new exposure store |
| Pennant read delegation and rejected mutation operations | P: [PennantDriver](https://github.com/GaiaTools/fulcrum-settings/blob/a68dbbfcef9259db47ea84a3c1241ad3e61aebcd/src/Drivers/PennantDriver.php#L89) | R: investigate native Rust adapter. Boolean-only first scope is a deliberate limitation, not full rich-value parity |
| Commands, portability HTTP flow, worker cleanup and optional modules | P: Console/Commands, HTTP portability, lifecycle/module providers; isolation tests | Preserve core workflows in idiomatic integration; user explicitly deferred module adapter, Telescope/Horizon and excluded Spatie migration |

## Genuine Rust adaptations

Typed handles/structs, Result/Option, enums for valid variants, private-field invariants, trait implementations, borrowed call context, shared ownership, Send/Sync bounds and boxed futures are reasonable ways to express existing capabilities in Rust. Explicit async I/O and avoiding shared mutable current-user/tenant state address concurrent execution. Replacing reflection/property magic with explicit registration and explicit async load is justified.

None of these language choices requires UUID database keys, a scopes table, a new values layout, optimistic revision columns, audit storage, outbox dispatch, a job ledger or another migration framework. A behavior change inside a typed API still needs to be called a behavior change.

## Additions and altered guarantees

| Plan item | Origin/classification | Evidence and impact | Recommended disposition |
| --- | --- | --- | --- |
| Separate migration ledger/checksums/runner | A, mistaken architecture expansion | Existing helper extends Laravel Migration; no need for another execution system | Already removed; use framework migration facilities |
| Core audit table, immutable audit history and retention | A | No runtime audit sink/table found. An `audit` queue name is configuration, not an implemented auditing feature | Remove built-in persistence from baseline; user now requests a provider boundary to separate auditing packages/drivers |
| Audit provider/package integration | U, latest scope direction; not PHP parity | User explicitly wants interchangeable audit drivers rather than built-in storage | Record as optional integration direction; provider contract/driver selection need review, no audit package created |
| Transactional outbox/dispatcher and durable change-event guarantee | A | PHP dispatches events; no outbox or post-commit event replay subsystem found | Defer as a separately planned enhancement, not required Rust implementation |
| Operations/scopes/chunks tables, leases, fencing, resume and durable idempotency | A | Import job explicitly says batch idempotency is not implemented; ImportOperation is an in-memory count/connection holder | Defer. Evaluate existing Laravel queues/batches before proposing any ledger |
| Incremental committed chunk mode | A | ImportManager chunks its in-memory data inside one enclosing transaction; it does not commit/checkpoint chunks | Keep parsing/batching distinct from resumable partial application; defer latter |
| Aggregate revisions, expected-revision saves and conflict receipts | A | No definition revision/CAS protocol in PHP models/schema; request-cache metadata named revision is only a dependency fingerprint | Optional concurrency enhancement, not Rust ownership or parity requirement |
| Authoritative DB revision lookup on every evaluation | A/B | PHP result-cache hits can avoid DB queries; isolation tests explicitly exercise that | Re-review D11 default instead of calling this an optimization-only port |
| Definition cache/compiled artifacts and next-transition expiry | A implementation/consistency improvement | PHP uses result caching with TTL and generation invalidation, not the proposed two-level revision model | Assess separately; do not replace existing result-cache performance assumptions without review |
| Scopes table and removal of child tenant columns | A schema redesign | PHP stores nullable tenant_id on settings/children; existing queries already anchor relations to the selected setting | Keep under review. Explicit Rust context does not force SQL redesign |
| Inline values/remove values table | A schema redesign | PHP has a real polymorphic values table with owner-specific encryption/type conversion | Keep under review; Rust can model existing ownership with enums/relations |
| UUID row IDs, new logical IDs/sequences, epoch microseconds, key ceilings | A physical design decisions | PHP uses numeric IDs, timestamps, ordering by IDs, strings and existing indexes | Require individual justification/benchmarks; not language requirements |
| Removing explicit group storage | A/B | PHP group can be explicitly stored/changed; automatic derivation is skipped when group was changed | Do not call derived-prefix-only groups parity |
| Configurable prefer-false/prefer-true tie policies | U extension | User requested during D01; PHP only sorts by priority and returns first candidate | Retain as user-requested extension, visibly separate from parity |
| Missing versus null and absence-only get_or | R plus B | PHP resolve returns null when missing and get uses null-coalescing, so explicit null also triggers caller default | Keep the accepted Rust API direction but document changed semantics |
| Required defaults/complete group definitions | A/B restriction | PHP allows unset/null defaults and property-level fallback defaults | Re-review as a capability restriction; not compelled by Rust |
| Eager-only groups, no save, explicit editor/patches | R plus B | PHP supports lazy fields and dirty-property save to defaults; snapshot/editor separation is a design choice | Keep accepted API direction labeled as changed workflow; plan explicit async lazy/subset equivalents or document limitation |
| Atomic multi-setting group saves | A stronger guarantee | SettingsSaver iterates persists without a group transaction | Useful possible improvement; requires transaction design, not just new syntax |
| Strict booleans/numeric inputs, exact integer comparison, reject rounding | B | PHP handlers permit conversions; evaluator converts numbers to floats; percentage builders round | Document independently from typed handles; preserve agreed changes with compatibility fixtures |
| Error on regex/holiday/decryption failure | B | PHP regex returns false, holiday resolver often returns false, decryption can retain raw value | Security/correctness policy differences, not runtime-type translation |
| Rust regex default and versioned dialects | B/A compatibility design | PHP uses PCRE with stored patterns; no persisted per-pattern dialect/version | Keep explicit compatibility review; native regex cannot be claimed fully equivalent |
| Strict ISO parsing, UTC fallback, explicit DST ambiguity, microsecond limit | R plus B | PHP uses Carbon parsing/configured zones; no identical comprehensive policy found | Document changed input/temporal contract; Jiff does not require each particular policy |
| Salt materialization during import and algorithm version persistence | A/B continuity improvement | PHP already generates/reset salts and falls back to setting key; no persisted algorithm-version protocol | Preserve existing assignments; separately review rename/import semantics |
| Separate encryption providers, owner-bound envelopes, rotation jobs | A beyond P encryption | Masked values already use Laravel Crypt; no Fulcrum key/envelope/rotation subsystem | Reuse framework crypto by default; provider/security additions need targeted review |
| Independent encryption/masking flags, default-denied service actor, no CLI reveal | A/B security policy | PHP couples encryption to masked and allows reveal in CLI or Gate-authorized context | Clearly label changed flags/authorization workflows; do not describe encryption itself as new |
| Mandatory override reasons/durable audits | A/B | PHP uses force context/deletion Gate without a built-in reason/audit ledger | Delegate audit persistence to chosen provider; do not silently require an unavailable audit subsystem |
| Versioned universal portable schema and generated-SQL-subset parser | A/B protocol expansion | PHP exports model-shaped data; SqlFormatter.parse yields raw SQL for execution | Treat as explicit schema/security redesign, not format support parity |
| Strong anonymization, protected secret markers and scope remapping | A/B | PHP anonymization mostly alters descriptions/names/timestamps; condition operands remain | New semantics may be valuable but need independent fixtures/review |
| Separate explicit exposure API/dedup/durable analytics | A | PHP emits VariantAssigned on selected rollout resolution; no exposure lifecycle subsystem found | Preserve assignment events; defer analytics persistence/dedup unless independently requested |
| Core-only default/in-memory public store | A packaging/use-case extension | PHP package is Laravel-oriented and resolves through Eloquent/framework services | Accepted product direction, not necessary to Rust language use; label scope/build cost |
| Global recursion/deadline framework and historical evaluations | A safety/runtime choices | No matching package-level protocol found | Keep bounded engineering safeguards where justified; avoid inventing a standalone orchestration engine |

## D01 through D17 cross-check

| Decision | Audit result |
| --- | --- |
| D01 | Useful separation of parity and deliberate divergences; subsequent plan failed to consistently apply it |
| D02 | P custom types/settings; R typed handles; B nullable/default semantics; A codec-version protocol |
| D03 | P validated builders and intended direct/rollout exclusivity; R type-level constructors; A structured error aggregation/compiled-definition pipeline |
| D04 | P priority/AND/time bounds/fallthrough; U boolean preferences; A explicit persistent ordering; B universal encountered-error policy |
| D05 | P operator families/version semantics; B coercions/regex/default engine/error behavior; A dialect/version protocol |
| D06 | P user/tenant/context and lifecycle isolation; R async-safe ownership; A fixed snapshots/deadline/recursion facilities beyond baseline |
| D07 | P replaceable contracts; R traits/futures/ownership; A version/freshness/comparison metadata contracts beyond baseline |
| D08 | Mostly P hashing/strategies/salts/partial allocation; A algorithm versions/logical order; B strict exact percentages/import materialization |
| D09 | P scheduling/holidays/weekdays; R date library/provider; B strict parsing/timezone/errors/DST/precision policy |
| D10 | P persistence/tenancy; A almost all proposed physical schema changes and revision concurrency |
| D11 | P cache/invalidation; A/B authoritative revision model, definition cache and stronger freshness policy |
| D12 | P masking/encryption/immutability; R secret wrappers; A/B crypto/provider/rotation/actor/override policy expansions; U external auditing direction |
| D13 | P formats/transactional imports/options; A/B universal schema, SQL restriction and stronger anonymization; A resumable checkpoints |
| D14 | P typed classes and Laravel migration helpers; R explicit structs/async access; B no lazy/save/default conveniences; A concurrency/ledger; ledger already corrected |
| D15 | P Pennant-style integration/read-only behavior; R target framework bridge; B limited initial types; cache coordination is a correctness requirement, not a new store requirement |
| D16 | P jobs/events/context/retry configuration; A most proposed durable outbox/ledger/exposure architecture |
| D17 | R feature flags, semver and CI; A standalone default/use case; maintenance policies are quality choices, not runtime parity |

## Missing or reduced parity to bring back into view

The expanded infrastructure distracted from existing user workflows: lazy/selective settings loading, property-level defaults/casts/validation, readonly fields, dirty saves, only/except/keys/has and serialization; explicit group metadata; CLI wizard/rule editing and commands; existing conflict-handling modes; queue tags/context/configuration; migration helper breadth; rich Pennant values; and protected-value behavior. These need a feature checklist even where the Rust syntax changes.

Telescope/Horizon/Modules deferral, broad rather than exact Yasumi coverage, and omission of Spatie Settings migration were explicit user scope choices. They are intentional gaps/substitutions, not evidence that the PHP capabilities do not exist.

## Recommended reset

1. Use the implemented PHP capabilities as the baseline; keep source links beside requirements.
2. Retain Rust-native types/ownership/async APIs, but label every changed behavior and missing convenience.
3. Retain user-requested extensions separately, including tie policies and pluggable external auditing.
4. Remove built-in audit persistence, outbox and operation/checkpoint infrastructure from the parity baseline. Audit drivers belong to separate integrations; reliable outbox/resume designs need their own Laravel-aligned planning.
5. Keep remaining SQL changes explicitly proposed. Compare the existing five PHP configuration tables with alternatives before approving a rewrite; replacing values with scopes still changes responsibilities even if the table count is five.
6. Re-review authoritative cache reads, optimistic concurrency, crypto lifecycle, and portable schema expansion as optional improvements instead of prerequisites for a quality Rust port.
7. Do not silently erase previously accepted API decisions. Amend their classification/scope and review concrete tradeoffs with the maintainer. No implementation should begin from the earlier blanket accepted status.

No PHP source was changed and no new runtime implementation was added by this audit.

## Documentation corrections made with this audit

Removed built-in audit/outbox/operation/scope-target/chunk table definitions from the active packet and operational ERD. Amended D12/D13/D16 and the plan/milestones to separate provider-based auditing and Laravel queue/event parity from deferred outbox/resume machinery. Marked remaining SQL/API behavior changes for review instead of silently reverting them. The original proposals remain recoverable in Git history; this report records why their parity classification was wrong.
