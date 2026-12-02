# ADR-004. Signed JWT client assertion for machine-to-machine authentication

- **Status:** Accepted on 2026-12-01. Decision: D2.
- **Context:** No authorization server exists. Products would otherwise store shared secrets.
- **Decision:** Lumina OS signs per-request JWTs (EdDSA or ES256, `exp` <= 60 s, `aud` = product and environment, `scope`, `jti`). Products verify with pinned public keys selected by `kid`.
- **Alternatives:** OAuth 2.0 Client Credentials with an AS (good, but adds a critical new system; can be adopted later because products already verify JWTs); HMAC shared secrets (simpler, but a product breach leaks a usable credential); static API keys (rejected); mTLS only (certificate lifecycle and Railway client cert support `[PENDING]`).
- **Consequences:** products hold no secrets for this integration; Lumina OS private key needs strong protection and rotation; replay cache needed per product (Redis in TerraCore and Mikairo, DB cache in OKRoot).
