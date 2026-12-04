# Local Development Environment Standard

Status: local workstation convention, effective 2026-12-04.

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

UI repositories build and publish versioned packages to the configured package
registry; they are dependencies consumed by applications, not independently
deployed production apps. Storybook is a development and review catalog. It may
be built as a CI artifact or hosted as part of the product documentation when
needed, but that does not create a separate `stg` domain for the library. A
published package version is promoted through the registry/release process,
not by assigning it a staging hostname.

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
