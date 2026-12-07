# Forex BB

Forex BB is a Django-based subscription and administration platform for Forex.BB. It provides public pricing and subscription pages, Telegram social login, customer and channel management, and payment checkout workflows, including NOWPayments. Supporting scripts integrate Telegram bots/Telethon and MetaTrader 5 for channel messaging and subscription operations.

## Local setup

1. Use a supported Python version and create/activate a virtual environment.
2. Install the project's runtime packages. This checkout currently has no dependency lockfile or `requirements.txt`, so it does not define a tested install command or supported package versions. Imports include Django, django-allauth, requests, Telethon, python-telegram-bot, asgiref, Pillow, BeautifulSoup4, cryptography, python-dateutil, pandas, prettytable, and Stripe. MetaTrader 5 integration additionally requires the MetaTrader5 Python package and a compatible Windows host.
3. Copy `.env.example` to `.env`, then set the local-only values below (do not use these HTTP settings in production):

   ```dotenv
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   CSRF_TRUSTED_ORIGINS=
   SITE_URL=http://localhost:8000
   DB_ENGINE=django.db.backends.sqlite3
   DB_NAME=db.sqlite3
   NOWPAYMENTS_BASE_URL=https://api-sandbox.nowpayments.io
   SECURE_SSL_REDIRECT=False
   SESSION_COOKIE_SECURE=False
   CSRF_COOKIE_SECURE=False
   SECURE_HSTS_SECONDS=0
   SECURE_HSTS_INCLUDE_SUBDOMAINS=False
   SECURE_HSTS_PRELOAD=False
   ```

   Keep the other integration values blank until their credentials have been rotated and configured.
4. Generate a new Django key and put it in `DJANGO_SECRET_KEY`:

   ```sh
   python -c "import secrets; print(secrets.token_urlsafe(64))"
   ```

5. Add credentials for the integrations you plan to use. The application reads `.env` when Django loads settings; operating-system environment variables take precedence. Never commit `.env`.
6. Initialize the database and create an administrator:

   ```sh
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

`collectstatic` is required when preparing deployment assets:

```sh
python manage.py collectstatic
```

## Environment configuration

`.env.example` documents the supported configuration:

- Django secret, debug mode, allowed hosts, CSRF origins, and canonical site URL.
- Database engine and connection details (SQLite is suitable for local development; use PostgreSQL or another supported production database).
- Telegram login and automation credentials, plus the public bot URL used in subscription reminders.
- NOWPayments key and API endpoint (sandbox for testing, live API for production).
- Stripe secret and publishable keys. Use the provider's test keys for local testing and live keys only in production.
- SMTP delivery credentials and sender.
- HTTPS redirect, secure cookies, and HSTS settings.

Blank integration credentials are intentionally not populated. Add credentials from the providers' dashboards before enabling those features.

## Before production

- **Rotate exposed credentials first.** API tokens, Telegram credentials, and an email app password were previously present in source files. Revoke/regenerate them with their providers; do not copy old values into `.env`. If this code was ever committed or shared, remove secret-bearing history where possible and treat the old values as compromised.
- Set a unique production `DJANGO_SECRET_KEY`, `DEBUG=False`, exact `ALLOWED_HOSTS`, HTTPS `CSRF_TRUSTED_ORIGINS`, and a canonical HTTPS `SITE_URL`. Configure TLS termination correctly before enabling redirects, secure cookies, and HSTS.
- Use a managed PostgreSQL database, durable backups, restore drills, and a deployment secret manager. Install and pin the project's full dependency set; the repository currently has no dependency manifest.
- Use the NOWPayments live endpoint only after completing a sandbox payment/webhook test. Verify webhook authenticity, idempotency, failure handling, and refund/reconciliation procedures.
- Serve collected static files and uploaded media through a production web server or object storage; do not rely on Django's development server for either.
- Add automated tests/CI, error reporting, structured logs, uptime monitoring, rate limiting, and an incident/rollback plan. Review admin access, account recovery, privacy/retention, and payment-provider compliance.
- The source settings were generated for Django 4.0.1. Confirm the deployed Django and integration packages are supported and upgrade to currently supported, security-patched versions before launch.
- MetaTrader5 integration may require a separate Windows worker/service. Keep it isolated from the public web process and restrict access to trading-account credentials.
