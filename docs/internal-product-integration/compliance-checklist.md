# Compliance checklist: Internal Product Integration Standard 1.2.0

One column per system. A cell is ticked only when the requirement is met in
the product's `main` branch and the evidence (file or PR) is linked in the
"Evidence" section of that product. Sign-off happens in the PR that ticks the
last MUST of a product.

Status at 2026-12-01 comes from the audit of that date (refs: terracore-back
`fcf19d9`, okroot-back `977ab13`, mikairo-back `6078328`, luminaw-os
`517f3a6`). Legend: `[x]` met, `[~]` partially met or reusable building block
exists, `[ ]` not met, `n/a` not applicable.

## Contents

<!-- toc -->
- [Producer requirements](#producer-requirements)
- [Consumer requirements (Lúmina OS)](#consumer-requirements-lúmina-os)
- [Edge mechanism per product (IPI-SEC-08)](#edge-mechanism-per-product-ipi-sec-08)
- [Exceptions](#exceptions)
- [Evidence](#evidence)
<!-- tocstop -->

## Producer requirements

| ID | Section | Requirement (short) | TerraCore | OKRoot | Mikairo (pilot) |
|---|---|---|---|---|---|
| IPI-API-01 | 4.1 | Namespace `/internal/commercial/v1/` | [ ] | [ ] | [ ] |
| IPI-API-02 | 4.1 | Mandatory resources | [ ] | [ ] | [ ] |
| IPI-API-03 | 4.1 | Billing resources and capabilities | [ ] | [ ] | n/a (no billing) |
| IPI-API-04 | 4.1 | Read-only methods | [ ] | [ ] | [ ] |
| IPI-API-05 | 4.1 | Exact contract fields | [ ] | [ ] | [ ] |
| IPI-API-06 | 4.1 | Formats (RFC 3339, ISO 4217, minor units) | [ ] | [ ] | [ ] |
| IPI-API-07 | 4.1 | Cursor pagination | [ ] | [ ] | [~] pagination classes in `core` |
| IPI-API-08 | 4.1 | `updated_since` ordering | [ ] | [ ] | [ ] |
| IPI-API-09 | 4.1 | RFC 9457 errors with stable codes | [ ] | [ ] | [~] already RFC 9457 |
| IPI-API-10 | 4.1 | Internal routes out of public schema | [ ] | [ ] (schema endpoint public today) | [~] schema not served |
| IPI-API-11 | 4.1 | Contract copy, checksum and contract test | [ ] | [ ] | [~] pattern exists for public API |
| IPI-SEC-01..05 | 5.1 | Signed assertion, `aud`/`iss`, `jti`, only this auth, key config and rotation | [ ] | [ ] | [ ] |
| IPI-SEC-06..07 | 5.2 | Scopes, default deny, contacts off | [ ] | [ ] | [ ] |
| IPI-SEC-08 | 5.3 | Edge layer on `/internal/*` (mechanism recorded below) | [ ] | [ ] | [ ] |
| IPI-SEC-09 | 5.3 | Dedicated proxy location | [ ] | [ ] | [ ] (today `/internal/` would fall through to the frontend `location /`) |
| IPI-SEC-10 | 5.3 | Origin ingress only from CDN or overlay | [ ] to confirm | [ ] to confirm | [~] Cloudflare ranges refreshed weekly |
| IPI-SEC-11 | 5.3 | TLS end to end, HSTS | [~] HSTS present | [~] HSTS present | [~] HSTS preload present |
| IPI-SEC-12 | 5.4 | Separate rate limit | [ ] | [ ] | [ ] |
| IPI-SEC-13 | 5.4 | Query cost bounded | [ ] | [ ] | [ ] |
| IPI-SEC-14 | 5.5 | Audit of internal requests | [~] `AuditEvent` | [ ] | [~] `AuditLog` |
| IPI-SEC-15 | 5.5 | Separate environments | [~] dev/stg/prod exist | [~] dev/stg/prod exist | [~] stg/prod exist |
| IPI-SEC-16 | 5.5 | No secrets, scanning in CI | [x] | [~] no dependency scan in back | [x] |
| IPI-DATA-01 | 6.6 | Opaque ids | [x] Tenant UUID | [ ] User uses sequential id | [x] User UUID |
| IPI-DATA-02..03 | 6.6 | Authorized data only, own allowlist serializers | [ ] | [ ] (health fields on `User`) | [ ] |
| IPI-DATA-04 | 6.6 | Transactional outbox | [ ] | [ ] | [~] `core.registry` hooks |
| IPI-DATA-04a | 6.6 | Gap-free cursor in commit order | [ ] | [ ] | [~] designed (mikairo-docs ADR 0015, technique of ADR 0013) |
| IPI-DATA-05 | 6.6 | 90-day retention, `cursor_expired` | [ ] | [ ] | [ ] |
| IPI-DATA-06 | 6.6 | Synthetic events at go-live | [ ] | [ ] | [ ] |
| IPI-DATA-07 | 6.6 | `account.erased` and tombstones | [ ] | [ ] | [~] deletion and purge hooks |
| IPI-DATA-08 | 6.6 | Payments survive account deletion | [ ] `Payment.tenant` CASCADE | [ ] purge cascades | n/a |
| IPI-DATA-09 | 6.6 | Amount and currency stored | [~] amount only, COP implicit | [ ] no local payments | n/a |
| IPI-DATA-10 | 6.6 | Daily activity aggregates | [ ] | [ ] (`last_login` never written) | [ ] |
| IPI-DATA-11 | 6.6 | Provider event store and verification | [~] signature and replay window, no event store | [ ] errors answered 200 | n/a |
| IPI-DATA-12 (SHOULD) | 6.6 | Acquisition capture | [ ] | [ ] | [ ] |
| IPI-GOV-01..02 | data-governance 3 | Data tiers respected, mapping and privacy notice documented | [ ] | [ ] | [ ] |
| IPI-OBS-01 | 15.1 | `/health` from own checks | [ ] | [ ] | [ ] |
| IPI-OBS-05 (SHOULD) | 15.1 | `request_id` in problems and audit | [ ] | [ ] | [ ] |
| IPI-ERR-01..02 | 15.2 | Problem codes and statuses of the catalogue, no detail on `5xx` | [ ] | [ ] | [ ] |
| IPI-EVT-01 | 16 | No data pushed to Lúmina OS | [ ] | [ ] | [ ] |
| IPI-TEST-01..10 | 17 | Conformance checks in CI | [ ] | [ ] | [ ] |
| IPI-DEP-01..04 | 20.2 | Deprecation and MAJOR overlap (applies from the first deprecation) | n/a | n/a | n/a |

## Consumer requirements (Lúmina OS)

| ID | Section | Requirement (short) | Lúmina OS |
|---|---|---|---|
| IPI-SYNC-01..06 | 9 | Pull model, idempotency, reconciliation, retries, no live calls, cursor recovery | [ ] no HTTP client or jobs |
| IPI-LOS-01 | 10 | Fail-closed settings | [ ] `DEBUG` defaults to true, fallback `SECRET_KEY` |
| IPI-LOS-02 | 10 | Roles | [ ] `login_required` only |
| IPI-LOS-03 | 10 | MFA, throttling, password validators | [ ] |
| IPI-LOS-04..05 | 10 | Own store for facts, versioned indicators | [ ] |
| IPI-LOS-06 | 10 | Signing key management | [ ] |
| IPI-LOS-07..08 | 10 | Erasure propagation, retention | [ ] |
| IPI-LOS-09 | 10 | Sync and access audit | [ ] |
| IPI-LOS-10 | 10 | Same environment only (ADR-013 as amended) | [ ] no staging stack yet |
| IPI-LOS-11 | 10 | Encrypted copies, live volume before contacts scope | [ ] to confirm on the VPS (disk and backups) |
| IPI-LOS-12 | 10 | Encrypted off-host backup, restore tested | [ ] backups unencrypted, on the VPS only |
| IPI-GOV-03..07 | data-governance 3 | Roles, access audit, erasure, rectification, retention purge | [ ] |
| IPI-OBS-02..04 | 15.1 | Sync runs recorded, admin status view, alerts | [ ] |
| IPI-ERR-03..05 | 15.2 | Error handling per code, batch fails on invalid record | [ ] |
| IPI-TEST-07 | 17 | Roles, MFA, fail-closed settings tested | [ ] |

## Edge mechanism per product (IPI-SEC-08)

| Product | Mechanism | Confirmed |
|---|---|---|
| Mikairo | Private network `luminaw-os-mikairo` 172.30.50.0/24, edge `404` on public hostnames (ADR-013) | pending cutover |
| TerraCore | Private network `luminaw-os-terracore` 172.30.60.0/24, edge `404` on public hostnames (ADR-013) | pending cutover |
| OKRoot | Private network `luminaw-os-okroot` 172.30.70.0/24, edge `404` on public hostnames (ADR-013) | pending cutover |

## Exceptions

None.

## Evidence

Add one subsection per product with links to the PRs that tick each row.
