# ADR-011. Contract-first with checksummed copies

- **Status:** Accepted on 2026-12-01. Decision: D11.
- **Context:** Mikairo already authors OpenAPI in docs and verifies byte-identical copies plus a structural contract test (ADR 0012 in mikairo-docs).
- **Decision:** the internal contract is authored once centrally, copied into each producer and Lumina OS with SHA-256, and verified by a shared contract test kit in CI.
- **Consequences:** contract changes require a release of the contract and coordinated PRs; drift is detected automatically.
