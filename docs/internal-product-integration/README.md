# Internal product integration

How Lúmina W products share commercial and operational data with Lúmina OS.
Approved on 2026-12-01.

| File | What it is |
|---|---|
| [`standard.md`](standard.md) | The Internal Product Integration Standard (LW-STD-IPI) 1.4.0: requirements MUST, SHOULD and MAY. |
| Commercial model | Normative, internal: commercial definitions, normalization rules and indicator formulas. Lives with Lúmina OS's internal documentation: `docs/ipi-program/commercial-model.md` in `lumina-w/luminaw-os-back`. |
| [`data-governance.md`](data-governance.md) | Normative: four-tier data classification, purpose, governance rules, retention, legal requirements. |
| [`threat-model.md`](threat-model.md) | STRIDE threat model of the architecture on the shared VPS. |
| [`../../contracts/internal-commercial/v1/openapi.yaml`](../../contracts/internal-commercial/v1/openapi.yaml) | OpenAPI 3.1 contract v1.1.0. `SHA256SUMS` next to it holds its checksum. |
| [`adr/`](adr/) | Architecture decision records ADR-001 to ADR-015, except ADR-014 (commercial model), which lives in `docs/ipi-program/` of `lumina-w/luminaw-os-back`. |
| [`compliance-checklist.md`](compliance-checklist.md) | Per-product compliance status with the section of each requirement, edge mechanism and exceptions. |

## Approved decisions

| Topic | Decision | Where |
|---|---|---|
| Service authentication | Short-lived JWT client assertion signed by Lúmina OS (EdDSA or ES256), audience per product and environment, scopes, single-use `jti` | ADR-004, standard 5.1 |
| Network isolation | Three layers: a private network per product on the shared VPS (`luminaw-os-<product>`, the shared edge denies `/internal/` publicly), a dedicated proxy location allowing only that subnet, and the application assertion | ADR-005, ADR-013, standard 5.3 |
| Environments | The internal API runs `stg` to `stg` with seeded data and `prod` to `prod`, each with its own network and keys; `local` and `dev` only run the contract tests | ADR-013 (amended 2026-12-05), standard 5.5 |
| Integration contract | `/internal/commercial/v1`, read-only, contract-first with checksummed copies | ADR-003, ADR-011, contract |
| Data authorized for sharing | Opaque ids, commercial facts, daily aggregates; no domain, health or B2C personal data; organization billing contact only under `commercial.contacts:read` | ADR-007, standard 6.5 |
| Synchronization | Lúmina OS pulls a transactional outbox every 5 minutes, hourly incremental and daily full reconciliation | ADR-002, ADR-008, standard 9 |
| Storage in Lúmina OS | Own database, facts keyed by product and external id, immutable event copy, versioned indicators | ADR-010, ADR-012, standard 10 |
| Security controls | Standard section 5 (producers) and section 10 (Lúmina OS) | standard 5, 10 |
| Versioning | Semver for the standard and the contract; MAJOR in the URL path; 6 months of overlap, an exception to the 90-day period of the Versioning Standard | standard 3 |
| Money | Integer minor units plus ISO 4217; consolidated reporting in COP with the daily TRM | ADR-009 |
| Pilot | Mikairo, then TerraCore, then OKRoot | standard 13 |
| Commercial model | Internal; defined with Lúmina OS's documentation | ADR-014 and the commercial model, both in `docs/ipi-program/` of `lumina-w/luminaw-os-back` |
| Data classification | Authorized, conditional, restricted, prohibited | ADR-015, `data-governance.md` |
| Encryption at rest | Encrypted off-host backups now; encrypted live volume before contacts scope or a second consumer | ADR-013 amendment, standard 10 |
| Conformance | Each product's own CI checks (standard 17) until the shared test kit exists | ADR-011 amendment |
| Events and webhooks | No data pushed to Lúmina OS; optional signed nudge; outbound notifications from Lúmina OS | ADR-002, standard 16 |
| Deprecation | Deprecated in a MINOR, removed in the next MAJOR after 6 months | standard 20.2 |

The other resolved decisions, referenced in the ADRs as D1 to D17, are:

- License customers are a separate "licensed" category in the commercial model (D13).
- OKRoot persists its Stripe payments locally (D8).
- The leads store gets a read-only role on a view (D12).
- The blog is integrated later, with aggregates only (D16).
- History starts at outbox go-live, with synthetic initial events (D17).
- Retention values are working defaults until the legal review under Law 1581 of 2012 (D14).
- The price catalogue alignment is a business decision owned by each product (D10). Approved on 2026-12-02: each backend is the single source of prices, and a negotiated price (TerraCore Enterprise) is stored on the subscription with `custom_pricing` on the plan.
