# ADR-013. Shared VPS: private network per product and internal API in production only

- **Status:** Accepted on 2026-12-02 by the owner. Amends ADR-005 and ADR-012. Amended on 2026-12-02 (register DR-24): encryption at rest, below. Amended on 2026-12-05: staging integration, below.
- **Context:** ADR-005 assumed Lúmina OS on Railway calling the products over the internet, so it chose Cloudflare Access as the default edge layer. Lúmina OS now runs on the same VPS as Mikairo, TerraCore and OKRoot, behind the shared edge proxy (`shared-edge`, versioned in `lumina-w/luminaw-os` `deploy/edge`). Mikairo's DNS is not behind Cloudflare, so Access could not protect it anyway. The owner also decided that the internal API exists only between production environments.
- **Decision:**
  1. **Edge layer (IPI-SEC-08):** a private Docker bridge network per product, `luminaw-os-<product>`, with a fixed subnet, created once by root. Only the production Lúmina OS containers that call the API (`sync`, and `web` for manual runs) and the product's production reverse proxy join it. One network per product, never a shared one, so products cannot reach each other.
  2. **Public hostnames:** the shared edge answers `404` to `/internal/` on every public hostname of every product, before proxying, so the namespace is unreachable from the internet (IPI-SEC-10).
  3. **Product proxy (IPI-SEC-09):** the `/internal/` location allows only the product's `luminaw-os-<product>` subnet and denies everything else. That subnet is never in the proxy's trusted real-IP ranges, so `$remote_addr` is the real container address.
  4. **Transport (IPI-SEC-11):** traffic that stays on the private bridge never leaves the host and MAY use plain HTTP. Anyone able to read it already has root on the host. The signed assertion (ADR-004) stays mandatory: it expires in 60 seconds and its `jti` is single use.
  5. **Production only:** the internal API is enabled only in production. Staging and development deployments of a product keep `/internal/` disabled, and Lúmina OS staging has no integrations configured. Producers prove the contract with the contract test kit against a local or CI instance instead of staging.
  6. **Runtime (amends ADR-012):** the sync scheduler is the `sync` container of the Lúmina OS production stack on the VPS (`sync_integrations due` every 5 minutes), not a Railway cron service.
- **Subnets:** `luminaw-os-mikairo` 172.30.50.0/24, `luminaw-os-terracore` 172.30.60.0/24, `luminaw-os-okroot` 172.30.70.0/24. They never overlap the edge networks (172.30.10.0/24 to 172.30.40.0/24).
- **Alternatives:** Cloudflare Access service token (rejected: Mikairo's DNS is not on Cloudflare, it costs a plan, and the call would leave the host for nothing); joining Lúmina OS to each product's edge network (rejected: products trust `X-Real-IP` from that subnet, so Lúmina OS could spoof client addresses); a staging integration (rejected by the owner).
- **Consequences:** each product's production stack attaches its proxy to `luminaw-os-<product>` and adds the subnet allow rule; the edge site of each product carries the `/internal/` deny; a product that leaves the VPS needs a new edge layer (ADR-005 alternatives) before it can stay integrated.

## Contents

<!-- toc -->
- [Amendment: encryption at rest (2026-12-02)](#amendment-encryption-at-rest-2026-12-02)
- [Amendment: staging integration (2026-12-05)](#amendment-staging-integration-2026-12-05)
<!-- tocstop -->

## Amendment: encryption at rest (2026-12-02)

The VPS offers no managed encrypted volume, and a LUKS volume would add an
unlock step to every reboot of a host shared by several products. Decision:
every copy of the Lúmina OS database that leaves the database process is
encrypted to a public key whose private key is not on the VPS, and at least
one copy is kept off the host (IPI-LOS-11, IPI-LOS-12). The live volume stays
unencrypted, protected by host access control; this residual risk is
accepted while the replica is pseudonymous and MUST be closed with an
encrypted volume before `commercial.contacts:read` is granted to any product
or a second consumer is added.

## Amendment: staging integration (2026-12-05)

The environment standard makes `stg` the place where changes are tested, with
the same topology as `prod`. With decision 5 an integration change would run
for the first time in production. The owner replaced decision 5:

1. The internal API is enabled in `stg` and `prod`. Staging Lúmina OS calls
   only staging producers, and production only production producers.
2. Staging has its own private network per product, `luminaw-os-<product>-stg`,
   joined only by the staging Lúmina OS callers and the product's staging
   proxy. Subnets: `luminaw-os-mikairo-stg` 172.30.51.0/24,
   `luminaw-os-terracore-stg` 172.30.61.0/24, `luminaw-os-okroot-stg`
   172.30.71.0/24.
3. Each environment has its own signing key pair, audiences and base URLs
   (ADR-004 already carries the environment in `iss` and `aud`), so a staging
   assertion is rejected by production and the reverse.
4. Staging carries only seeded data, never production data.
5. `local` and `dev` run on the workstation, keep `/internal/` disabled and
   prove the contract with the test kit (section 17 of the standard).

The rejected alternative "a staging integration" in this ADR is reversed.
Integrations in `stg` start when Lúmina OS has a staging environment; Lúmina
OS is not promoted beyond `dev` yet.
