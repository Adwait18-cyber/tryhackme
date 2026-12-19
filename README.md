# Cybersecurity Learning & Secure Flask Authentication

[![Python tests](https://github.com/Adwait18-cyber/tryhackme/actions/workflows/tests.yml/badge.svg)](https://github.com/Adwait18-cyber/tryhackme/actions/workflows/tests.yml)
[![CodeQL](https://github.com/Adwait18-cyber/tryhackme/actions/workflows/codeql.yml/badge.svg)](https://github.com/Adwait18-cyber/tryhackme/actions/workflows/codeql.yml)
[![Dependency audit](https://github.com/Adwait18-cyber/tryhackme/actions/workflows/security.yml/badge.svg)](https://github.com/Adwait18-cyber/tryhackme/actions/workflows/security.yml)

A student cybersecurity learning repository containing introductory TryHackMe learning records and a local educational Flask authentication application. The goal is to learn core security concepts, build secure coding habits, and document work in a reproducible and honest way.

> **Learning project only:** this application is not a production identity provider and has not received an independent security audit. Do not use it for real accounts, sensitive information, or public-facing authentication.

## Contents

- [Learning record](#learning-record)
- [Featured project](#featured-project-secure-flask-authentication)
- [Security controls demonstrated](#security-controls-demonstrated)
- [Run locally](#run-locally)
- [Run checks](#run-checks)
- [Repository map](#repository-map)
- [Learning and evidence standards](#learning-and-evidence-standards)
- [Responsible use](#responsible-use)

## Learning record

Introductory rooms currently recorded:

| Room | Learning area |
|---|---|
| Inside a Computer System | Computer-system fundamentals |
| Offensive Security Intro | Introductory ethical hacking concepts |
| Defensive Security Intro | Defensive security fundamentals |
| Careers in Cyber | Cybersecurity career paths |

This is a self-reported learning record, not a certificate or independent verification. Keep it accurate and add a room only after completing it. For each new room, write your own short notes: what you learned, one concept you can explain, and one question you still have. Never publish room answers, flags, credentials, or material that violates platform rules.

### Offline practice

Run six original questions on computer memory, log evidence, security careers and the Flask session lifecycle. Each answer includes feedback. The quiz runs locally with Python 3 and saves no results. It is independent of TryHackMe and awards no platform credit.

```bash
python practice/review.py
python -m unittest discover -s practice -v
```

For a follow-up, trace the login and logout handlers in [app/auth.py](app/auth.py). Explain why a fresh dashboard request after logout should redirect to login. Compare your reasoning with `test_logout_clears_session` in [the authentication tests](tests/test_auth.py).

## Featured project: Secure Flask Authentication

A small server-rendered Flask application for studying authentication and secure web-development practices.

### Security controls demonstrated

- Argon2id password hashing.
- Email normalization and server-side input validation.
- Server-side sessions and session rotation after successful login.
- CSRF protection for state-changing form requests.
- Login and registration rate limits.
- HttpOnly, SameSite, and configurable Secure cookie settings.
- Content Security Policy and additional browser security headers.
- Generic login failure messages.
- Automated tests for authentication and selected security controls.
- GitHub Actions workflows for tests, CodeQL analysis, and dependency auditing.

See [README_AUTH.md](README_AUTH.md) for setup, design decisions, configuration, limitations, and the local test instructions.

### Authentication flow

1. A visitor submits the registration form.
2. The server normalizes and validates the email identifier and checks the password length.
3. The application hashes the password with Argon2id before storing the hash.
4. During login, the submitted password is verified against the stored hash.
5. On successful login, the previous server-side session is cleared and a new authenticated session is created.
6. Protected routes verify that the session refers to an existing user.
7. Logout clears the server-side session through a CSRF-protected POST request.

## Run locally

Requirements: Python 3.11 or newer and pip.

```bash
git clone https://github.com/Adwait18-cyber/tryhackme.git
cd tryhackme

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a local `.env` file from `.env.example` and set a new development-only `SECRET_KEY`. Never commit `.env` or real credentials.

Initialize the local database and start the development server:

```bash
flask --app run.py init-db
flask --app run.py run --debug
```

Open `http://127.0.0.1:5000`. Use only fictional test accounts and local data.

## Run checks

```bash
python -m compileall -q app tests run.py
python -m pip install ruff
ruff check app tests run.py
python -m pytest -q
```

The GitHub Actions test workflow checks Python 3.11, 3.12, and 3.13. Workflow badges above show the current remote status; consult the Actions page for the exact run and commit.

## Repository map

```text
.
├── app/
│   ├── __init__.py       # Flask app factory and security configuration
│   ├── auth.py           # Registration, login, logout, access control
│   ├── main.py           # Public and protected routes
│   ├── models.py         # User database model
│   ├── security.py       # Argon2 password helpers
│   ├── static/           # Static assets
│   └── templates/        # Server-rendered HTML templates
├── tests/
│   ├── conftest.py       # Isolated test fixtures
│   └── test_auth.py      # Authentication and security tests
├── .github/workflows/    # CI, CodeQL, dependency audit
├── README_AUTH.md        # Detailed project documentation
├── CONTRIBUTING.md      # Contribution workflow
├── SECURITY.md          # Vulnerability-reporting policy
├── requirements.txt
├── pyproject.toml
└── run.py
```

## Learning and evidence standards

For a strong technical portfolio, document evidence rather than making broad claims:

- Record the exact command you ran and the actual result.
- Explain why each security control exists and what threat it helps reduce.
- Add tests when behavior changes.
- Document limitations and unresolved risks.
- Use screenshots only from your own local demo, with fake data and no secrets.
- Keep TryHackMe room notes original and within the platform's rules.
- Do not claim a tool, room, certificate, test, or deployment unless you personally completed and verified it.

Useful next improvements are adding tests for new edge cases, explaining the session lifecycle in your own words, and keeping a dated learning log of concepts you can independently explain.

## Responsible use

Use security tools only in local labs, on systems you own, or on systems for which you have explicit permission. Do not scan, test, or attempt to access third-party systems without authorization. Never commit passwords, API keys, session cookies, private logs, database files, or personal information.

## Repository guides

- [Detailed authentication project documentation](README_AUTH.md)
- [Contributing guidelines](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
