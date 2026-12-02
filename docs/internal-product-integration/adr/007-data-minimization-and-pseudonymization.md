# ADR-007. Data minimization and pseudonymization

- **Status:** Accepted on 2026-12-01. Decisions: D6, D7.
- **Context:** OKRoot and Mikairo hold special-category (health) data; Law 1581 applies; Lumina OS would become a high-value target.
- **Decision:** opaque account ids; no B2C personal data; B2B billing contact only under an extra scope if approved; activity only as daily aggregates; no free text, IPs or instrument data.
- **Consequences:** Lumina OS cannot contact B2C users directly from synced data (acceptable; CRM contacts remain manual in `Client`); joining leads to accounts needs a separate decision (D12).
