# API Reference Standard

- Status: Adopted on 2026-12-04; amended on 2026-12-05 (the committed
  `openapi.yaml` is the contract, one document for every served major
  version, `info.version` from the release tag, `uv` dependencies, `dev`
  environment, never in the public documentation sites).
- Scope: every repository in
  [`rules/environments.json`](/rules/environments.json) that exposes an
  HTTP API.

## Contents

<!-- toc -->
- [1. Purpose and scope](#1-purpose-and-scope)
- [2. The contract](#2-the-contract)
- [3. Where the reference is served](#3-where-the-reference-is-served)
- [4. Who can read it](#4-who-can-read-it)
- [5. Django services](#5-django-services)
- [6. Next.js applications](#6-nextjs-applications)
- [7. Adoption](#7-adoption)
<!-- tocstop -->

## 1. Purpose and scope

Every Lúmina W backend publishes a machine-readable OpenAPI reference and a
browsable UI for it, so developers, agents and integrators work from the
contract the code actually serves instead of from prose that drifts.

The standard applies to every repository that exposes an HTTP API: Django
services and Next.js applications with route handlers. It does not apply to
static landings or documentation sites.

## 2. The contract

1. The OpenAPI document is committed in the repository as `openapi.yaml`, and
   it is the contract the [Versioning Standard](versioning-standard.md)
   refers to. In Django it is generated from the code
   (`python manage.py spectacular --file openapi.yaml`); in Next.js it is
   written by hand (section 6).
2. CI fails when the committed `openapi.yaml` differs from what the code
   produces (Django: regenerate and compare; Next.js: the drift test). A route
   change and its contract change land in the same PR.
3. CI compares `openapi.yaml` with the one on `dev` with `oasdiff`; a breaking
   change without a new major URL version fails, as the Versioning Standard
   defines.
4. The schema route serves that same content: what developers browse is what
   CI checked.
5. One document covers every major version the backend serves. While
   `/api/v1` and `/api/v2` coexist, both are in it, and the operations of the
   version being retired are marked `deprecated: true` until they are
   removed.
6. `info.version` is the backend's semantic version, taken from the release
   tag at build time (`git describe --tags`), never typed by hand. The
   committed file carries a placeholder that the build replaces, so a release
   does not rewrite the contract.

## 3. Where the reference is served

1. The reference is served by the backend itself, on the **app domain**, in
   **every environment** (`local`, `dev`, `stg` and `prod`).
2. Staging never has a landing; it only has the app. The reference therefore
   lives on the staging app domain like any other route.
3. The reference is never served from a landing domain or a landing
   repository, and never published in a documentation repository (`*-docs`):
   those are public user guides, and the API reference is for Lúmina W
   developers only.

## 4. Who can read it

1. The reference is restricted to Lúmina W developers. In Django they are
   staff users (`is_staff`); in Next.js they are the application's admins.
2. Anonymous and non-staff requests are refused. Next.js answers `404` so the
   route does not reveal that it exists.
3. A staff browser session must be enough to open the UI, even when the API
   itself authenticates with tokens (for example JWT).

## 5. Django services

| Item | Rule |
|---|---|
| Generator | `drf-spectacular`, with `drf-spectacular-sidecar` for UI assets, declared in `pyproject.toml` and locked in `uv.lock` (see the [Container Dependencies Standard](container-dependencies-standard.md)). |
| Schema | `GET /api/v1/schema/` (OpenAPI 3) |
| Swagger UI | `GET /api/v1/docs/` |
| Redoc | `GET /api/v1/redoc/` |
| Permission | `SPECTACULAR_SETTINGS["SERVE_PERMISSIONS"] = ["rest_framework.permissions.IsAdminUser"]` |
| Authentication | `SPECTACULAR_SETTINGS["SERVE_AUTHENTICATION"]` contains `SessionAuthentication` plus the API's own default classes, so a staff session and an API token both work. |
| Assets | `SWAGGER_UI_DIST`, `SWAGGER_UI_FAVICON_HREF` and `REDOC_DIST` set to `"SIDECAR"`. No CDN: the UI loads only from the service's own static files. |
| Internal routes | Service-to-service integration routes (`/internal/...`) are excluded from the schema with a `PREPROCESSING_HOOKS` entry. |
| Schema quality | `python manage.py spectacular --validate --fail-on-warn` passes. |
| Committed contract | `openapi.yaml` at the repository root matches `python manage.py spectacular --file -` in CI. |

Required tests:

- Anonymous requests to the three routes are refused (`401` or `403`).
- An authenticated non-staff user is refused (`403`).
- A staff user gets `200` on the three routes.
- The UI pages reference only self-hosted sidecar assets.
- A schema generated with an `/internal/...` route present does not contain
  it.
- The committed `openapi.yaml` matches the generated schema.

Reference implementation: `templates/django-backend/` (`config/settings.py`,
`config/urls.py`, `config/openapi.py`, `tests/test_api_reference.py`).

## 6. Next.js applications

| Item | Rule |
|---|---|
| Document | The committed `openapi.yaml` (OpenAPI 3.1), served as JSON at `GET /api/openapi.json`. |
| UI | Swagger UI at `/api/docs`, self-hosted from the `swagger-ui-dist` (or equivalent) package. No CDN. |
| Access | Both routes check the admin session on the server and answer `404` to anyone else. |
| Drift test | A test lists every route handler (`app/**/route.ts`) and fails when one is missing from the document, or when the document lists a route that no longer exists. |

The document is written and reviewed by hand with the change that adds or
modifies a route handler; the drift test makes forgetting it a red build.

## 7. Adoption

1. New backends start from the templates and get the reference from day one.
2. Existing backends adopt it in a dedicated PR per repository, through the
   normal `dev -> stg -> main` flow.
3. A backend that cannot meet a rule records the exception and its reason in
   its own `CLAUDE.md` or README.

Gaps known on 2026-12-05, to close with each repository's adoption PR:

- `templates/django-backend/` serves the reference and passes its tests, but
  pins its dependencies in `requirements.txt` instead of `uv`, has no
  committed `openapi.yaml` and no contract check in CI.
- `templates/next-application/` has no API route handlers, so it carries no
  reference yet; section 6 applies as soon as a product adds one.
- The Lúmina OS, Mikairo, TerraCore and OKRoot backends and `blog-w` were
  adopting the 2026-12-04 version: none commits `openapi.yaml` or runs
  `oasdiff` yet.
