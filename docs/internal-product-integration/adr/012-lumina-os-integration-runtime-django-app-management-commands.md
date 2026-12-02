# ADR-012. Lumina OS integration runtime: Django app, management commands and platform cron

- **Status:** Accepted on 2026-12-01. Decision: D15. Amended by ADR-013 (2026-12-02): the scheduler is the `sync` container of the production stack on the VPS, not a Railway cron.
- **Context:** Lumina OS has no worker, queue or scheduler; it runs on Railway.
- **Decision:** a new `integrations` app; sync implemented as management commands; scheduled by a Railway cron service running the same image; no Celery until volume requires it.
- **Alternatives:** Celery + Redis (more infrastructure); GitHub Actions schedule calling an endpoint (would require an inbound trigger endpoint).
- **Consequences:** simple operations; Railway cron availability must be confirmed `[PENDING]`.
