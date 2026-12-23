# Django Starter (Minimal)

A small Django REST API starter: email sign-in with JWT, tests and CI. Nothing else.

## Requirements

- Python 3.12 or newer (tested on 3.12 and 3.15)
- SQLite by default, or PostgreSQL through `DATABASE_URL`
- Docker, only if you want to run the container image

Built with Django 6.1, Django REST Framework 3.18, SimpleJWT, WhiteNoise and Gunicorn.

## Quick start

```bash
git clone https://github.com/developerbootstrap/django-starter-minimal.git
cd django-starter-minimal
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env             # Windows: copy .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Put the printed value in `SECRET_KEY` in `.env`. The example file sets
`DEBUG=true` for local use only; never copy it to a server. Then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API runs at http://localhost:8000 and the admin at http://localhost:8000/admin/.

## Endpoints

| Method | Path | Body | Purpose |
|---|---|---|---|
| GET | `/health/` | | Returns 200, or 503 when the database is unreachable |
| POST | `/api/v1/auth/register/` | `email`, `password` | Create an account |
| POST | `/api/v1/auth/login/` | `email`, `password` | Get access and refresh tokens |
| POST | `/api/v1/auth/refresh/` | `refresh` | Get new tokens; the old one stops working |
| POST | `/api/v1/auth/logout/` | `refresh` | Revoke a refresh token |
| GET, PATCH | `/api/v1/users/me/` | `first_name`, `last_name` | Read or update your profile |

Profile requests need the header `Authorization: Bearer <access token>`.
Access tokens last 15 minutes and stay valid until they expire, even after logout.

```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "your-password"}'
```

```
core/    settings, URLs, WSGI and ASGI
users/   user model, serializers, views, admin, migrations
tests/   API and model tests
```

## Configuration

Settings come from environment variables or a `.env` file. See `.env.example`.

| Variable | Value |
|---|---|
| `SECRET_KEY` | Required. A long random value, at least 50 characters |
| `DEBUG` | `false` (the default) |
| `ALLOWED_HOSTS` | Your domain names, comma separated |
| `DATABASE_URL` | SQLite by default; `postgres://user:password@host:5432/name` for PostgreSQL |
| `CORS_ALLOWED_ORIGINS` | Your frontend origins, comma separated |
| `AUTH_THROTTLE_RATE` | Sign-in rate limit per client, `10/min` by default |
| `NUM_PROXIES` | Number of proxies in front of the app, `0` by default |

## Checks

```bash
pytest
ruff check .
ruff format --check .
mypy .
pip-audit -r requirements-dev.txt
```

Tests must keep coverage at 100%.

## Before you deploy

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn core.wsgi
```

Or build the container image, which runs as a non-root user. For a local trial
with a throwaway SQLite database:

```bash
docker build -t django-starter .
docker run -p 8000:8000 -e SECRET_KEY=... -e ALLOWED_HOSTS=localhost \
  -e SECURE_SSL_REDIRECT=false django-starter \
  sh -c "python manage.py migrate && gunicorn core.wsgi --bind 0.0.0.0:8000"
```

In production, put your settings, including a PostgreSQL `DATABASE_URL`, in
`.env.production`. Run the migrations once per release, then start the app:

```bash
docker run --rm --env-file .env.production django-starter python manage.py migrate
docker run -p 8000:8000 --env-file .env.production django-starter
```

Leave `SECURE_SSL_REDIRECT=false` for local trials only.

With `DEBUG=false`, HTTP requests are redirected to HTTPS and HSTS is sent. If a
proxy ends TLS in front of the app, configure Django's `SECURE_PROXY_SSL_HEADER`
for that proxy, or the redirect will loop. HSTS applies to this host only; set
`SECURE_HSTS_INCLUDE_SUBDOMAINS=true` once every subdomain serves HTTPS.
Run `python manage.py check --deploy` before going live.

Register, login, refresh and admin sign-in allow 10 requests per minute per
client. This slows password guessing but does not lock accounts; restrict
`/admin/` at your proxy if it does not need to be public.

Registration reports when an email address is already registered, so anyone can
check whether an address has an account. To hide this, send a confirmation email
and return the same response for new and existing addresses.

Behind a proxy, set `NUM_PROXIES` to the number of proxies (usually `1`), or all
clients share one limit. Leave it at `0` otherwise, so a forged
`X-Forwarded-For` header cannot bypass the limit. The counter lives in each
process's memory; with several processes, configure a shared cache.

Changing a password signs the user out of existing tokens.

Report security problems as described in [SECURITY.md](SECURITY.md) and see
[CONTRIBUTING.md](CONTRIBUTING.md) to help.

## License

[MIT](LICENSE). Made by [Developer Bootstrap](https://developerbootstrap.com).
