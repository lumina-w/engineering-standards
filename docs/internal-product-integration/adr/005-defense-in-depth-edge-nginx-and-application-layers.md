# ADR-005. Defense in depth: edge, reverse proxy and application layers

- **Status:** Accepted on 2026-12-01. Decision: D3. Amended by ADR-013 (2026-12-02): on the shared VPS the edge layer is a private network per product, not Cloudflare Access.
- **Context:** The internal namespace lives on public hostnames, and a namespace is not private by itself. Lúmina OS runs on Railway, whose egress IPs are not guaranteed static (inferred, pending confirmation), so a source IP allowlist alone is weak. All three products are already behind Cloudflare.
- **Decision:** three independent layers, each sufficient to block an unauthenticated caller:
  1. An edge or network authentication layer on `/internal/*` (standard IPI-SEC-08). The standard stays provider-agnostic; each product records its mechanism in the compliance checklist. Default for the current products: Cloudflare Access service token; Cloudflare mutual TLS or a private overlay network (WireGuard or Tailscale) are accepted alternatives when the plan or the topology requires them.
  2. A dedicated reverse proxy location for `/internal/` that enforces the edge layer, rate limits, and never falls through to another location (IPI-SEC-09); origin ingress limited to the CDN or overlay (IPI-SEC-10).
  3. The application-level signed assertion of ADR-004.
- **Alternatives:** overlay network only (strong, more operations, kept as accepted alternative); application layer only (rejected: single point of failure); IP allowlist only (rejected: egress not static).
- **Consequences:** edge configuration becomes part of each product's deployment and is documented in its runbook; the Cloudflare plan of each hostname must be confirmed before Phase 3.
