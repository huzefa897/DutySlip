# Backend conventions

Django and DRF, one app (`api`) split into packages. Ownership and dependencies
are in [ARCHITECTURE.md](ARCHITECTURE.md); the files a package holds are in
[Package-layout.md](../Package-layout.md).

## Commands, from `backend/`

```sh
pipenv install --dev
pipenv run migrate
pipenv run start
pipenv run test
pipenv run makemigrations
```

## Views

Function views with `@api_view`. A view reads the request, finds the object,
validates, calls one operation and builds the response. No pricing and no
multi-step writes. Missing objects return 404 with `{"error": "..."}`.

## Serializers

Declare the fields and validate input, including rules across fields: see
`DutySlipSerializer.validate`. Computed values are `read_only_fields`. Don't
write `request.data` straight into a model.

## Services

For writes with several steps. `duty_slips/services.py` is the one place duty
slips are created, updated and deleted and their invoices re-totalled; reuse it
from other packages. A single ORM call doesn't need a service.

## Models

Persisted entities and their invariants. Enforce an invariant with a database
constraint where one can express it. Refer to another package's model by name
(`"api.Car"`).

## Errors

Handle expected failures and return a failing status. Don't catch broadly to
hide a defect. Never put a secret in a message or a log.

## Style

Ruff lints and formats `backend/`, through pre-commit.

Example: [a backend feature](examples/BACKEND_FEATURE.md).
