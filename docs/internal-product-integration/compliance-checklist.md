# Compliance checklist: Internal Product Integration Standard 1.1.0

One column per system. A cell is ticked only when the requirement is met in
the product's `main` branch and the evidence (file or PR) is linked in the
"Evidence" section of that product. Sign-off happens in the PR that ticks the
last MUST of a product.

Status at 2026-12-01 comes from the audit of that date (refs: terracore-back
`fcf19d9`, okroot-back `977ab13`, mikairo-back `6078328`, luminaw-os
`517f3a6`). Legend: `[x]` met, `[~]` partially met or reusable building block
exists, `[ ]` not met, `n/a` not applicable.

## Producer requirements

| ID | Requirement (short) | TerraCore | OKRoot | Mikairo (pilot) |
|---|---|---|---|---|
| IPI-API-01 | Namespace `/internal/commercial/v1/` | [ ] | [ ] | [ ] |
| IPI-API-02 | Mandatory resources | [ ] | [ ] | [ ] |
| IPI-API-03 | Billing resources and capabilities | [ ] | [ ] | n/a (no billing) |
| IPI-API-04 | Read-only methods | [ ] | [ ] | [ ] |
| IPI-API-05 | Exact contract fields | [ ] | [ ] | [ ] |
| IPI-API-06 | Formats (RFC 3339, ISO 4217, minor units) | [ ] | [ ] | [ ] |
| IPI-API-07 | Cursor pagination | [ ] | [ ] | [~] pagination classes in `core` |
| IPI-API-08 | `updated_since` ordering | [ ] | [ ] | [ ] |
| IPI-API-09 | RFC 9457 errors with stable codes | [ ] | [ ] | [~] already RFC 9457 |
| IPI-API-10 | Internal routes out of public schema | [ ] | [ ] (schema endpoint public today) | [~] schema not served |
| IPI-API-11 | Contract copy, checksum and contract test | [ ] | [ ] | [~] pattern exists for public API |
| IPI-SEC-01..05 | Signed assertion, `aud`/`iss`, `jti`, only this auth, key config and rotation | [ ] | [ ] | [ ] |
| IPI-SEC-06..07 | Scopes, default deny, contacts off | [ ] | [ ] | [ ] |
| IPI-SEC-08 | Edge layer on `/internal/*` (mechanism recorded below) | [ ] | [ ] | [ ] |
| IPI-SEC-09 | Dedicated proxy location | [ ] | [ ] | [ ] (today `/internal/` would fall through to the frontend `location /`) |
| IPI-SEC-10 | Origin ingress only from CDN or overlay | [ ] to confirm | [ ] to confirm | [~] Cloudflare ranges refreshed weekly |
| IPI-SEC-11 | TLS end to end, HSTS | [~] HSTS present | [~] HSTS present | [~] HSTS preload present |
| IPI-SEC-12 | Separate rate limit | [ ] | [ ] | [ ] |
| IPI-SEC-13 | Query cost bounded | [ ] | [ ] | [ ] |
| IPI-SEC-14 | Audit of internal requests | [~] `AuditEvent` | [ ] | [~] `AuditLog` |
| IPI-SEC-15 | Separate environments | [~] dev/stg/prod exist | [~] dev/stg/prod exist | [~] stg/prod exist |
| IPI-SEC-16 | No secrets, scanning in CI | [x] | [~] no dependency scan in back | [x] |
| IPI-DATA-01 | Opaque ids | [x] Tenant UUID | [ ] User uses sequential id | [x] User UUID |
| IPI-DATA-02..03 | Authorized data only, own allowlist serializers | [ ] | [ ] (health fields on `User`) | [ ] |
| IPI-DATA-04 | Transactional outbox | [ ] | [ ] | [~] `core.registry` hooks |
| IPI-DATA-04a | Gap-free cursor in commit order | [ ] | [ ] | [~] designed (mikairo-docs ADR 0015, technique of ADR 0013) |
| IPI-DATA-05 | 90-day retention, `cursor_expired` | [ ] | [ ] | [ ] |
| IPI-DATA-06 | Synthetic events at go-live | [ ] | [ ] | [ ] |
| IPI-DATA-07 | `account.erased` and tombstones | [ ] | [ ] | [~] deletion and purge hooks |
| IPI-DATA-08 | Payments survive account deletion | [ ] `Payment.tenant` CASCADE | [ ] purge cascades | n/a |
| IPI-DATA-09 | Amount and currency stored | [~] amount only, COP implicit | [ ] no local payments | n/a |
| IPI-DATA-10 | Daily activity aggregates | [ ] | [ ] (`last_login` never written) | [ ] |
| IPI-DATA-11 | Provider event store and verification | [~] signature and replay window, no event store | [ ] errors answered 200 | n/a |
| IPI-DATA-12 (SHOULD) | Acquisition capture | [ ] | [ ] | [ ] |

## Consumer requirements (Lúmina OS)

| ID | Requirement (short) | Lúmina OS |
|---|---|---|
| IPI-SYNC-01..06 | Pull model, idempotency, reconciliation, retries, no live calls, cursor recovery | [ ] no HTTP client or jobs |
| IPI-LOS-01 | Fail-closed settings | [ ] `DEBUG` defaults to true, fallback `SECRET_KEY` |
| IPI-LOS-02 | Roles | [ ] `login_required` only |
| IPI-LOS-03 | MFA, throttling, password validators | [ ] |
| IPI-LOS-04..05 | Own store for facts, versioned indicators | [ ] |
| IPI-LOS-06 | Signing key management | [ ] |
| IPI-LOS-07..08 | Erasure propagation, retention | [ ] |
| IPI-LOS-09 | Sync and access audit | [ ] |
| IPI-LOS-10 | Production only (ADR-013) | [ ] staging stack without integrations |
| IPI-LOS-11 | Encryption at rest | [ ] to confirm on the VPS (disk and backups) |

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
