# Contributing

Thanks for helping. This kit stays small on purpose, so changes that add
features beyond sign-in, profile and the checks around them are unlikely to be
merged. Bug fixes, security fixes and documentation fixes are welcome.

## Set up

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env             # set SECRET_KEY as described in README.md
```

## Before you open a pull request

```bash
ruff check .
ruff format --check .
mypy .
pytest
pip-audit -r requirements-dev.txt
```

All of these must pass. Tests must keep coverage at 100%, and a bug fix needs a
test that fails without it.

## Commits

Use conventional commits: `type(scope): description`, for example
`fix(auth): reject expired refresh tokens`. Open one pull request from one
branch.

## Reporting security issues

Do not open an issue. Follow [SECURITY.md](SECURITY.md).
