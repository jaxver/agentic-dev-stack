# Security Policy

## Reporting a Vulnerability

Please report security vulnerabilities privately through GitHub Private
Vulnerability Reporting / Security Advisories for this repository:

<https://github.com/jaxver/agentic-dev-stack/security/advisories/new>

Do not open a public issue for security-sensitive reports. For vulnerabilities
inside one of the nine component repositories, report directly on that
repository's security advisory page.

## Scope

This repository contains only the stack manifest (`stack.json`), a POSIX clone
helper (`scripts/clone-stack.sh`), validation checks (`scripts/validate_stack.py`),
and portfolio documentation.

- `scripts/clone-stack.sh` invokes only `python3` (to parse `stack.json`) and
  `git` (`clone` or `submodule add`) against the exact URLs listed in
  `stack.json`, and makes no filesystem or git changes when `--dry-run` is
  passed.
- Always inspect and review component repositories and their own `SECURITY.md`
  files before granting tokens, runner access, or live daemon modes.
