# Internal Product Integration Standard

How a Lúmina W product exposes commercial and operational facts to Lúmina OS,
the internal back-office. This is the canonical text; the machine-readable
contract is `contracts/internal-commercial/v1/openapi.yaml` in this repo.

- **Identifier:** LW-STD-IPI
- **Version:** 1.1.0
- **Status:** Approved by the owner on 2026-12-01.
- **Last updated:** 2026-12-02.
- **Decisions:** `adr/` in this directory (ADR-001 to ADR-013).
- **Compliance:** `compliance-checklist.md` in this directory.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as in
RFC 2119. Requirement IDs are stable: they are referenced by the compliance
checklist and by the contract test kit, and are never reused for a different
requirement.

## 1. Scope

- **Producers:** every Lúmina W product that has users or customers. Today:
  TerraCore (`terracore-back`), OKRoot (`okroot-back`) and Mikairo
  (`mikairo-back`). The blog (`blog-w`) and the shared landing lead store MAY
  implement a reduced profile (section 4.3).
- **Consumer:** Lúmina OS (`luminaw-os`) is the only authorized consumer.
  Adding another consumer requires a new ADR.
- **Out of scope:** write operations into products, public APIs, payment
  provider configuration, product domain data.

## 2. Principles

1. The product is the source of truth for its own facts. Lúmina OS replicates
   them and owns every derived indicator.
2. The consumer initiates every connection. A producer never depends on the
   consumer being available.
3. A namespace is not a security boundary. Every internal endpoint is
   protected as if it were public, by three independent layers.
4. Share the minimum: allowlisted fields, opaque identifiers, aggregates
   instead of per-user activity.
5. Every commercial state change is recorded as an immutable event at the
   source, in the same transaction as the change.
6. The contract is explicit, versioned and verified by machines.
7. Nothing in the standard depends on a specific hosting, CDN or payment
   provider. Provider-specific choices are recorded per product in the
   compliance checklist.

## 3. Versioning

### 3.1 This standard

- Semantic versioning. MAJOR: a change that makes a compliant product
  non-compliant. MINOR: a new optional requirement, resource or field.
  PATCH: a clarification.
- A MAJOR version keeps the previous MAJOR supported for at least 6 months.
- Changes follow this repo's workflow (branch, PR to `main`, tag).

### 3.2 The contract

- The URL path carries the contract MAJOR: `/internal/commercial/v{MAJOR}/`.
- `info.version` of the OpenAPI document carries the full semver. A producer
  reports the version it implements in `GET /meta` (`contract_version`) and
  the standard version (`standard_version`).
- Allowed in a MINOR: new optional fields, new optional resources, new enum
  values in `EventType` and `FeatureUsage.key`. Consumers MUST ignore unknown
  fields and unknown event types.
- Not allowed without a MAJOR: removing or renaming a field, changing a type,
  making an optional field required, adding a value to the status enums of
  section 6.2 and 6.3, any write operation.
- The contract file is copied byte-identical into each producer and into
  Lúmina OS, with its SHA-256 in a `SHA256SUMS` file next to it (pattern of
  `mikairo-back/contract/`).

## 4. Interface requirements

### 4.1 Mandatory for every producer

| ID | Level | Requirement |
|---|---|---|
| IPI-API-01 | MUST | Serve the internal API under `/internal/commercial/v{MAJOR}/`, outside the public API routes. |
| IPI-API-02 | MUST | Implement `GET /meta`, `GET /health`, `GET /accounts`, `GET /accounts/{account_id}`, `GET /events` and `GET /activity/daily`. |
| IPI-API-03 | MUST | If the product sells anything, also implement `GET /plans`, `GET /subscriptions` and `GET /payments`, and declare them in `/meta.capabilities`. A product without billing answers `404` with code `capability_not_supported` on them. |
| IPI-API-04 | MUST | Allow only `GET` and `HEAD`. Any other method answers `405` with code `method_not_allowed` and an `Allow: GET, HEAD` header. |
| IPI-API-05 | MUST | Return exactly the fields of the contract schema. Unknown fields MUST NOT be returned. |
| IPI-API-06 | MUST | Use JSON in UTF-8, RFC 3339 timestamps in UTC, ISO 4217 currency codes, integer minor units for money, ISO 3166-1 alpha-2 country codes. |
| IPI-API-07 | MUST | Paginate with an opaque `cursor` and `limit` (default 100, max 500); every page carries `next_cursor` and `has_more`. |
| IPI-API-08 | MUST | Support `updated_since` on accounts, subscriptions and payments, ordered by `(updated_at, id)` ascending. |
| IPI-API-09 | MUST | Answer errors as RFC 9457 `application/problem+json` with a stable `code` from the contract's catalogue; no stack traces, SQL or internal identifiers. |
| IPI-API-10 | MUST | Keep internal routes out of every public OpenAPI schema, docs UI and sitemap, and prove it with a test. |
| IPI-API-11 | MUST | Keep the contract copy with its checksum in the repo and run a contract test in CI that fails when the served responses differ from it. |

### 4.2 Optional

| ID | Level | Requirement |
|---|---|---|
| IPI-API-12 | MAY | Implement optional resources added in later MINOR versions and declare them in `capabilities`. |
| IPI-API-13 | MAY | Send a data-free signed "nudge" to Lúmina OS so it pulls earlier (section 9). |

### 4.3 Reduced profile (blog and lead store)

A system without customer accounts (the blog) or a shared store (landing
leads) MAY implement only `meta`, `health` and an aggregate resource added in
a MINOR version, under the same security requirements. Until that resource
exists in the contract, such a system MUST NOT be integrated by direct
database credentials with write rights; a read-only role restricted to a view
of non-sensitive columns is the only accepted interim access (ADR-001,
decision D12).

## 5. Mandatory security requirements

Every requirement in this section is MUST unless stated otherwise. A product
that fails one of them is not compliant and MUST NOT enable its internal API
in production.

### 5.1 Service authentication

| ID | Requirement |
|---|---|
| IPI-SEC-01 | Every internal request carries `Authorization: Bearer <jwt>`: a JWT client assertion signed by Lúmina OS with EdDSA (Ed25519) or ES256, header `kid`, claims `iss`, `aud`, `scope`, `iat`, `exp`, `jti`, with `exp - iat` of 60 seconds or less. |
| IPI-SEC-02 | `aud` equals `<product-slug>:<environment>` and `iss` equals `lumina-os:<environment>`; any other value is rejected. |
| IPI-SEC-03 | A `jti` is accepted once: it is cached for at least 120 seconds and a repeat is rejected. Clock skew tolerance is 30 seconds at most. |
| IPI-SEC-04 | The internal namespace accepts only this authentication. User sessions, user JWTs, CSRF tokens, API keys of other systems and provider credentials are rejected, and a test proves it. |
| IPI-SEC-05 | Verification keys are public keys read from configuration (environment or secret store), never from the request. At least two `kid` are accepted at once so keys rotate without downtime, and a key is revoked by removing it from configuration, without a code change. |

### 5.2 Authorization

| ID | Requirement |
|---|---|
| IPI-SEC-06 | Each endpoint requires its scope (section 8); a missing scope answers `403` with code `insufficient_scope`. Default deny: an endpoint without a declared scope is not served. |
| IPI-SEC-07 | `commercial.contacts:read` is off by default and granted per product by configuration only. |

### 5.3 Network isolation

| ID | Requirement |
|---|---|
| IPI-SEC-08 | A network or edge authentication layer sits in front of `/internal/*`, independent of the application: a CDN service token, mutual TLS, or a private network between Lúmina OS and the product. The mechanism chosen is recorded in the product's compliance checklist. On the shared VPS the mechanism is the private network `luminaw-os-<product>` of ADR-013, one per product, joined only by the production Lúmina OS callers and the product's production proxy. |
| IPI-SEC-09 | The reverse proxy has a dedicated location for `/internal/` that enforces the edge layer, applies its own rate limit and never falls through to the frontend or the public API location. |
| IPI-SEC-10 | The origin accepts inbound HTTPS only from the CDN or overlay network; the internal namespace is never reachable on a hostname that bypasses the edge layer. On the shared VPS the shared edge answers `404` to `/internal/` on every public hostname, and the product proxy allows `/internal/` only from its `luminaw-os-<product>` subnet. |
| IPI-SEC-11 | TLS 1.2 or later end to end (CDN to origin included, certificate validated) and HSTS on the hostname. Exception: traffic on a private bridge network that never leaves the host (ADR-013) MAY use plain HTTP. |

### 5.4 Abuse protection

| ID | Requirement |
|---|---|
| IPI-SEC-12 | The internal namespace has its own rate limit (proxy and application) per key, separate from public traffic, and answers `429` with `Retry-After`. |
| IPI-SEC-13 | Query cost is bounded: page size cap, database statement timeout on the internal path (5 seconds or less), indexes on every ordering column. |

### 5.5 Audit, environments and secrets

| ID | Requirement |
|---|---|
| IPI-SEC-14 | Every internal request is logged to an append-only audit store kept for at least 1 year: time, `kid`, `jti`, scope, path, status, record count, latency. Tokens are never logged. |
| IPI-SEC-15 | The internal API is enabled only in production (ADR-013): non-production deployments of a product keep `/internal/` disabled and non-production Lúmina OS has no integrations. Production has its own key pair, audiences, base URLs and data, and any other `aud` or `iss` is rejected. |
| IPI-SEC-16 | No key or secret is committed. Variable names are documented in `.env.example`. CI runs secret scanning and dependency scanning in every repo that implements the standard. |

### 5.6 Recommended

| ID | Level | Requirement |
|---|---|---|
| IPI-SEC-17 | SHOULD | Alert on spikes of `401`/`403` on `/internal/`. |
| IPI-SEC-18 | SHOULD | Run a DAST baseline (for example OWASP ZAP) against a non-production instance of the internal namespace (local or CI) before the first production enablement and after each MAJOR. |

## 6. Data requirements

### 6.1 Vocabulary

Every producer uses these meanings. Each product documents, in its own docs,
how its models map to them and which actions count as activity.

| Term | Definition |
|---|---|
| Account | The unit that holds a subscription and would be invoiced. `account_type` is `organization` or `individual`. |
| User | A person with a login identity. In an `individual` account, user and account are the same person. |
| Organization | An `organization` account grouping one or more users. |
| Registered user | A user not deleted at the observation time. |
| Active user (W days) | A registered user with at least one qualifying action in the last W days (W = 1, 7, 30). A login alone does not qualify when the product has a better signal. |
| Inactive user | A registered user who is not active in the 30-day window. |
| Trial customer | An account whose current subscription is `trialing`. |
| Paying customer | An account with a subscription in `active` or `past_due`, on a plan with `is_paid=true`, with `billing_source` `provider` or `manual`, and at least one `succeeded` payment. |
| Licensed customer | An account entitled to a paid plan through `billing_source=license`. Counted as a customer, never as a paying customer, and excluded from revenue metrics. |
| Churned customer | A former paying customer whose subscription reached `canceled` or `expired` and did not return to `active` within the period observed. |
| Deleted account | An account erased by request or by retention policy. Only a pseudonymous tombstone remains. |

### 6.2 Subscription status

Exactly one of `trialing`, `active`, `past_due`, `canceled`, `expired`, `free`.
Orthogonal fields: `cancel_at_period_end` (boolean) and `billing_source`
(`provider`, `license`, `manual`, `none`).

### 6.3 Payment status

Exactly one of `pending`, `succeeded`, `failed`, `refunded`,
`partially_refunded`, `canceled`.

### 6.4 Event types

A producer emits every type that applies to it: `account.created`,
`account.updated`, `account.deleted`, `account.erased`,
`subscription.created`, `subscription.trial_started`,
`subscription.trial_ended`, `subscription.activated`,
`subscription.plan_changed`, `subscription.past_due`,
`subscription.cancellation_scheduled`, `subscription.canceled`,
`subscription.expired`, `subscription.reactivated`, `payment.succeeded`,
`payment.failed`, `payment.refunded`.

### 6.5 Authorized data

| May be shared | Never shared |
|---|---|
| Opaque account, subscription and payment ids | Sequential database ids |
| Account type, status, creation, update and deletion times | Domain data of the product (farm records, food scans, habits, logs, finance) |
| Country | Health or any other special-category data |
| Members count of an organization | Names or emails of `individual` accounts |
| Plan, subscription and payment facts of the contract | Card numbers, payment tokens, provider secrets, raw provider payloads |
| First-touch acquisition (source, medium, campaign) | IP addresses, user agents, geolocation |
| Daily activity aggregates and feature adoption counts | Per-user activity or free text written by users |
| Organization display name and billing contact name and email, only under `commercial.contacts:read` | Credentials, sessions, OAuth tokens |

### 6.6 Data rules

| ID | Level | Requirement |
|---|---|---|
| IPI-DATA-01 | MUST | Every entity has an opaque, stable `id` (UUID recommended). A product whose primary keys are sequential adds a separate opaque id. |
| IPI-DATA-02 | MUST | Only data in the "May be shared" column of section 6.5 leaves the product. |
| IPI-DATA-03 | MUST | The internal API has its own allowlist serializers. Public serializers are never reused or subclassed. A test asserts the exact set of keys of every response. |
| IPI-DATA-04 | MUST | Every event of section 6.4 that applies is written to an append-only outbox in the same database transaction as the state change, with a monotonically increasing `sequence` and a UUID `event_id`. |
| IPI-DATA-04a | MUST | The event cursor is gap-free in commit order: `/events` never returns an event while an event with a lower `sequence` can still commit. A database sequence alone does not guarantee it, because values are allocated at write time, not at commit, so two concurrent transactions can commit out of order and a consumer would move its cursor past an event it never received. Accepted technique: writers take one transaction-level lock before allocating `sequence` (for example a PostgreSQL advisory lock dedicated to the outbox), and readers return only events up to the committed watermark read under the same lock. |
| IPI-DATA-05 | MUST | Outbox events are kept at least 90 days. A cursor older than the retention answers `410` with code `cursor_expired`. |
| IPI-DATA-06 | MUST | At outbox go-live the producer emits one synthetic event per existing entity describing its current state, marked `data.synthetic = true`. |
| IPI-DATA-07 | MUST | `account.erased` is emitted before or within the erasure of an account; afterwards the account is only returned as a tombstone (`erased: true`, descriptive fields null). |
| IPI-DATA-08 | MUST | Payment records survive the deletion of their account: the link is pseudonymized, never cascaded, for the legal retention period. |
| IPI-DATA-09 | MUST | Every payment record stores its amount in minor units and its currency. |
| IPI-DATA-10 | MUST | Activity is reported as daily aggregates computed by the product, cut at the `reporting_timezone` declared in `/meta`. |
| IPI-DATA-11 | MUST | A product with a payment provider stores each inbound provider event once (unique provider event id), checks amount, currency and environment against its own record, and answers non-2xx when processing fails so the provider retries. |
| IPI-DATA-12 | SHOULD | First-touch acquisition (UTM source, medium, campaign) is captured at signup and exposed on the account. |
| IPI-DATA-13 | MAY | Plans expose prices in more than one currency. |

## 7. Data dictionary

The full schemas are in the contract. Summary of contract v1:

| Object | Fields |
|---|---|
| Meta | `product`, `environment`, `contract_version`, `standard_version`, `capabilities`, `reporting_timezone`, `event_retention_days`, `server_time` |
| Account | `id`, `account_type`, `status` (`active`, `suspended`, `deleted`), `created_at`, `updated_at`, `deleted_at`, `erased`, `country`, `members_count`, `current_plan_code`, `current_subscription_status`, `acquisition`, `contact`, `display_name` |
| Plan | `code`, `name`, `is_paid`, `active`, `billing_interval` (`day`, `month`, `year`), `interval_count`, `prices[]`, `custom_pricing` |
| Subscription | `id`, `account_id`, `plan_code`, `status`, `billing_source`, `cancel_at_period_end`, `trial_start`, `trial_end`, `current_period_start`, `current_period_end`, `started_at`, `canceled_at`, `ended_at`, `price`, `billing_interval`, `interval_count`, `updated_at` |
| Payment | `id`, `account_id`, `subscription_id`, `status`, `amount_minor`, `currency`, `refunded_amount_minor`, `provider`, `paid_at`, `period_start`, `period_end`, `failure_code`, `created_at`, `updated_at` |
| Event | `event_id`, `sequence`, `type`, `occurred_at`, `account_id`, `subject_id`, `data` |
| ActivityDaily | `date`, `registered_users`, `new_users`, `active_users_1d`, `active_users_7d`, `active_users_30d`, `active_accounts_30d`, `features[]` |

## 8. Scopes

| Scope | Grants |
|---|---|
| `commercial.meta:read` | `/meta`, `/health` |
| `commercial.accounts:read` | `/accounts`, `/accounts/{account_id}` without `contact` and `display_name` |
| `commercial.contacts:read` | `contact` and `display_name` of `organization` accounts |
| `commercial.subscriptions:read` | `/plans`, `/subscriptions` |
| `commercial.payments:read` | `/payments` |
| `commercial.events:read` | `/events` |
| `commercial.activity:read` | `/activity/daily` |

There is no write scope in contract v1.

## 9. Synchronization

| ID | Level | Requirement |
|---|---|---|
| IPI-SYNC-01 | MUST | Lúmina OS initiates every connection. Producers need no inbound endpoint on Lúmina OS and hold no Lúmina OS credential. |
| IPI-SYNC-02 | MUST | Lúmina OS pulls `/events` at least every 15 minutes (default 5) per product, applies events idempotently by `(product, event_id)` and stores the cursor only after the batch commits. |
| IPI-SYNC-03 | MUST | Lúmina OS runs an incremental pull (`updated_since` with a 10-minute overlap) at least hourly and a full reconciliation at least daily, recording drift per run. |
| IPI-SYNC-04 | MUST | Retries use exponential backoff with jitter (at most 5 attempts), honour `Retry-After` and never retry a `4xx` other than `408` and `429`. Timeouts: 10 seconds to connect and to read. |
| IPI-SYNC-05 | MUST | No user-facing page of Lúmina OS calls a producer synchronously; dashboards read only Lúmina OS's own store. |
| IPI-SYNC-06 | MUST | On `cursor_expired` Lúmina OS runs a full reconciliation before resuming events. |
| IPI-SYNC-07 | SHOULD | Lúmina OS alerts when a source has no successful event pull for 30 minutes or the daily drift exceeds 0.5 percent. |
| IPI-SYNC-08 | MAY | A producer sends a nudge (`product`, `latest_sequence`, signed) to trigger an immediate pull. The nudge carries no commercial data. |

## 10. Consumer requirements (Lúmina OS storage and security)

| ID | Level | Requirement |
|---|---|---|
| IPI-LOS-01 | MUST | Settings fail closed: production refuses to start with `DEBUG` on, without an explicit `SECRET_KEY`, or without an explicit host allowlist. |
| IPI-LOS-02 | MUST | Access is role-based with at least `viewer`, `analyst` and `admin`; integration status and keys are `admin` only; account-level views and exports are `analyst` or above. |
| IPI-LOS-03 | MUST | Every staff login uses MFA; login attempts are throttled; password validators are enabled. |
| IPI-LOS-04 | MUST | Replicated facts are stored in Lúmina OS's own database, keyed by `(product, external id)`, with an immutable copy of every event received. |
| IPI-LOS-05 | MUST | Derived indicators are stored separately from facts, each with the version of its definition; a formula change never rewrites stored values. |
| IPI-LOS-06 | MUST | The signing private key of each environment lives only in the platform secret store, is rotated at least every 90 days with two active `kid` during the overlap, and has a written revocation runbook. |
| IPI-LOS-07 | MUST | `account.erased` is propagated to every table and derived store within 30 days (target 72 hours); only pseudonymous financial facts required by law remain. |
| IPI-LOS-08 | MUST | Retention: events and payments for the legal accounting period, sync runs 180 days, organization contacts until erasure or 24 months after churn. Values are confirmed by legal review. |
| IPI-LOS-09 | MUST | Every sync run and every staff access to account-level data is logged; logs are kept at least 1 year. |
| IPI-LOS-10 | MUST | Only production Lúmina OS talks to producers, and only to production producers (ADR-013). A staging environment of Lúmina OS MAY exist for the application itself, with no integrations configured. |
| IPI-LOS-11 | MUST | The database and its backups are encrypted at rest. |

## 11. Derived indicators

Producers MUST NOT expose derived revenue metrics. Lúmina OS computes MRR,
ARR, churn, retention, conversion and adoption from replicated facts and keeps
the metric catalogue (definitions and versions) in its own repo. Indicators
that need history are valid only from each product's outbox go-live date, and
dashboards show that date.

## 12. Compliance

- A product is compliant when every MUST of sections 4 to 6 is met, the
  shared contract test kit passes against a local or CI instance, and the
  product's row in `compliance-checklist.md` is signed off in a PR.
- Lúmina OS is compliant when every MUST of sections 9 and 10 is met.
- An exception needs an ADR in the product's docs with an owner and an expiry
  date, and is listed in the checklist.
- The checklist is reviewed every quarter and after each MAJOR.

## 13. Adoption

- **Pilot:** Mikairo, chosen on 2026-12-01. It validates the mandatory
  resources without billing (`accounts`, `events`, `activity`).
- **Second:** TerraCore, which validates the billing resources with Wompi.
- **Third:** OKRoot, after it persists Stripe payments locally
  (IPI-DATA-09, IPI-DATA-11).
- **Later:** blog and lead store in the reduced profile.

## Change history

| Version | Date | Change |
|---|---|---|
| 1.1.0 | 2026-12-02 | ADR-013: Lúmina OS moved to the shared VPS. Default edge layer is a private network per product (`luminaw-os-<product>`) instead of Cloudflare Access; the shared edge denies `/internal/` on public hostnames; plain HTTP allowed on that host-local network; the internal API is production only (IPI-SEC-15, IPI-LOS-10 relaxed, test kit and DAST run against local or CI). Relaxes requirements only, so a 1.0.x product stays compliant. Contract unchanged (1.0.2). |
| 1.0.2 | 2026-12-02 | Clarification IPI-API-04: the `405` answer carries code `method_not_allowed`, added to the `Problem.code` catalogue (the catalogue had no code for it, so the Mikairo pilot answered `invalid_parameter`). Products on 1.0.1 that answer `405` remain compliant once they switch the code. |
| 1.0.1 | 2026-12-02 | Clarification IPI-DATA-04a: the event cursor must be gap-free in commit order (found while designing the Mikairo pilot, which already solved the same problem for its sync pull). No contract shape change. |
| 1.0.0 | 2026-12-01 | First approved version. |
