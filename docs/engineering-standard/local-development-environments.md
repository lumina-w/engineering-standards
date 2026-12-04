# Local Development Environment Standard

Status: local workstation convention effective 2026-12-04; hosted routing and
security baseline is proposed. Hosting facts are owner-confirmed or cited from
the product deployment runbooks.

This standard assigns stable `.localhost` hostnames and non-overlapping ports
to the local Lúmina W product workspaces. `.localhost` resolves to loopback.
Each independently running repository gets its own hostname and port. A
full-stack application that serves its frontend and API from one process keeps
one listener; the frontend and API share that origin until the services are
split into separate processes.

## Staging and production domains

This section defines hosted domains and is independent of the local `.localhost`
assignments below. Replace `dominio.ext` with the product's registered apex
domain. Staging exists for application services only; it does not get separate
staging hosts for product pages, documentation sites, or UI libraries.

| Surface | Production | Staging |
| --- | --- | --- |
| Product web app and API | `app.dominio.ext` and `app.dominio.ext/api/v1` | `stg.dominio.ext` and `stg.dominio.ext/api/v1` |
| Product page / landing | `dominio.ext` | No staging domain |
| Product documentation | `docs.dominio.ext` | No staging domain |
| UI library package | Published version in the package registry; no product domain | No staging domain |

The API is routed under the matching application origin, using `/api/v1` as its
base path. The front and back may run as separate services, but the deployment
routes them through the same public app domain. Frontends must use the matching
environment origin. If a product requires a different API prefix or version,
document that path in its deployment docs.

UI repositories are package libraries consumed by applications, not
independently deployed production apps. The proposed React Design System
standard specifies versioned publication to GitHub Packages, but that
publication path is not yet verified as operational. Storybook is a development
and review catalog. It may be built as a CI artifact or hosted as part of the
product documentation when needed, but that does not create a separate `stg`
domain for the library. Promote package versions through the registry/release
process, not by assigning a staging hostname.

## Domain ownership and hosting

The current operating arrangement is owner-confirmed: the product owner is the
sole domain operator; domains are registered at Namecheap and their DNS is
managed in Cloudflare. Product pages, documentation sites, and Blog W are
hosted on Vercel. Product application workloads run on the Hostinger VPS. The
VPS deployment documentation for Mi Kairo, TerraCore, OKroot, and Lúmina OS
describes Docker images published to GHCR and pulled by the VPS. No credentials,
account IDs, or DNS record values belong in this standard.

As the sole operator, keep registrar and Cloudflare account MFA and recovery
methods current, enable automatic renewal and registrar transfer lock where
available, and maintain a private inventory of each hostname, its purpose,
DNS target, hosting project, and renewal date. Make DNS changes in Cloudflare;
use the target provider's current domain instructions instead of assuming a
fixed A or CNAME record shape. Keep recovery details and tokens in the password
manager, never in Git.

Repository evidence confirms Vercel configuration for product pages and docs,
and for Blog W. Backend deployment runbooks confirm Hostinger VPS deployments
for the Django products; frontends for those products are served by their app
stacks behind Nginx. Blog W is a full-stack Next.js application with API routes
and is documented as a Vercel deployment. NullBreach also contains a
`vercel.json` and Next.js API routes, but its checked-in configuration disables
Vercel Git deployments; its active hosting target must be stated in its own
deployment runbook before treating it as an exception or aligning it with the
VPS rule.

Lúmina W's landing repository also contains a Vercel serverless contact
endpoint. Treat this as a page-owned function, not the product app API; keep its
scope limited to the landing form and document any future expansion before
adding broader product endpoints there.

## Routing and security baseline (proposed)

The following is the target convention for new deployments and for products
when their deployment topology is next changed. Existing exceptions must be
listed in the product's deployment runbook until migrated.

1. Cloudflare is the single authoritative DNS control plane. Proxy Hostinger
   app records through Cloudflare to one shared VPS reverse proxy; keep
   application containers on private Docker networks and do not publish
   per-app container ports publicly. Use Full (strict) TLS to an origin with a
   valid certificate, restrict origin web traffic to Cloudflare where practical,
   and overwrite `Host`, `X-Forwarded-For`, and `X-Forwarded-Proto` at the
   trusted edge. Applications trust forwarded headers only from that proxy.
   Keep HTTP-to-HTTPS redirection at the edge. For Vercel records, use
   DNS-only mode and let Vercel provide its edge and certificate; avoid stacking
   Cloudflare's HTTP proxy in front of Vercel by default. Vercel documents the
   proxy tradeoffs and recommends disabling an external proxy in its
   [migration guidance](https://vercel.com/kb/guide/migrate-to-vercel-from-cloudflare).
2. Serve the frontend and API from the same app origin. Route API requests at
   `/api/v1/` to the backend and all other app paths to the frontend. Keep
   internal and administration routes off public app routing unless explicitly
   required and access-controlled. If a product's API contract uses a different
   prefix, document it as a product exception rather than silently rewriting
   the contract.
3. Same-origin frontends do not need cross-origin API access. Where another
   origin must call an API, allow only the exact HTTPS origins in the backend's
   CORS and CSRF settings. Never combine credentialed requests with wildcard
   origins. Configure Django `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and
   forwarded-protocol handling to match the public host and trusted proxy.
4. For session authentication, use host-only `Secure`, `HttpOnly` cookies and an
   explicit `SameSite` policy. Keep CSRF protection enabled for unsafe requests.
   Do not set a parent-domain cookie unless a documented cross-subdomain flow
   requires it. OAuth callback URLs and allowed origins must be exact per
   environment. Token-based products document their token storage and refresh
   policy in their own security runbook.
5. Enforce HTTPS and current TLS at the edge. Add HSTS only after HTTPS is
   stable. `includeSubDomains` and `preload` require confirming every
   subdomain is HTTPS-capable and that the domain owner intends the long-lived
   commitment. Maintain one canonical hostname per surface: apex for the page,
   `app` or `stg` for the application, and `docs` for documentation. Redirect
   aliases with permanent HTTPS redirects, preserve query strings where
   applicable, and do not redirect API routes across surface hostnames.
6. Keep page, docs, and Blog W domains attached to their Vercel projects. Set
   their Cloudflare records to DNS-only, then verify the record and certificate
   in Vercel. Vercel preview URLs are for review and must not replace named
   production hostnames in public callbacks, canonical metadata, or product
   configuration. Keep VPS app records proxied by Cloudflare. Mail, ownership,
   and other non-web records use the record type and proxy mode required by
   their service.

### Current implementation notes

These notes come from checked-in source and runbooks, not live DNS or hosting
control panels. Recheck those control panels before changing a public record or
moving a deployment. Key references are `mikairo-back/docs/deployment.md`,
`luminaw-os-back/docs/operations.md`, `okroot-back/README.md`,
`terracore-back/README.md`, and each site's `vercel.json` and deployment docs.

- Mi Kairo's Nginx templates serve the frontend, `/api/`, and `/internal/` from
  the app origin. Its Django production settings enable secure cookies,
  forwarded HTTPS handling, and explicit CORS/CSRF origin lists. Its runbook
  supports Cloudflare proxying and multiple origin TLS modes.
- TerraCore serves its frontend and `/api/v1/` through Nginx on one origin and
  keeps CORS allowlists in Django. Production uses the `app` hostname. Staging
  currently reaches Nginx on a separately published origin port through a
  Cloudflare Origin Rule, rather than the shared 443 edge; record this as a
  deployment exception until migrated.
- Lúmina OS uses a shared Nginx edge with per-product upstreams, TLS
  certificates, and proxies production `os.luminaw.co` to Gunicorn/WhiteNoise.
  Its operations guide records that staging has no public hostname by owner
  decision. The production hostname differs from the proposed `app.luminaw.co`;
  both remain explicit exceptions until the owner changes their deployment
  decision and migrates DNS, edge, allowed-host, and CSRF configuration together.
- OKroot's production Nginx routes API paths to Django and other app paths to
  the frontend on one origin. Its runbook describes Hostinger and Nginx TLS.
- Cloudflare proxy coverage for VPS apps currently differs by product and
  environment: Lúmina OS production and TerraCore production are behind
  Cloudflare; TerraCore staging uses a Cloudflare Origin Rule; the shared-edge
  operations table marks OKroot and Mi Kairo production as not proxied. Mi
  Kairo's deployment runbook separately describes Cloudflare proxying for
  staging. The target is one policy for every public Hostinger app hostname:
  proxied through the shared edge on standard HTTPS, with the origin port kept
  private. DNS hosted in Cloudflare does not by itself mean proxying is enabled.
- Vercel project records should remain DNS-only under the proposed standard.
  The repository review confirms Vercel configurations but cannot establish
  live Cloudflare proxy mode or Vercel domain attachment; verify those settings
  in the provider control panels before changing DNS.
- Blog W's Next.js API routes are part of the Vercel app, so they share its
  origin and use the framework's `/api/` routes. This is a full-stack Vercel
  exception to the VPS app topology and to the `/api/v1/` REST prefix. NullBreach
  also has Next.js API routes and Vercel build configuration; the configuration
  disables Git deployments, so the live hosting target and public API prefix
  are not established by code alone. Resolve both in that product's deployment
  runbook before assigning its production domain.

## Port ranges

| Service | Port range | Convention |
| --- | --- | --- |
| Full-stack web applications | `3000-3099` | Next.js or another server that serves UI and API routes together |
| Frontend applications | `5100-5199` | Browser application dev servers |
| Backend APIs | `8000-8099` | Django or standalone API services |
| Product pages and landings | `4300-4399` | Astro or static-site dev servers |
| Documentation sites | `4400-4499` | Product and API documentation web servers |
| UI catalogs | `6000-6099` | Storybook and local component previews |
| Local databases | `55400-55499` | Host-published database ports, bound to loopback |

Never use `localhost` as a product-facing origin when a repository-specific
`.localhost` hostname is available. Bind development servers and published
container ports to `127.0.0.1`. Container-to-container health checks continue
to use service names and container ports.

## Product and repository assignments

| Product / repository | Backend | Frontend or full-stack app | Page / landing | Docs | UI |
| --- | --- | --- | --- | --- | --- |
| Lúmina W | `luminaw-back.localhost:8010` reserved | `luminaw-front.localhost:5177` reserved | `luminaw-page.localhost:4320` | Shared Lúmina docs repo `luminaw-docs.localhost:4401` | Shared design system `w-ui.localhost:6006` |
| Blog W | `blog-w-back.localhost:8005` reserved; API routes currently share the full-stack listener | `blog-w.localhost:3000`; API-docs app copy `blog-w-api-docs.localhost:3001` | `blog-w-page.localhost:4324` reserved | `blog-w-docs.localhost:4400` reserved | `blog-w-ui.localhost:6010-6012` reserved |
| Lúmina OS | `luminaw-os-back.localhost:8001` | `luminaw-os-front.localhost:5173` | `luminaw-os-page.localhost:4325` reserved | `luminaw-docs.localhost:4401` | `luminaw-os-ui.localhost:6013-6015` reserved |
| Mi Kairo | `mikairo-back.localhost:8000` | `mikairo-front.localhost:5174` | `mikairo-page.localhost:4321` | `mikairo-docs.localhost:4402` | React Storybook `6007`, Astro Storybook `6008`, React preview `6009` on `mikairo-ui.localhost` |
| OKroot | `okroot-back.localhost:8002`; API-docs backend repo `okroot-back-api-docs.localhost:8008` | `okroot-front.localhost:5175` | `okroot-page.localhost:4322` | `okroot-docs.localhost:4403` | `okroot-ui.localhost:6016-6018` reserved |
| TerraCore | `terracore-back.localhost:8003`; Redis backend `terracore-back-redis.localhost:8004`; API-docs backend repo `terracore-back-api-docs.localhost:8009` | `terracore-front.localhost:5176` | `terracore-page.localhost:4323` | `terracore-docs.localhost:4404` | `terracore-ui.localhost:6019-6021` reserved |
| wavival.dev | `wavival-dev-back.localhost:8007` reserved for a standalone local API; current serverless handlers remain with the site | `wavival-dev.localhost:4328` | Same site listener | `wavival-dev-docs.localhost:4405` reserved | `wavival-dev-ui.localhost:6022-6024` reserved |
| NullBreach | `nullbreach-back.localhost:8006` reserved for a standalone local API; current Next.js API routes remain with the product app | `nullbreach.localhost:3002` | `nullbreach.localhost:4329` | `nullbreach-docs.localhost:4406` reserved | `nullbreach-ui.localhost:6025-6027` reserved |

The `blog-w-api-docs` and `nullbreach` workspaces are full-stack applications:
their current API routes run in the same process as the web app. Their backend
reservations are for a future standalone API process, not a second listener
that exists today. Likewise, a reserved role has no server until its repo or
service is created.

## UI catalog subports

The first port in each UI range is the primary component catalog, the second
is a framework-specific catalog when needed, and the third is a static preview.
The three Mi Kairo ports represent three different targets, not three products.
Other products reserve the same three-port shape for consistent growth.

## Changes to assignments

Update the local env files, dev-server/container bindings, allowed-host and
CORS settings, test base URLs, and the affected repository setup docs together.
Check that the actual `.env*` file is ignored with `git check-ignore` before
writing it. Never commit local credentials or populated env files. Do not use
these local origins in production configuration.
