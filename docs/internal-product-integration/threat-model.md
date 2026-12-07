# Threat model

Part of LW-STD-IPI 1.2.0. Method: STRIDE per component and data flow review.
It replaces the Phase 1 threat model (2026-12-01), which assumed Cloudflare
Access, Railway hosting and staging integrations; ADR-013 removed all three,
and its 2026-12-05 amendment brought staging integrations back, isolated
from production.
Controls reference requirement IDs of `standard.md`.

## Contents

<!-- toc -->
- [1. Assets](#1-assets)
- [2. Trust boundaries and flows](#2-trust-boundaries-and-flows)
- [3. Threats and controls](#3-threats-and-controls)
- [4. Residual risks accepted](#4-residual-risks-accepted)
- [5. Credential compromise procedure](#5-credential-compromise-procedure)
<!-- tocstop -->

## 1. Assets

| ID | Asset | Location | Sensitivity |
|---|---|---|---|
| A1 | Product domain data (farm finance, health, habits) | Product databases | Critical; never leaves the product (data-governance 2) |
| A2 | Commercial facts (plans, subscriptions, payments, events) | Products; Lúmina OS replica | High, business confidential, pseudonymous |
| A3 | Organization billing contacts | Products; Lúmina OS only under `commercial.contacts:read` | High (personal data) |
| A4 | Lúmina OS signing private key | Lúmina OS production secrets | Critical: grants read on every product |
| A5 | Verification public keys and `jti` cache | Products | Medium (integrity) |
| A6 | Indicators and dashboards | Lúmina OS | High, business confidential |
| A7 | Audit logs | Products; Lúmina OS | Medium (integrity) |
| A8 | Shared edge configuration and certificates | VPS `/opt/shared-edge` | High (all public traffic) |
| A9 | Lúmina OS database backups | VPS and off-host copy | High (whole replica) |

## 2. Trust boundaries and flows

1. Internet to the shared edge (ports 80 and 443) to each product's proxy. `/internal/` answers `404` at the edge on every public hostname (IPI-SEC-10).
2. Lúmina OS `sync` and `web` containers to the product proxy over the private network `luminaw-os-<product>`, then to the product application and database (IPI-SEC-08, 09).
3. Staff browser to Lúmina OS through the shared edge.
4. Product to its payment provider (unchanged; source of payment facts).
5. Lúmina OS backups to the off-host location (IPI-LOS-12).
6. Optional, Phase 9: product to Lúmina OS nudge (no data, IPI-EVT-02).

## 3. Threats and controls

| ID | STRIDE | Threat | Likelihood | Impact | Controls |
|---|---|---|---|---|---|
| T1 | S | Internet caller reaches `/internal/` pretending to be Lúmina OS | Low | High | Edge `404`; proxy allows only the private subnet; signed assertion with `aud`, 60 s life, single-use `jti` (IPI-SEC-01 to 05, 10) |
| T2 | S | A container on the same VPS calls a product's internal API | Medium | High | Network per product, joined only by named production containers; products cannot reach each other's network; the assertion is still required, and the private key exists only in Lúmina OS (IPI-SEC-08) |
| T3 | S | Stolen user session or user JWT used on internal routes | Medium | High | The namespace accepts only the service assertion (IPI-SEC-04), proven by tests (IPI-TEST-01) |
| T4 | S | Spoofed client address through a trusted real-IP header | Low | High | The private subnet is never in the proxy's trusted real-IP ranges; the proxy sets a hop header the app requires and clears it on public locations (ADR-013) |
| T5 | T | Traffic read or altered on the host bridge | Low | Medium | Reading it needs root on the host; assertion expires in 60 s and cannot be replayed (IPI-SEC-03, 11) |
| T6 | T | Forged data injected into Lúmina OS | Low | High | Pull only; Lúmina OS accepts data only in responses to its own requests to configured base URLs; a nudge carries no data (IPI-SYNC-01, IPI-EVT-01) |
| T7 | T | Outbox rewritten at the source | Low | Medium | Append-only outbox; Lúmina OS keeps an immutable copy and reconciles daily (IPI-DATA-04, IPI-LOS-04, IPI-SYNC-03) |
| T8 | T | Shared edge misconfigured by another session, removing the `/internal/` deny | Medium | High | Edge versioned in one repo and installed by a sudo operator with `nginx -t` and backup; the product proxy subnet rule and the assertion still hold (defense in depth); a test asserts the `404` (IPI-TEST-05) |
| T9 | R | No record of who read what | Medium | Medium | Internal request audit in products (IPI-SEC-14); sync and staff access audit in Lúmina OS (IPI-LOS-09) |
| T10 | I | Internal response leaks domain, health or restricted data | Medium | Critical | Allowlist serializers and exact-key tests (IPI-DATA-03, IPI-TEST-02); data-governance tiers |
| T11 | I | Internal routes listed in public schemas | Medium | Low | Exclusion and test (IPI-API-10) |
| T12 | I | Lúmina OS breach leaks the consolidated replica | Medium | High | Minimization; roles, MFA, throttling, fail-closed settings (IPI-LOS-01 to 03); access audit |
| T13 | I | Backups leaked from the host or off-host storage | Medium | High | Backups encrypted to a public key before leaving the process, private key off the VPS (IPI-LOS-11, 12) |
| T14 | I | Live database read after a host compromise | Low | High | Residual: the live volume is not encrypted (DR-24). Accepted while data is pseudonymous; an encrypted volume is required before `commercial.contacts:read` is granted to any product or a second consumer is added |
| T15 | I | Signing private key leaked | Low | Critical | Key only in the production env file of Lúmina OS (mode 600, outside the repo); bounded by `aud`; rotation every 90 days; revocation by removing the `kid` from product config (IPI-LOS-06, IPI-SEC-05); runbook in `standard.md` 15.3 |
| T16 | I | Verbose errors leak internals | Low | Low | RFC 9457 with stable codes only (IPI-API-09, IPI-ERR-01) |
| T17 | D | Lúmina OS bug or attacker floods a product | Low | Medium | Proxy and app rate limits per key, page cap, statement timeout (IPI-SEC-12, 13) |
| T18 | D | Product outage stalls Lúmina OS | Medium | Low | Per-source isolation, timeouts, backoff, circuit breaker; dashboards read only Lúmina OS's store (IPI-SYNC-04, 05) |
| T19 | D | Shared edge down takes every product offline | Medium | High | Outside this standard; the internal path does not depend on the edge (private network), so sync keeps working |
| T20 | E | Token for one product used on another | Low | High | `aud` per product; network per product (IPI-SEC-02, 08) |
| T21 | E | Scope escalation to contacts | Low | High | `commercial.contacts:read` off by default, config-only (IPI-SEC-07) |
| T22 | E | A Lúmina OS staff user sees more than their role allows | Medium | High | Roles and permission tests (IPI-LOS-02, IPI-TEST-07) |
| T23 | E | Staging integration reaches production, or production data reaches staging | Low | High | `stg` and `prod` have separate keys, audiences and private networks, `iss` and `aud` carry the environment, and `stg` holds only seeded data (IPI-SEC-15, IPI-LOS-10) |
| T24 | S, T | Payment webhook spoofing corrupts facts at the source | Low | High | Signature checks, provider event store, amount, currency and environment checks, non-2xx on failure (IPI-DATA-11) |
| T25 | supply chain | Compromised dependency in the auth path | Low | High | Maintained JWT library, pinned versions, dependency and secret scanning in CI (IPI-SEC-16) |

## 4. Residual risks accepted

| Risk | Why accepted | Revisit when |
|---|---|---|
| T14 live database unencrypted at rest | Pseudonymous data; host access restricted; backups encrypted | Before contacts scope or a second consumer |
| Single host for every product and Lúmina OS | Cost and current scale | A product moves off the VPS (needs a new edge layer, ADR-013) |

## 5. Credential compromise procedure

See standard section 15.3.
