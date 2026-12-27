# Testing

## Red, green, refactor

1. Write a test of the behaviour. For a bug, one that reproduces it.
2. Run it and see it fail for the intended reason.
3. Write the smallest code that passes.
4. Tidy up and run it again.

Test what can be observed, not how it is built. Don't edit a test to accept
wrong behaviour, and don't write tests only for coverage. A test named
`test_current_behaviour_*` records a known quirk; change it only when the quirk
is being fixed on purpose.

## Which level

| For | Test | Where |
|---|---|---|
| Rates and charges | unit | `api/billing/tests/` |
| Endpoints, relationships, rollback | API (`APITestCase`) | `api/<package>/tests/` |
| PDF and Excel | values, not bytes | `api/invoices/tests/` |
| Pages and components | Vitest, Vue Test Utils, happy-dom | `frontend/tests/` |

Backend tests extend `Base` in `api/common/testing.py`. Frontend page tests use
`mountAt` in `tests/helpers.js` and mock the HTTP client.

Cover money, rate precedence, stored prices, validation and failures, the
invoice lifecycle, integrity, backup and restore, and permissions once they
exist. There is no end-to-end suite yet.

## Checks

```sh
cd backend && pipenv run test && pipenv run python manage.py makemigrations --check
pnpm nx run web:test
pnpm nx run web:lint
pnpm nx run web:build
pre-commit run --all-files
```

The backend tests need a running PostgreSQL.

## What CI enforces

CI runs on pull requests into `main`.

| Rule | Enforced by CI |
|---|---|
| Ruff lint and format | yes |
| Backend and frontend tests | yes |
| ESLint | partly: `--fix` hides fixable problems |
| Production build | yes, in the frontend Docker image |
| Missing migrations | no, run it yourself |
| Query counts | no tests yet |
| Rollback, safe GET | no tests yet |
