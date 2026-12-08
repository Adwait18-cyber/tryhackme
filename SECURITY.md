# Security Policy

## Scope

This repository is an educational Flask authentication project. It is not a formally audited identity service and should not be used to protect sensitive accounts or data.

## Reporting a vulnerability

Please do not publish vulnerability details, proof-of-concept code, credentials, or exploit steps in a public issue.

If GitHub private vulnerability reporting is enabled for this repository, use the Report a vulnerability option in the repository's Security tab. If that option is unavailable, contact the repository maintainer privately through their GitHub profile and include:

- A short description of the affected component.
- The potential impact.
- Affected commit or branch, if known.
- A safe way to reproduce the issue, avoiding real accounts or data.

Please allow reasonable time for investigation and a fix before public disclosure.

## Supported versions

Security fixes are currently intended for the latest code on the default branch. There are no versioned releases or formal support guarantees yet.

## Security notes

- Never commit .env, passwords, API keys, session cookies, database files, or real user data.
- Use a unique secret key for every deployment.
- Keep dependencies updated and review automated vulnerability reports.
- This project is for learning and does not replace an independent security assessment.
