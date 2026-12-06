# Django backend starter

A minimal Python 3.14 and Django 5.2 LTS service with Django REST framework.
It has no product-specific integrations, and its SQLite database
(`DJANGO_SQLITE_PATH`, default `db.sqlite3`) is only a placeholder for users
and sessions. Choose and validate the real database for the service.
The fully pinned dependency set is in `requirements.txt`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="local-development-key"
python manage.py check
python manage.py test
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Set a unique secret through your secret manager and configure
`DJANGO_ALLOWED_HOSTS` as a comma-separated list for each environment.
`DJANGO_DEBUG` defaults to false. The example key is only for local tests.
The health endpoint checks the process response; it does not certify external
dependencies. Configure production hosting, security, monitoring, API contracts
and any required persistence before deployment.

## API reference

The service follows the
[API Reference Standard](https://github.com/lumina-w/engineering-standards/blob/main/docs/engineering-standard/api-reference-standard.md).
A staff user signed in through a session can open the OpenAPI schema at
`/api/v1/schema/`, Swagger UI at `/api/v1/docs/` and Redoc at `/api/v1/redoc/`;
everyone else is refused. The UI assets come from `drf-spectacular-sidecar`
through the static files, so production must serve `STATIC_ROOT` (run
`python manage.py collectstatic`). Routes under `/internal/` are excluded from
the schema by `config/openapi.py`. If the API authenticates with tokens, add
the token class to `REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"]`; the
reference keeps accepting the staff session as well. Check the schema with
`python manage.py spectacular --validate --fail-on-warn --file /dev/null`.
