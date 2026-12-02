# ADR-010. Derived indicators owned by Lumina OS with versioned definitions

- **Status:** Accepted on 2026-12-01.
- **Context:** TerraCore's console MRR is wrong because it counts trials and cancelled tenants (`console/views.py:33-34`).
- **Decision:** producers expose facts only; Lumina OS computes MRR, ARR, churn, retention, conversion and adoption, storing the definition version with each value.
- **Consequences:** one metric definition across products; formula changes are auditable.
