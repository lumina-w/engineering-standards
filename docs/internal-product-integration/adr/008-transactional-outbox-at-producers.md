# ADR-008. Transactional outbox at producers

- **Status:** Accepted on 2026-12-01.
- **Context:** OKRoot has no worker; TerraCore and Mikairo have Celery. Events must not be lost or invented.
- **Decision:** write outbox rows in the same DB transaction as the state change; monotonically increasing sequence; UUID event id; append-only; 90-day retention; no background publisher needed because the consumer pulls.
- **Consequences:** works with cron-only OKRoot; small write overhead on commercial transitions only.
