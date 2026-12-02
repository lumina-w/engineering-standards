# ADR-006. Canonical commercial vocabulary and status model

- **Status:** Accepted on 2026-12-01. Decisions: D13, D14.
- **Context:** Status enums differ (`trial|active|past_due|cancelled` vs `active|cancelled|expired` with `free|pro`); TerraCore duplicates state on `User`.
- **Decision:** canonical `account`, subscription statuses `trialing|active|past_due|canceled|expired|free`, payment statuses, `billing_source`, `cancel_at_period_end`, and the definitions of registered, active, paying, licensed, churned and deleted (standard, section 6).
- **Consequences:** each product maps once in its adapter; Lumina OS metrics are comparable across products.
