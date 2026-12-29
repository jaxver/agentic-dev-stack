# Contributing

This repository is the umbrella manifest and architecture guide for the
nine-repository local-first agentic development stack. Component changes belong
in their respective repositories.

## Setup

Requires Python 3.11+, Git, and a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install pytest
```

## Checks

Run all verification checks before opening a pull request:

```sh
pytest -q
sh -n scripts/clone-stack.sh
uvx ruff@0.17.8 check scripts tests
uvx reuse lint
```

## Updating the Stack Manifest

`stack.json` is the single source of truth for component names, lifecycle order,
languages, licenses, and repository URLs. When changing `stack.json`:

1. Update the corresponding entries in `README.md` so names and URLs match.
2. Run `python3 scripts/validate_stack.py` and `pytest -q` to verify schema
   integrity, README parity, and `scripts/clone-stack.sh --dry-run` behavior.
3. Use [Conventional Commits](https://www.conventionalcommits.org/) for commit
   messages (`feat: ...`, `fix: ...`, `docs: ...`, `chore: ...`).
4. Never commit tokens, private repository names, internal hostnames, or
   absolute user paths.
