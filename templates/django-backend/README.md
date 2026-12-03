# Django backend starter

A minimal Python 3.14 and Django 5.2 LTS service. It has no database or
product-specific integrations. Choose and validate those for the service.
The fully pinned dependency set is in `requirements.txt`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="local-development-key"
python manage.py check
python manage.py test
python manage.py runserver
```

Set a unique secret through your secret manager and configure
`DJANGO_ALLOWED_HOSTS` as a comma-separated list for each environment.
`DJANGO_DEBUG` defaults to false. The example key is only for local tests.
The health endpoint checks the process response; it does not certify external
dependencies. Configure production hosting, security, monitoring, API contracts
and any required persistence before deployment.
