# API Reference Standard

**Status:** Adopted on 2026-12-04 and being applied to the
Lúmina OS, Mikairo, TerraCore and OKRoot Django backends and to the blog
(Next.js). The `templates/django-backend/` starter implements it and passes
its own tests. `templates/next-application/` has no API route handlers, so it
carries no reference yet; the Next.js rules below apply as soon as a product
adds one.

## 1. Purpose and scope

Every Lúmina W backend publishes a machine-readable OpenAPI reference and a
browsable UI for it, so developers, agents and integrators work from the
contract the code actually serves instead of from prose that drifts.

The standard applies to every repository that exposes an HTTP API: Django
services and Next.js applications with route handlers. It does not apply to
static landings or documentation sites.

## 2. Where the reference is served

1. The reference is served by the backend itself, on the **app domain**, in
   **every environment** (local, `stg` and production).
2. Staging never has a landing; it only has the app. The reference therefore
   lives on the staging app domain like any other route.
3. The reference is never served from a landing domain or a landing
   repository.

## 3. Who can read it

1. The reference is restricted to Lúmina W developers. In Django they are
   staff users (`is_staff`); in Next.js they are the application's admins.
2. Anonymous and non-staff requests are refused. Next.js answers `404` so the
   route does not reveal that it exists.
3. A staff browser session must be enough to open the UI, even when the API
   itself authenticates with tokens (for example JWT).

## 4. Django services

| Item | Rule |
|---|---|
| Generator | `drf-spectacular`, with `drf-spectacular-sidecar` for UI assets. Pin both in `requirements.txt`. |
| Schema | `GET /api/v1/schema/` (OpenAPI 3) |
| Swagger UI | `GET /api/v1/docs/` |
| Redoc | `GET /api/v1/redoc/` |
| Permission | `SPECTACULAR_SETTINGS["SERVE_PERMISSIONS"] = ["rest_framework.permissions.IsAdminUser"]` |
| Authentication | `SPECTACULAR_SETTINGS["SERVE_AUTHENTICATION"]` contains `SessionAuthentication` plus the API's own default classes, so a staff session and an API token both work. |
| Assets | `SWAGGER_UI_DIST`, `SWAGGER_UI_FAVICON_HREF` and `REDOC_DIST` set to `"SIDECAR"`. No CDN: the UI loads only from the service's own static files. |
| Internal routes | Service-to-service integration routes (`/internal/...`) are excluded from the schema with a `PREPROCESSING_HOOKS` entry. |
| Schema quality | `python manage.py spectacular --validate --fail-on-warn` passes. |

Required tests:

- Anonymous requests to the three routes are refused (`401` or `403`).
- An authenticated non-staff user is refused (`403`).
- A staff user gets `200` on the three routes.
- The UI pages reference only self-hosted sidecar assets.
- A schema generated with an `/internal/...` route present does not contain
  it.

Reference implementation: `templates/django-backend/` (`config/settings.py`,
`config/urls.py`, `config/openapi.py`, `tests/test_api_reference.py`).

## 5. Next.js applications

| Item | Rule |
|---|---|
| Document | A committed OpenAPI 3.1 document, served at `GET /api/openapi.json`. |
| UI | Swagger UI at `/api/docs`, self-hosted from the `swagger-ui-dist` (or equivalent) package. No CDN. |
| Access | Both routes check the admin session on the server and answer `404` to anyone else. |
| Drift test | A test lists every route handler (`app/**/route.ts`) and fails when one is missing from the document, or when the document lists a route that no longer exists. |

The document is written and reviewed by hand with the change that adds or
modifies a route handler; the drift test makes forgetting it a red build.

## 6. Adoption

1. New backends start from the templates and get the reference from day one.
2. Existing backends adopt it in a dedicated PR per repository, through the
   normal `dev -> stg -> main` flow.
3. A backend that cannot meet a rule records the exception and its reason in
   its own `CLAUDE.md` or README.
