# Internal Product Integration Standard

How a Lúmina W product exposes commercial and operational facts to Lúmina OS,
the internal back-office. This is the canonical text; the machine-readable
contract is `contracts/internal-commercial/v1/openapi.yaml` in this repo.

- **Identifier:** LW-STD-IPI
- **Version:** 1.4.1
- **Status:** Approved by the owner on 2026-12-01; 1.2.0 approved on 2026-12-02; 1.3.0 proposed on 2026-12-04, pending owner approval; the 1.4.0 changes approved on 2026-12-05.
- **Last updated:** 2026-12-15.
- **Decisions:** `adr/` in this directory (ADR-001 to ADR-015).
- **Compliance:** `compliance-checklist.md` in this directory.
- **Normative companions:** the commercial model (definitions and
  indicator formulas, ADR-014), kept with Lúmina OS's internal documentation
  (`api/docs/ipi-program/commercial-model.md` in `lumina-w/luminaw`), `data-governance.md` (data classification, purpose,
  retention). Informative: `threat-model.md`.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as in
RFC 2119. Requirement IDs are stable: they are referenced by the compliance
checklist and by the contract test kit, and are never reused for a different
requirement.

## Contents

<!-- toc -->
- [1. Scope](#1-scope)
- [2. Principles](#2-principles)
- [3. Versioning](#3-versioning)
  - [3.1 This standard](#31-this-standard)
  - [3.2 The contract](#32-the-contract)
- [4. Interface requirements](#4-interface-requirements)
  - [4.1 Mandatory for every producer](#41-mandatory-for-every-producer)
  - [4.2 Optional](#42-optional)
  - [4.3 Reduced profile (blog and lead store)](#43-reduced-profile-blog-and-lead-store)
- [5. Mandatory security requirements](#5-mandatory-security-requirements)
  - [5.1 Service authentication](#51-service-authentication)
  - [5.2 Authorization](#52-authorization)
  - [5.3 Network isolation](#53-network-isolation)
  - [5.4 Abuse protection](#54-abuse-protection)
  - [5.5 Audit, environments and secrets](#55-audit-environments-and-secrets)
  - [5.6 Recommended](#56-recommended)
- [6. Data requirements](#6-data-requirements)
  - [6.1 Vocabulary](#61-vocabulary)
  - [6.2 Subscription status](#62-subscription-status)
  - [6.3 Payment status](#63-payment-status)
  - [6.4 Event types](#64-event-types)
  - [6.5 Authorized data](#65-authorized-data)
  - [6.6 Data rules](#66-data-rules)
- [7. Data dictionary](#7-data-dictionary)
- [8. Scopes](#8-scopes)
- [9. Synchronization](#9-synchronization)
- [10. Consumer requirements (Lúmina OS storage and security)](#10-consumer-requirements-lúmina-os-storage-and-security)
- [11. Derived indicators](#11-derived-indicators)
- [12. Compliance](#12-compliance)
- [13. Adoption](#13-adoption)
- [14. Reference architecture](#14-reference-architecture)
- [15. Operations](#15-operations)
  - [15.1 Observability](#151-observability)
  - [15.2 Error handling](#152-error-handling)
  - [15.3 Credential compromise procedure](#153-credential-compromise-procedure)
- [16. Events and webhooks](#16-events-and-webhooks)
- [17. Testing requirements](#17-testing-requirements)
- [18. Acceptance criteria](#18-acceptance-criteria)
- [19. Onboarding a new product](#19-onboarding-a-new-product)
- [20. Maintenance and evolution](#20-maintenance-and-evolution)
  - [20.1 Changes to this standard or the contract](#201-changes-to-this-standard-or-the-contract)
  - [20.2 Deprecation](#202-deprecation)
- [Change history](#change-history)
<!-- tocstop -->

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
  This is a deliberate exception to the 90-day deprecation period of the
  [Versioning Standard](/docs/engineering-standard/versioning-standard.md):
  Lúmina OS reads history and runs reconciliations that take longer to move
  to a new MAJOR than a frontend does.
- Changes follow this repo's workflow (branch, PR to `main`, tag) and
  section 20.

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
| IPI-API-13 | MAY | Send a data-free signed "nudge" to Lúmina OS so it pulls earlier (section 16). |
| IPI-API-14 | MAY | Implement `GET /profile` (capability `profile`, contract 1.1.0): the product's commercial profile (summary, value proposition, commercial status, production state, app, docs and API URLs per environment, reference clients, repository and other links). Every value MUST come from deployment configuration (environment variables), never hard-coded in source; an unconfigured value is `null` or an empty list. It MUST NOT carry personal data or secrets. |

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
| IPI-SEC-08 | A network or edge authentication layer sits in front of `/internal/*`, independent of the application: a CDN service token, mutual TLS, or a private network between Lúmina OS and the product. The mechanism chosen is recorded in the product's compliance checklist. On the shared VPS the mechanism is the private network `luminaw-os-<product>` of ADR-013, one per product, joined only by the production Lúmina OS callers and the product's production proxy. Staging has its own network, `luminaw-os-<product>-stg`, joined only by the staging callers and the product's staging proxy; the two never share a member. |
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
| IPI-SEC-15 | The internal API is enabled only in `stg` and `prod` (ADR-013 as amended on 2026-12-05). `stg` pairs only with `stg` and `prod` only with `prod`: each environment has its own key pair, audiences, base URLs, private network and data, and any other `aud` or `iss` is rejected. `stg` carries only seeded data, never production data. `local` and `dev` run on the workstation with `/internal/` disabled, except in the contract tests of section 17. |
| IPI-SEC-16 | No key or secret is committed. Variable names are documented in `.env.example`. CI runs secret scanning and dependency scanning in every repo that implements the standard. |

### 5.6 Recommended

| ID | Level | Requirement |
|---|---|---|
| IPI-SEC-17 | SHOULD | Alert on spikes of `401`/`403` on `/internal/`. |
| IPI-SEC-18 | SHOULD | Run a DAST baseline (for example OWASP ZAP) against a non-production instance of the internal namespace (local or CI) before the first production enablement and after each MAJOR. |

## 6. Data requirements

### 6.1 Vocabulary

Every producer uses these meanings. Each product documents, in its own docs,
how its models map to them and which actions count as activity. The full set
of commercial definitions (subscription, payment and customer states,
reactivated customer, normalization rules) is in the commercial model
(`api/docs/ipi-program/commercial-model.md` in `lumina-w/luminaw`); this
table is its summary.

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
| Reactivated customer | A churned customer whose subscription returns to `active` (`subscription.reactivated`). |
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

Data is classified in four tiers in `data-governance.md`: authorized,
authorized under conditions, restricted and prohibited. Only the first two
tiers leave a product, and the second only when its condition holds. The
prohibited tier always includes credentials, payment instrument data, raw
provider payloads, health and other special-category data, product domain
data and free text written by users.

### 6.6 Data rules

| ID | Level | Requirement |
|---|---|---|
| IPI-DATA-01 | MUST | Every entity has an opaque, stable `id` (UUID recommended). A product whose primary keys are sequential adds a separate opaque id. |
| IPI-DATA-02 | MUST | Only data of the authorized tier, and of the conditional tier when its condition holds, leaves the product (`data-governance.md`). |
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
| ProductProfile | `product`, `display_name`, `summary`, `value_proposition`, `commercial_status` (`internal`, `beta`, `presale`, `live`, `paused`, `discontinued`), `in_production`, `launched_on`, `environments[]` (`name`, `app_url`, `docs_url`, `api_url`), `clients[]` (`name`, `url`, `segment`), `links[]` (`kind`, `label`, `url`), `generated_at` |
| ActivityDaily | `date`, `registered_users`, `new_users`, `active_users_1d`, `active_users_7d`, `active_users_30d`, `active_accounts_30d`, `features[]` |

## 8. Scopes

| Scope | Grants |
|---|---|
| `commercial.meta:read` | `/meta`, `/health`, `/profile` |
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
| IPI-SYNC-07 | SHOULD | Lúmina OS alerts when a source has no successful event pull for 30 minutes or the daily drift exceeds 0.5 percent (section 15.1). |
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
| IPI-LOS-10 | MUST | Lúmina OS talks to producers only in the same environment: production Lúmina OS to production producers, staging Lúmina OS to staging producers with seeded data (ADR-013 as amended). Staging is where an integration change is rehearsed before production. |
| IPI-LOS-11 | MUST | Every copy of the database that leaves the database process (backups, dumps, exports) is encrypted before it is written, to a key whose private part is not on the same host. The live volume SHOULD be encrypted at rest, and MUST be before `commercial.contacts:read` is granted to any product or a second consumer is added (ADR-013 amendment). |
| IPI-LOS-12 | MUST | At least one encrypted backup copy is kept off the host, and a restore into an isolated database is tested after every change to the backup procedure and at least once a month, as the [Environment Standard](/docs/engineering-standard/environment-standard.md) requires for every database. |

## 11. Derived indicators

Producers MUST NOT expose derived revenue metrics. Lúmina OS computes MRR,
ARR, churn, retention, conversion, revenue, growth and adoption from
replicated facts, with the definitions and formulas of the commercial model
(ADR-014, `api/docs/ipi-program/commercial-model.md` in `lumina-w/luminaw`). Its metric catalogue records the definition version of every
stored value. Indicators that need history are valid only from each
product's outbox go-live date, and dashboards show that date.

## 12. Compliance

- A product is compliant when every MUST of sections 4 to 6, of
  `data-governance.md` and of section 17 is met in its `main` branch, its own
  tests cover the checks of section 17 in CI against a local or CI instance,
  and the product's row in `compliance-checklist.md` is signed off in a PR.
  The shared contract test kit (IPI-TEST-12) replaces the product's own
  checks once it exists.
- Lúmina OS is compliant when every MUST of sections 9, 10, 15 and 17 that
  applies to it is met.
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

## 14. Reference architecture

```
                 Internet
                    |
          shared edge (80/443)  -- answers 404 to /internal/ on public hosts
            |        |       |
   product A proxy  ...   Lúmina OS web  <-- staff (roles, MFA)
   public :80/443                |
   internal :8081 <---- luminaw-os-<product> private network ---- Lúmina OS sync
        |   (allows only that subnet,                              (pull every 5 min,
        |    sets the hop header)                                   hourly, daily)
   product app ---- product database                         Lúmina OS database
   (outbox, allowlist serializers,                           (facts, immutable events,
    assertion check, audit)                                   versioned indicators)
```

| System | Responsibility | Never does |
|---|---|---|
| Product | Source of truth of its accounts, plans, subscriptions, payments, events and activity; writes the outbox; serves the internal API; enforces sections 4 to 6 | Compute revenue metrics; call Lúmina OS for data; hold a Lúmina OS credential |
| Lúmina OS | Pulls, stores and reconciles facts; computes indicators; controls staff access | Write into a product; call a product from a user-facing page |
| Shared edge | Public TLS termination and routing; `404` on `/internal/` | Route internal traffic |
| Payment provider | Source of payment outcomes for the product | Talk to Lúmina OS |

| Entity | Source of truth |
|---|---|
| Account, user counts, activity | Product |
| Plan and price | Product backend (never the landing page) |
| Subscription and its state | Product (fed by its payment provider when it has one) |
| Payment | Product's stored record, verified against the provider (IPI-DATA-11) |
| Event history | Product outbox, copied immutably by Lúmina OS |
| Indicators | Lúmina OS |
| FX rates | Banco de la República TRM, stored by Lúmina OS |

Product-specific code lives only in the product (its mapping to the
contract). Lúmina OS has no per-product adapter: it reads one contract and
learns each product's resources from `/meta.capabilities`.

**Unavailability.** A product outage stops only its own source in Lúmina OS
(per-source isolation, circuit breaker); dashboards keep showing the last
replicated data with its freshness. A Lúmina OS outage has no effect on
products. After recovery Lúmina OS resumes from its stored cursor, or runs a
full reconciliation on `cursor_expired`.

**Evolution.** New data arrives as optional fields or resources in a contract
MINOR. A second consumer, write operations, data webhooks or a broker each
need an ADR. A product that leaves the shared VPS needs a new edge layer
from IPI-SEC-08 before it stays integrated.

## 15. Operations

### 15.1 Observability

| ID | Level | Requirement |
|---|---|---|
| IPI-OBS-01 | MUST | A producer's `/health` reports `ok` or `degraded` from its own checks (database reachable, outbox writable), without calling other systems. |
| IPI-OBS-02 | MUST | Lúmina OS records every sync run: source, kind, start, end, records read and applied, drift, outcome and error code. |
| IPI-OBS-03 | MUST | Lúmina OS shows, to `admin` only, the status of every source: last successful pull per kind, cursor, open circuit, last drift. |
| IPI-OBS-04 | SHOULD | Alerts reach the owner by email until a monitoring stack exists: no successful event pull for 30 minutes, daily drift over 0.5 percent, failed daily reconciliation, spike of `401` or `403` on `/internal/` (IPI-SEC-17), circuit open for more than 1 hour. |
| IPI-OBS-05 | SHOULD | A producer returns a `request_id` in every problem response and logs it with the audit row, so a failed sync can be traced on both sides. |

### 15.2 Error handling

| ID | Level | Requirement |
|---|---|---|
| IPI-ERR-01 | MUST | A producer answers only the codes of the contract's `Problem.code` catalogue with their status: `400` `invalid_parameter`, `invalid_cursor`, `range_too_large`; `401` `unauthenticated`, `token_expired`, `invalid_audience`, `unknown_key`, `replayed_token`; `403` `insufficient_scope`; `404` `not_found`, `capability_not_supported`; `405` `method_not_allowed`; `410` `cursor_expired`; `429` `rate_limited`; `500` `internal_error`; `503` `unavailable`. |
| IPI-ERR-02 | MUST | A `5xx` problem carries no detail beyond its code and `request_id`. |
| IPI-ERR-03 | MUST | Lúmina OS treats `401` and `403` as a configuration fault: it stops the source, records the run as failed and does not retry until an admin acts. |
| IPI-ERR-04 | MUST | Lúmina OS handles `410` by a full reconciliation (IPI-SYNC-06), `429` by honouring `Retry-After`, and `5xx`, `408` and network errors by the retry policy of IPI-SYNC-04. Any other `4xx` fails the run without retry. |
| IPI-ERR-05 | MUST | A record that fails validation in Lúmina OS (unknown enum value in a status field, missing required field) fails the batch; the cursor does not move past it. |

### 15.3 Credential compromise procedure

1. Generate a new key pair in Lúmina OS production; add its public key to
   every product's configuration as a second `kid`.
2. Switch Lúmina OS to sign with the new key; confirm one successful pull per
   product.
3. Remove the compromised `kid` from every product's configuration and
   restart the product application.
4. Review the products' internal request audit (IPI-SEC-14) for requests
   signed with the compromised `kid` since the suspected time; record the
   finding.
5. If replicated data may have left Lúmina OS, follow the incident procedure
   of `data-governance.md` section 5.
6. Record the incident and the rotation date in the compliance checklist.

Routine rotation follows steps 1 to 3 every 90 days (IPI-LOS-06).

## 16. Events and webhooks

| ID | Level | Requirement |
|---|---|---|
| IPI-EVT-01 | MUST NOT | A producer pushes commercial data to Lúmina OS. Events travel only through the pulled `/events` feed (ADR-002). |
| IPI-EVT-02 | MAY | A producer sends a nudge: `POST` to the Lúmina OS nudge endpoint over the private network, body `{product, latest_sequence}`, signed with the producer's own Ed25519 key (60-second assertion, single-use `jti`). Lúmina OS holds the producer's public key, rate limits the endpoint, ignores anything unauthenticated and only schedules an earlier pull. |
| IPI-EVT-03 | MAY | Lúmina OS sends outbound notifications (alerts, CRM updates) to tools it uses. A notification carries ids, aggregates or alert text only; personal data requires the destination to be covered by `data-governance.md` and an ADR. |
| IPI-EVT-04 | MUST | An event type is added only in a contract MINOR, and consumers ignore unknown types (section 3.2). |

## 17. Testing requirements

Each product runs these checks in CI against a local or CI instance, never
against production (IPI-SEC-15), and rehearses every integration change in
`stg` before `prod`.

| ID | Level | Check |
|---|---|---|
| IPI-TEST-01 | MUST | Negative authentication matrix on every internal endpoint: no token, expired, wrong `aud`, wrong `iss`, unknown `kid`, replayed `jti`, missing scope, valid user session, valid user JWT. All fail with the codes of IPI-ERR-01. |
| IPI-TEST-02 | MUST | Exact key set of every response object against the contract schema (IPI-API-05, IPI-DATA-03). |
| IPI-TEST-03 | MUST | No `/internal/` path in any public schema or docs (IPI-API-10). |
| IPI-TEST-04 | MUST | Every method other than `GET` and `HEAD` answers `405` with `Allow`; error bodies are valid `Problem` objects. |
| IPI-TEST-05 | MUST | Network: the proxy configuration answers `404` to `/internal/` on public hosts and denies `/internal/` from outside the private subnet (configuration test or local container test). |
| IPI-TEST-06 | MUST | Pagination, `updated_since` ordering by `(updated_at, id)`, `cursor_expired` after retention. |
| IPI-TEST-07 | MUST | Lúmina OS: role permissions per view, MFA enforced, fail-closed settings (`check --deploy`). |
| IPI-TEST-08 | MUST | Outbox: each state transition emits exactly one event in the same transaction; the cursor stays gap-free under concurrent writers. |
| IPI-TEST-09 | MUST | Erasure: after erasure the account is a tombstone and `account.erased` exists; payments survive (IPI-DATA-07, 08). |
| IPI-TEST-10 | MUST | Contract copy checksum verified in CI (IPI-API-11). |
| IPI-TEST-11 | SHOULD | DAST baseline against a local instance before first production enablement and after each MAJOR (IPI-SEC-18). |
| IPI-TEST-12 | SHOULD | Once the shared contract test kit exists, run it in CI; it replaces the product's own version of IPI-TEST-01 to 06. |

## 18. Acceptance criteria

A producer is enabled in production when all of these hold:

1. Its compliance checklist row is signed off (section 12).
2. Its privacy notice names the purpose of `data-governance.md` section 1.
3. Its production proxy is on `luminaw-os-<product>` and a request to
   `/internal/` on its public hostname from outside the VPS answers `404`
   (one non-intrusive request).
4. Lúmina OS production holds the signing key and the product holds the
   public key; the feature flag is on.
5. The first full reconciliation in Lúmina OS ends with zero drift.

The integration of a product is accepted when, after 7 days of production
sync, there is no unexplained drift, no failed run without an explanation,
and an erasure test on an account created for that purpose propagated within
72 hours.

## 19. Onboarding a new product

1. Map the product's models to the vocabulary and states
   (commercial model, `api/docs/ipi-program/commercial-model.md` in `lumina-w/luminaw`) and list its qualifying activity actions in its
   own docs.
2. Classify every field to expose (`data-governance.md`); anything outside
   the authorized tiers stops here.
3. Fix blocking defects first: payments that cascade, provider events not
   stored, sequential ids (IPI-DATA-01, 08, 09, 11).
4. Add the outbox and the synthetic go-live events (IPI-DATA-04 to 06).
5. Copy the contract with its checksum and implement the resources its
   capabilities require (sections 4, 6, 7, 8).
6. Add the internal proxy server on the private network (section 5.3,
   ADR-013).
7. Implement the checks of section 17 in CI.
8. Fill the product's column of the compliance checklist with evidence.
9. Add the product as a source in Lúmina OS (configuration only).
10. Enable in production following section 18.

## 20. Maintenance and evolution

### 20.1 Changes to this standard or the contract

- A change is a PR to `main` of this repo with the version bump of section 3
  and a change history row; a changed decision also needs an ADR or an ADR
  amendment. The repo is tagged after the merge.
- A contract release updates `SHA256SUMS`; producers and Lúmina OS copy the
  new file in coordinated PRs.
- The compliance checklist is reviewed every quarter and after each MAJOR;
  exceptions carry an owner and an expiry date.

### 20.2 Deprecation

| ID | Level | Requirement |
|---|---|---|
| IPI-DEP-01 | MUST | A field, parameter or resource is deprecated only in a MINOR: OpenAPI `deprecated: true` and a change history row naming its replacement. |
| IPI-DEP-02 | SHOULD | A producer adds `Deprecation` (RFC 9745) and `Sunset` (RFC 8594) headers on responses of deprecated resources. |
| IPI-DEP-03 | MUST | Removal happens only in the next MAJOR, at least 6 months after the deprecation, and only after Lúmina OS has stopped reading the item. |
| IPI-DEP-04 | MUST | During a MAJOR transition a producer serves both `/v{N}` and `/v{N+1}` for at least 6 months (section 3.1). |

## Change history

| Version | Date | Change |
|---|---|---|
| 1.4.1 | 2026-12-15 | Editorial: `lumina-w/luminaw-os-back` was renamed to `lumina-w/luminaw` and its documentation moved under `api/docs/`, so the commercial model is referenced as `api/docs/ipi-program/commercial-model.md` in `lumina-w/luminaw`. No requirement changes. Contract unchanged (1.1.0). |
| 1.4.0 | 2026-12-05 | Owner decisions aligning the standard with the environment standard: the internal API is enabled in `stg` too, paired only with `stg` and only with seeded data, on its own network `luminaw-os-<product>-stg` and with its own keys (IPI-SEC-08, IPI-SEC-15, IPI-LOS-10, ADR-013 amendment); restores are tested monthly (IPI-LOS-12); the 6-month MAJOR overlap is recorded as an exception to the 90-day period of the Versioning Standard (section 3.1). Contract unchanged (1.1.0). |
| 1.3.1 | 2026-12-04 | Editorial: the commercial model and ADR-014 moved to Lúmina OS's internal documentation (`docs/ipi-program/commercial-model.md` in `lumina-w/luminaw-os-back` and `docs/ipi-program/adr-014-unified-commercial-model-and-indicator-formulas.md`), since commercial definitions and indicator formulas are internal business documentation. No requirement changes. |
| 1.3.0 | 2026-12-04 | New optional resource `GET /profile` (capability `profile`, IPI-API-14) with the product's commercial profile, read with `commercial.meta:read` and sourced only from deployment configuration. Contract 1.1.0 (MINOR: new optional resource, new `Meta.capabilities` value). A 1.2.0 product stays compliant. |
| 1.2.0 | 2026-12-02 | Phase 2 completion (ADR-014, ADR-015, amendments to ADR-011 and ADR-013): `commercial-model.md` (definitions, normalization, indicator formulas) and `data-governance.md` (four data tiers, purpose, retention, IPI-GOV-*) become normative; `threat-model.md` replaces the Phase 1 model; new sections 14 to 20 (reference architecture, observability IPI-OBS-*, error handling IPI-ERR-*, compromise procedure, events and webhooks IPI-EVT-*, testing IPI-TEST-*, acceptance, onboarding, maintenance and deprecation IPI-DEP-*); compliance no longer depends on the unbuilt shared test kit; IPI-LOS-11 reworded and IPI-LOS-12 added (encrypted off-host backups). New MUSTs apply to products at their production enablement; no product is enabled yet. Contract unchanged (1.0.2). |
| 1.1.0 | 2026-12-02 | ADR-013: Lúmina OS moved to the shared VPS. Default edge layer is a private network per product (`luminaw-os-<product>`) instead of Cloudflare Access; the shared edge denies `/internal/` on public hostnames; plain HTTP allowed on that host-local network; the internal API is production only (IPI-SEC-15, IPI-LOS-10 relaxed, test kit and DAST run against local or CI). Relaxes requirements only, so a 1.0.x product stays compliant. Contract unchanged (1.0.2). |
| 1.0.2 | 2026-12-02 | Clarification IPI-API-04: the `405` answer carries code `method_not_allowed`, added to the `Problem.code` catalogue (the catalogue had no code for it, so the Mikairo pilot answered `invalid_parameter`). Products on 1.0.1 that answer `405` remain compliant once they switch the code. |
| 1.0.1 | 2026-12-02 | Clarification IPI-DATA-04a: the event cursor must be gap-free in commit order (found while designing the Mikairo pilot, which already solved the same problem for its sync pull). No contract shape change. |
| 1.0.0 | 2026-12-01 | First approved version. |
