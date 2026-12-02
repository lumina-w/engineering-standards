# ADR-009. Money representation and consolidated currency

- **Status:** Accepted on 2026-12-01. Decision: D9.
- **Context:** TerraCore stores COP cents without currency; OKRoot charges USD in Stripe but advertises COP.
- **Decision:** integer minor units plus ISO 4217 on every amount; Lumina OS reports per currency and consolidates into one reporting currency using a stored daily FX rate with its source.
- **Consequences:** TerraCore adds a currency column (default COP); FX source must be chosen.
