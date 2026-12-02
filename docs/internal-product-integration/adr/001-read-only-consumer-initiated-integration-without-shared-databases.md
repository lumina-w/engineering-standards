# ADR-001. Read-only, consumer-initiated integration without shared databases

- **Status:** Accepted on 2026-12-01. Decision: D1.
- **Context:** Products must stay independent (2026-12-01 audit). No system has M2M auth today; the landings already share a Supabase table with the service role key, which shows the risk of shared data stores (R6).
- **Decision:** Lumina OS reads product data only through an HTTP contract served by each product. No shared database, replica, direct DB credentials or write operations in v1.
- **Alternatives:** read-only DB replicas or roles per product (rejected: couples Lumina OS to each schema, bypasses allowlists, exposes domain and health data); ETL tool with DB access (rejected for the same reasons).
- **Consequences:** each product must build an internal API; schema changes inside a product do not break Lumina OS; field-level control stays with the product.
