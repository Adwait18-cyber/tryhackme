# Secure Flask Authentication Portal

A learning-focused Flask application that demonstrates a small, server-rendered account system. It is designed for local study and code review, not as a drop-in production identity provider.

## Features

- Account registration and login with Argon2id password hashing.
- Normalized email identifiers and server-side input validation.
- Server-side SQLAlchemy sessions; session data is cleared when logging in and out.
- 30-minute permanent-session lifetime with a non-sliding refresh policy.
- CSRF protection on state-changing form requests.
- Per-IP rate limits for registration and login.
- HttpOnly and SameSite=Lax cookies; Secure cookies when HTTPS is enabled.
- Content Security Policy and additional browser security headers.
- Generic login failure messages and password-hash rehash checks.
- Automated tests for authentication, CSRF, rate limiting, validation, and headers.
- GitHub Actions test matrix and dependency vulnerability auditing.

## Requirements

- Python 3.11 or newer.
- pip.
- Redis and a managed PostgreSQL database for production deployments.

## Local setup

1. Create and activate a virtual environment:

   \`\`\`bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\\Scripts\\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   \`\`\`

2. Install dependencies:

   \`\`\`bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   \`\`\`

3. Copy \`.env.example\` to \`.env\`, then generate a unique secret:

   \`\`\`bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   \`\`\`

   Put the generated value in \`SECRET_KEY\`. Never commit \`.env\`.

4. Initialize the local database and start the development server:

   \`\`\`bash
   flask --app run.py init-db
   flask --app run.py run --debug
   \`\`\`

5. Open \`http://127.0.0.1:5000\`.

The example environment uses SQLite and in-memory rate-limit storage for local development only.

## Tests

Run:

\`\`\`bash
python -m pip install -r requirements.txt
python -m pytest -q
\`\`\`

The tests cover password hashing, malformed and normalized email addresses, password boundaries, duplicate registration, successful and failed login, protected routes, invalid sessions, logout, cookie configuration, CSRF rejection/acceptance, rate limiting, and security headers.

## Authentication flow

1. Registration normalizes and validates the email address and enforces the password length policy.
2. The password is hashed with Argon2id; only the hash is stored.
3. Login verifies the submitted password and returns the same user-facing error for unknown accounts and incorrect passwords.
4. On successful login, the previous server-side session is cleared, the authenticated user ID is stored, and Flask-Session regenerates the session identifier to reduce session-fixation risk.
5. The dashboard checks that the session user ID still maps to an account.
6. Logout is a CSRF-protected POST request that clears the server-side session.

## Security configuration

- \`SECRET_KEY\` must be unique and secret.
- \`COOKIE_SECURE=true\` must be used when the site is served over HTTPS.
- The \`__Host-\` cookie prefix is used when Secure cookies are enabled; local HTTP mode uses a non-prefixed cookie name.
- CSRF protection is enabled by default.
- The login and registration limits use the client IP address. Configure trusted proxy behavior carefully at the hosting layer; do not blindly trust forwarded headers.
- HTML responses use \`Cache-Control: no-store\`.
- Production mode (\`APP_ENV=production\`) refuses insecure cookies, in-memory rate-limit storage, and SQLite.
- Set \`TRUSTED_HOSTS\` to a comma-separated list of the real hostnames when deploying.

## Production checklist

Before exposing any authentication service to real users:

- Deploy behind correctly configured HTTPS.
- Set a high-entropy secret in the hosting provider's secret manager.
- Use PostgreSQL with a SQLAlchemy URL such as postgresql+psycopg://USER:PASSWORD@HOST/DATABASE and shared Redis rate-limit storage such as redis://HOST:6379/0.
- Set \`APP_ENV=production\`, \`COOKIE_SECURE=true\`, and the correct \`TRUSTED_HOSTS\`.
- Configure backups, monitoring, logging, and incident response.
- Add and test account verification, password recovery, account lockout/risk controls, and audit events as required by the product.
- Perform an independent security review and penetration test.

This repository is an educational starter and has not been formally audited. It does not currently implement email verification, password reset, MFA, passkeys, account deletion, or production-grade operational monitoring. Do not use it to protect sensitive accounts or data.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow and pull request checklist. Please report suspected vulnerabilities privately as described in [SECURITY.md](SECURITY.md).
