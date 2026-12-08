# Contributing

Thank you for considering a contribution. This repository is a learning project, so clear explanations and beginner-friendly improvements are welcome.

## Before opening an issue

- Search existing issues and pull requests to avoid duplicates.
- For suspected security vulnerabilities, do not open a public issue. Follow SECURITY.md.
- Keep reports respectful and include enough context to reproduce the problem.

## Development setup

1. Fork the repository and clone your fork.
2. Create a virtual environment and activate it.
3. Install dependencies with pip install -r requirements.txt.
4. Copy .env.example to .env and set a development-only secret.
5. Initialize the database with flask --app run.py init-db.

## Before submitting a pull request

Run these checks:

    python -m compileall -q app tests run.py
    python -m pytest -q

For dependency changes, explain why the package is needed and keep version constraints intentional.

## Pull request expectations

- Use a focused title and explain the problem being solved.
- Keep changes small enough to review.
- Add or update tests for changed behavior.
- Update documentation when setup, configuration, or behavior changes.
- Never include secrets, real credentials, private user data, local databases, or generated environment files.
- Do not disable security controls to make tests pass.
- State clearly if a change is incomplete or has not been tested.

By submitting a contribution, you confirm that you have the right to submit the code and documentation under the repository's applicable terms. The repository owner has not yet selected a project-wide open-source licence; contributions should not assume that a particular licence has been granted.
