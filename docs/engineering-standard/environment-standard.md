# Environment Standard

- Status: Approved by the owner on 2026-12-05; amended on 2026-12-05 (every
  product has a documentation repository, `dev`
  defined as an environment, `db` and `cache` hostnames and ports for every
  product, containers per process, servers listen on every interface,
  product networks, `APP_ENV`, external services, data, backups,
  observability, parity and container settings).
  - Amended on 2026-12-17: workstation Docker Engine with Compose v2 and
    Buildx.
- Scope: every Lúmina W product repository (backends, frontends, landings,
  documentation sites and UI libraries).
- Replaces: the unmerged local development environment draft
  (`docs/local-service-domains` branch). Its hosting, routing and security
  baseline is kept here.

An environment works and deploys correctly when five things are defined:
which environments exist, how each service is reached in each one, which
configuration it reads, how it is built and started, and which version it
runs. This standard covers the first three. The
[Container Dependencies Standard](container-dependencies-standard.md) covers
how it is built and started, and the [Versioning Standard](versioning-standard.md)
covers versions.

## Contents

<!-- toc -->
- [Single source of truth](#single-source-of-truth)
- [Environments](#environments)
- [Roles](#roles)
- [Local and dev hostnames and ports](#local-and-dev-hostnames-and-ports)
- [Hosted domains (stg and prod)](#hosted-domains-stg-and-prod)
- [Environment files](#environment-files)
- [Running every environment in Docker](#running-every-environment-in-docker)
- [Operating every environment](#operating-every-environment)
  - [Product network](#product-network)
  - [Environment name](#environment-name)
  - [External services](#external-services)
  - [Data](#data)
  - [Backups](#backups)
  - [Observability](#observability)
  - [Parity](#parity)
  - [Container settings](#container-settings)
- [Hosting, routing and security](#hosting-routing-and-security)
- [Compliance](#compliance)
  - [`check-environment`](#check-environment)
<!-- tocstop -->

## Single source of truth

[`rules/environments.json`](/rules/environments.json) is the registry of
every product, its repositories, their role, their local port and their hosted
URLs. It is the only place where these values are decided.

- A product repository reads its hostname, port and URLs from the registry
  version it installs. It never assigns a port or a domain on its own.
- Changing a port, adding a repository or changing a domain is a pull request
  to this repository first, then an adoption pull request in each affected
  product repository.
- The registry version is the package version of this repository.
- Each product also has its `runner_slug`, the name its GitHub Actions
  runners use (see the [runner standard](/docs/runner-standard.md)).

## Environments

| Environment | Purpose | Source branch | Runs on |
|---|---|---|---|
| `local` | Work in progress | Any work branch | The developer workstation |
| `dev` | The state of the `dev` branch, run as it is | `dev` | The developer workstation |
| `stg` | Pre-production with production topology; where changes are tested | `stg` | Hosted |
| `prod` | Production | `main` | Hosted |

- `dev` is an environment, not a test stage: it runs what has reached the
  `dev` branch. Acceptance, QA and security testing happen in `stg`. There is
  no hosted `dev`.
- `local` and `dev` use the same hostnames and ports. A product runs one of
  them at a time on a workstation; the environment is chosen by the checked-out
  branch and the env file passed to Compose (`.env.local` or `.env.dev`).
- A port belongs to a repository role, not to a worktree. Parallel worktrees of
  the same repository never run their servers at the same time.
- `stg` exists for application services only (`api` and `app`). Pages,
  documentation sites and UI libraries have no staging environment.
- Every environment runs the same container images built from the same
  Dockerfile (see the [Container Dependencies Standard](container-dependencies-standard.md)).
  `stg` and `prod` run the same `runtime` image digest: what reaches `prod` is
  the digest that passed `stg`.

## Roles

Every service has exactly one role. The role names the local subdomain and
the port range.

| Role | What it is | Local port range |
|---|---|---|
| `api` | Backend API | `8000-8099` |
| `app` | Frontend application | `5100-5199`; full-stack applications that serve UI and API from one process use `3000-3099` |
| `page` | Product page or landing | `4300-4399` |
| `docs` | Documentation site | `4400-4499` |
| `ui` | UI library catalog: Storybook and component previews | `6000-6099` |
| `db` | The product's PostgreSQL database | First port of the product's block in `55400-55499` |
| `cache` | The product's Redis (cache and queue broker) | Second port of the product's block |
| `mail` | Mail catcher web UI (Mailpit), `local` and `dev` only | Third port of the product's block |

Each product owns a block of ten ports in `55400-55499` for its
infrastructure: `db` takes the first, `cache` the second, `mail` the third,
and the remaining seven are for infrastructure added later (a mail catcher, object storage),
assigned in the registry before use. A port appears once in the whole
registry; the regression test fails on any repetition.

## Local and dev hostnames and ports

```
{role}.{product}.localhost:{port}
```

Examples: `api.mikairo.localhost:8000`, `app.os.localhost:5173`,
`ui.mikairo.localhost:6007`, `db.mikairo.localhost:55400`,
`cache.mikairo.localhost:55401`, `mail.mikairo.localhost:55402`.

- `{product}` is the product key in the registry: `luminaw`, `os`, `blog`,
  `mikairo`, `okroot`, `terracore`, `wavival`, `nullbreach`.
- `*.localhost` resolves to loopback in current browsers and in
  `systemd-resolved`; no `/etc/hosts` entries are needed.
- Inside the container every server listens on all interfaces (`0.0.0.0`,
  or `::` with dual stack), never on `localhost` only. Compose publishes the
  port on the host's loopback only (`127.0.0.1:<port>:<port>`). A browser may
  resolve `*.localhost` to `::1` or `127.0.0.1`; both reach the service.
- Container-to-container traffic uses Compose service names and container
  ports (`postgres:5432`), never a registry hostname.
- A UI library may own more than one port (primary catalog, framework-specific
  catalog, static preview); the registry lists them as `extra_ports`.
- `db` and `cache` publish only the ports the registry assigns to the
  product, so the developer's tools reach them at `db.<product>.localhost` and
  `cache.<product>.localhost`; services inside Compose still use the service
  name.
- Never use bare `localhost` or `127.0.0.1` as a product-facing origin.
  Allowed hosts, CORS and CSRF origins, OAuth callbacks, proxy targets and test
  base URLs use the registry hostname.
- A reserved entry (`"status": "reserved"`) holds the port for a repository
  that does not exist yet. It has no server until the repository is created.
- In a monorepo every service names the same `repo` and its component folder
  in `path` (`api`, `web`, `ui`, `page`, `docs`).

## Hosted domains (stg and prod)

| Surface | Production | Staging |
|---|---|---|
| Application and API | `app.<domain>`, API at `app.<domain>/api/v1` | `stg.<domain>`, API at `stg.<domain>/api/v1` |
| Page or landing | `<domain>` | None |
| Documentation | `docs.<domain>` | None |
| UI library | A published package version, no domain | None |

- The frontend and the API share the application origin. The edge routes
  `/api/v1/` to the backend and every other path to the frontend, so the
  frontend calls the API with a relative path (`/api/v1`) and one image serves
  every environment.
- One canonical hostname per surface. Aliases (`www.`, old names) redirect
  permanently over HTTPS and never redirect API routes across surfaces.
- Exceptions are recorded in the registry as `domain_exception` and in the
  product's deployment runbook:
  - Lúmina OS is an internal tool on `os.luminaw.co`; its staging is not
    published on the edge.
  - Blog W is a full-stack Next.js application on Vercel whose `/api/` routes
    share `blog.luminaw.co`.

## Environment files

| File | Committed | Where it lives |
|---|---|---|
| `.env.example` | Yes, the only one | Repository root |
| `.env.local` | Never | Workstation |
| `.env.dev` | Never | Workstation |
| `.env.stg` | Never | Hosted: the VPS (mode `600`) or the hosting provider's environment settings |
| `.env.prod` | Never | Hosted: the VPS (mode `600`) or the hosting provider's environment settings |

- `.env.example` is the configuration contract of the repository: every
  variable the code reads, one line each, with a fictitious value and a comment
  when the name is not self-explanatory. It is the same for every environment;
  only the values change.
- Every `.env.<environment>` has exactly the variables of `.env.example`. A
  variable is added, renamed or removed in `.env.example` and in every
  environment's file in the same change.
- `.gitignore` and `.dockerignore` exclude `.env*` except `.env.example`. A
  local image build must never copy an env file into the image.
- An application refuses to start when a required variable is missing or
  empty. It never falls back to a development default outside `local` and
  `dev`.
- Variables compiled into a browser bundle (`VITE_*`, `PUBLIC_*`) are public by
  definition and never hold a secret.
- Values that differ per environment and are derivable from the registry
  (hostnames, origins, API URLs) are taken from the registry, not invented.
- Secrets for `local` and `dev` are fictitious or development-only keys. `stg`
  and `prod` never share a secret.

## Running every environment in Docker

Every repository runs in Docker in every environment, including `local` and
`dev`, so that it behaves as it does in production. The workstation has
Docker Engine with the Compose v2 and Buildx plugins, and git, and nothing
else is installed on it.

- Each repository has a multi-stage `Dockerfile` with the stages `deps`, `dev`,
  `build` and `runtime` and a `compose.yml` for `local` and `dev`, as the
  [Container Dependencies Standard](container-dependencies-standard.md)
  defines.
- `docker compose --env-file .env.local up --build` starts the repository in
  `local`; `.env.dev` starts it in `dev`. The Compose file publishes the
  registry port on `127.0.0.1`.
- One container per process. A backend's Compose project has one service
  each for the API, every worker or scheduler, `db` and `cache`, all at the
  versions production runs. The API and its workers run the same image with a
  different command; the database and the cache run their official images
  pinned by digest. A container never runs two processes under a supervisor.
- A product's database and cache belong to its backend repository's Compose
  project. Frontends, pages and documentation sites never start a database.
- Every service in Compose has a health check, and dependents start with
  `depends_on: condition: service_healthy`.
- Pages and documentation sites deployed on Vercel are built in the `build`
  stage and uploaded prebuilt (`vercel deploy --prebuilt`), so the deployed
  files are exactly the ones built and tested in Docker.
- UI libraries are built and published from the `build` stage; Storybook runs
  from the `dev` stage.

## Operating every environment

### Product network

- Each product has one Docker network, `<product>-net`. The backend
  repository's Compose file creates it (`networks: { product: { name:
  <product>-net } }`); the frontend, page and documentation Compose files join
  it as `external: true`, so the backend starts first.
- Across repositories, containers reach each other by service name on that
  network: the frontend's dev server proxies `/api/` to `http://api:<port>`.
  The browser keeps using the registry hostnames.
- Each Compose project has a fixed name, `<product>-<role>` (`name:
  mikairo-api`), so two products never share containers, volumes or
  networks by accident.

### Environment name

Every application reads `APP_ENV`, with the value `local`, `dev`, `stg` or
`prod`, and nothing else to know where it runs. Framework switches (Django
`DEBUG`, Vite `mode`) are derived from it, never set separately. An unknown or
missing value stops the application at start.

### External services

- Only `prod` talks to real providers with real money or real people. `local`,
  `dev` and `stg` use the provider's sandbox or test mode (payments) and never
  share credentials with `prod`.
- In `local` and `dev`, outgoing mail goes to Mailpit in the backend's Compose
  project (SMTP `mailpit:1025` inside the network, web UI at
  `mail.<product>.localhost`). `stg` sends only to an allowlist of internal
  addresses.

### Data

- `local` and `dev` start from fictitious seed data loaded by a committed
  command (for example `manage.py seed`). Volumes can be dropped at any time
  with `docker compose down -v`.
- `stg` holds test data only and can be reset from seeds at any time.
- Production data never leaves `prod`, unless it is anonymized as the
  [data governance](/docs/internal-product-integration/data-governance.md)
  requires.

### Backups

- `prod` and `stg` databases are backed up daily, outside the VPS, encrypted.
  `prod` keeps 30 days and `stg` 7.
- A restore is tested every month into a throwaway database, and the result
  is recorded in the product's runbook. A backup that was never restored does
  not count.

### Observability

- Applications log one JSON object per line to stdout, with the environment,
  the version and a request id. No log file inside a container.
- Errors go to the error tracker tagged with `APP_ENV` and the release
  version. `local` reports nothing.

### Parity

`stg` runs the same topology as `prod`: the same services, the same
PostgreSQL and Redis versions and the same edge configuration, only smaller.
`local` and `dev` run the same database and cache versions in Compose.

### Container settings

- Time zone `America/Bogota` in every container (`TZ=America/Bogota`), every
  database session and every application setting (Django `TIME_ZONE`).
  Timestamps are stored with their offset (`timestamptz`, Django `USE_TZ =
  True`) so they stay unambiguous.
- In `stg` and `prod`, every container declares memory and CPU limits
  (`deploy.resources.limits`) and a restart policy, so one service cannot
  starve the others on the shared VPS.

## Hosting, routing and security

Domains are registered at Namecheap and their DNS is managed in Cloudflare by
the owner, the sole domain operator. Pages, documentation sites and Blog W are
hosted on Vercel. Application workloads run on the Hostinger VPS from images
published to GHCR. No credentials, account IDs or DNS record values belong in
this standard or in any repository.

1. Cloudflare is the single DNS control plane. VPS application hostnames are
   proxied through Cloudflare to one shared reverse proxy on standard HTTPS;
   application containers stay on private Docker networks and publish no
   public ports. Use Full (strict) TLS with a valid origin certificate, and
   overwrite `Host`, `X-Forwarded-For` and `X-Forwarded-Proto` at that proxy.
   Applications trust forwarded headers only from it.
2. Vercel hostnames are DNS-only in Cloudflare; Vercel provides their edge and
   certificate. Vercel preview URLs never replace named hostnames in callbacks,
   canonical metadata or product configuration.
3. Same-origin frontends need no cross-origin API access. When another origin
   must call an API, allow only its exact HTTPS origin in CORS and CSRF
   settings, never a wildcard with credentials.
4. Session authentication uses host-only `Secure`, `HttpOnly` cookies with an
   explicit `SameSite` policy and CSRF protection on unsafe requests. No
   parent-domain cookie unless a documented cross-subdomain flow requires it.
   OAuth callback URLs are exact per environment.
5. HTTPS is enforced at the edge. HSTS is added once HTTPS is stable;
   `includeSubDomains` and `preload` only after every subdomain is confirmed
   HTTPS-capable.
6. Keep MFA and recovery current on the registrar and Cloudflare accounts,
   automatic renewal and transfer lock on, and a private inventory of each
   hostname, its target, its hosting project and its renewal date.

## Compliance

A repository complies when:

- its hostname and port in `compose.yml`, the dev server configuration, allowed
  hosts, CORS and CSRF origins and test base URLs match the registry;
- it commits only `.env.example`, and `.gitignore` and `.dockerignore` exclude
  every other `.env*`;
- `docker compose --env-file .env.local up --build` starts it with nothing
  installed on the host;
- its hosted URLs match the registry, or the registry records the exception.

### `check-environment`

`check-environment` is a shared CI job in this repo's shared workflows
([Shared workflows](/docs/shared-workflows.md)) that every product
repository calls on every pull request. It reads the registry at the version
the repository pins and fails when:

- a port, hostname or origin in `compose.yml`, the dev server configuration,
  allowed hosts, CORS and CSRF settings or test base URLs differs from the
  registry;
- Compose publishes a port that is not the repository's, or publishes it on
  an interface other than `127.0.0.1`;
- a server is configured to listen on `localhost` or `127.0.0.1` inside the
  container;
- a file named `.env` or `.env.<environment>` is tracked, or `.gitignore` or
  `.dockerignore` does not exclude them;
- `.env.example` is missing, does not define `APP_ENV`, or a variable the
  code reads is not in it;
- the Compose project name, the product network or `TZ` differs from this
  standard.

Until the job exists, reviewers check the list above.
