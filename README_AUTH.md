# Secure Flask Authentication Portal

A learning-focused authentication application added to this TryHackMe progress repository. It demonstrates registration, Argon2id password hashing, server-side sessions, CSRF protection, login rate limiting, protected routes, security headers, tests, and deployment configuration.

## Requirements
- Python 3.11+
- pip
- Redis for production rate-limit storage (optional locally)

## Local setup
1. Create and activate a virtual environment:
   ~~~bash
   python -m venv .venv
   # Windows PowerShell: .venv\\Scripts\\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   ~~~
2. Install dependencies:
   ~~~bash
   pip install -r requirements.txt
   ~~~
3. Copy .env.example to .env and replace SECRET_KEY with a generated value:
   ~~~bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ~~~
4. Initialize the database and start:
   ~~~bash
   flask --app run.py init-db
   flask --app run.py run --debug
   ~~~
5. Visit http://127.0.0.1:5000.

Never commit .env, production credentials, or real user data.

## Tests
Run pytest -q. Tests cover password hashing, validation, duplicate registration, successful and failed login, protected routes, logout, and security headers. CSRF is disabled only in isolated tests; the application enables it by default.

## Authentication request flow
1. Registration validates email and password length, hashes the password with Argon2id, and stores only the hash.
2. Login looks up the normalized email and verifies the submitted password against the hash. Unknown accounts and incorrect passwords receive the same message.
3. On successful login, the session is cleared before the user ID is stored. Flask-Session persists session data server-side in the database.
4. The login_required decorator checks that the session user ID maps to a database user before allowing access to /dashboard.
5. Logout is a CSRF-protected POST request that clears the server-side session.

## Credential and token handling
- Passwords are never stored in plaintext. Argon2id uses per-password salts.
- Password hashes are never sent to the browser.
- The browser receives an opaque session cookie; session contents are stored server-side.
- The cookie is HttpOnly, SameSite=Lax, and Secure when HTTPS is used.
- Sessions expire after 30 minutes.
- This project does not use JWTs, refresh tokens, OAuth credentials, or API keys.

## Security controls and production notes
- CSRF protection is enabled for state-changing forms.
- Login and registration POST endpoints are rate-limited.
- Configure a shared Redis rate-limit store in production; in-memory limits do not coordinate across workers.
- Use HTTPS and set COOKIE_SECURE=true in production.
- Store a strong unique SECRET_KEY in your hosting platform's secret manager.
- Replace SQLite with managed PostgreSQL for multi-worker production deployments.
- Configure trusted proxy handling deliberately; do not blindly trust forwarded headers.
- Add account recovery, email verification, audit logging, monitoring, and backups before public use.
- This is an educational starter, not a formally audited authentication product.

## GitHub workflow
Implementation branch: feature/secure-flask-auth. Review the changes, run tests locally, then open a pull request into main. Never commit passwords, secret keys, database files, or real account data.
