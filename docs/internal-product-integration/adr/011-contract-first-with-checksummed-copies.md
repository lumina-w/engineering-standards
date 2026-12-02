# ADR-011. Contract-first with checksummed copies

- **Status:** Accepted on 2026-12-01. Decision: D11. Amended on 2026-12-02 (register DR-26): see the amendment below.
- **Context:** Mikairo already authors OpenAPI in docs and verifies byte-identical copies plus a structural contract test (ADR 0012 in mikairo-docs).
- **Decision:** the internal contract is authored once centrally, copied into each producer and Lumina OS with SHA-256, and verified by a shared contract test kit in CI.
- **Consequences:** contract changes require a release of the contract and coordinated PRs; drift is detected automatically.

## Amendment (2026-12-02)

The shared contract test kit was not built. Until it exists, compliance
relies on each product's own CI checks, listed as IPI-TEST-01 to 10 in
standard section 17; the kit becomes IPI-TEST-12 (SHOULD) and, once built,
replaces the product's own version of IPI-TEST-01 to 06.
