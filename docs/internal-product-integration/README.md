# Internal product integration

How Lúmina W products share commercial and operational data with Lúmina OS.
Approved on 2026-12-01.

| File | What it is |
|---|---|
| [`standard.md`](standard.md) | The Internal Product Integration Standard (LW-STD-IPI) 1.0.2: requirements MUST, SHOULD and MAY. |
| [`../../contracts/internal-commercial/v1/openapi.yaml`](../../contracts/internal-commercial/v1/openapi.yaml) | OpenAPI 3.1 contract v1.0.2. `SHA256SUMS` next to it holds its checksum. |
| [`adr/`](adr/) | Architecture decision records ADR-001 to ADR-013. |
| [`compliance-checklist.md`](compliance-checklist.md) | Per-product compliance status, edge mechanism and exceptions. |

## Approved decisions

| Topic | Decision | Where |
|---|---|---|
| Service authentication | Short-lived JWT client assertion signed by Lúmina OS (EdDSA or ES256), audience per product and environment, scopes, single-use `jti` | ADR-004, standard 5.1 |
| Network isolation | Three layers: a private network per product on the shared VPS (`luminaw-os-<product>`, the shared edge denies `/internal/` publicly), a dedicated proxy location allowing only that subnet, and the application assertion | ADR-005, ADR-013, standard 5.3 |
| Environments | The internal API runs only between production environments; staging has no integrations | ADR-013, standard 5.5 |
| Integration contract | `/internal/commercial/v1`, read-only, contract-first with checksummed copies | ADR-003, ADR-011, contract |
| Data authorized for sharing | Opaque ids, commercial facts, daily aggregates; no domain, health or B2C personal data; organization billing contact only under `commercial.contacts:read` | ADR-007, standard 6.5 |
| Synchronization | Lúmina OS pulls a transactional outbox every 5 minutes, hourly incremental and daily full reconciliation | ADR-002, ADR-008, standard 9 |
| Storage in Lúmina OS | Own database, facts keyed by product and external id, immutable event copy, versioned indicators | ADR-010, ADR-012, standard 10 |
| Security controls | Standard section 5 (producers) and section 10 (Lúmina OS) | standard 5, 10 |
| Versioning | Semver for the standard and the contract; MAJOR in the URL path; 6 months of overlap | standard 3 |
| Money | Integer minor units plus ISO 4217; consolidated reporting in COP with the daily TRM | ADR-009 |
| Pilot | Mikairo, then TerraCore, then OKRoot | standard 13 |

The other resolved decisions, referenced in the ADRs as D1 to D17, are:

- License customers are a separate "licensed" category, outside MRR (D13).
- OKRoot persists its Stripe payments locally (D8).
- The leads store gets a read-only role on a view (D12).
- The blog is integrated later, with aggregates only (D16).
- History starts at outbox go-live, with synthetic initial events (D17).
- Retention values are working defaults until the legal review under Law 1581 of 2012 (D14).
- The price catalogue alignment is a business decision owned by each product (D10).
