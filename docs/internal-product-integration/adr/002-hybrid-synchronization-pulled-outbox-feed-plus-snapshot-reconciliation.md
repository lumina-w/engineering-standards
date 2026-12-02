# ADR-002. Hybrid synchronization: pulled outbox feed plus snapshot reconciliation

- **Status:** Accepted on 2026-12-01. Decision: D1.
- **Context:** All products overwrite commercial state in place (R7); polling snapshots alone cannot recover transitions. Push webhooks would require an inbound public endpoint on Lumina OS and retry queues in every product.
- **Decision:** products write an append-only transactional outbox; Lumina OS pulls `/events` every 5 minutes, runs hourly incremental and daily full reconciliation. Optional data-free nudge webhook later.
- **Alternatives:** polling only; push webhooks; message broker.
- **Consequences:** minutes of latency; durable history at source; no inbound attack surface on Lumina OS; 90-day outbox retention bounds recoverable outages.
