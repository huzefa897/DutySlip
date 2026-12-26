# Architecture

DutySlip is a Django REST backend and a Vue frontend, both arranged by business
feature. Names follow the [domain glossary](DOMAIN_GLOSSARY.md). For the short
rules on adding a package, see [Package-layout.md](../Package-layout.md).

## Backend

One Django app, `api`, split into packages.

| Package | Owns | Endpoints under `/api/` |
|---|---|---|
| `companies` | Company, Guest | `companies/`, `guests/`, `invoice-guests/` |
| `fleet` | Car | `cars/` |
| `billing` | CompanyRate, rates, charges | `companies/<id>/rates/` |
| `duty_slips` | DutySlip, its changes, invoice totals, report | `duty-slips/` |
| `invoices` | Invoice, PDF, Excel, reference number | `invoices/` |
| `backups` | export, restore, GitHub | `backup/`, `restore/` |
| `business_settings` | BusinessSettings | `settings/` |
| `common` | money in words and symbols, test fixtures | none |

`api/models.py` only imports every model; `api/urls.py` is the one URL list;
migrations and management commands stay in `api/`.

### Dependencies

```text
invoices ──> duty_slips ──> billing ──> fleet, companies
backups ──> every package's models
every package ──> common          (common imports no package)
```

- One way only. `duty_slips` never imports `invoices`.
- Creating, updating, deleting and re-totalling live in
  `duty_slips/services.py`. It re-totals whatever invoice a slip belongs to.
- A model refers to another package's model by name (`"api.Invoice"`).
- Code may import models from `api.models`.

### Billing and stored rates

| Term | Where |
|---|---|
| Standard Rate | fields on `Car` |
| Company Rate | `CompanyRate`; each field optional, `0` counts |
| Effective Rate | `billing/rates.py`: Company Rate over Standard Rate |
| Stored rate | fields on `DutySlip`; always wins for that slip |

A priced duty slip keeps its rates. Changing its car or company clears them.
Charges are in `billing/calculators.py`: 80 km and 8 hour thresholds,
overnight trips, unrounded hours when pricing and 2 decimals for display. No
other place should resolve rates or price a slip, and the frontend doesn't.

### Backups

JSON, `version` 2.0. `export.py` builds it, `restore.py` replaces all data in
one transaction, `github.py` holds every GitHub request. Old files must keep
restoring: `legacy.py` translates version 1.0, and
`tests/backup_v1.json` is a frozen 1.0 file that must never be updated.

### Models and migrations

- Keep the `api` app label. Class names fix table names, so renaming a model or
  field needs a rename migration and a translation in `backups/legacy.py`.
- Never edit, rename or delete an existing migration.
- After any model change run `makemigrations --check` and migrate a fresh
  database.

## Frontend

```text
src/
  features/<name>/   api.js, pages/, components/, composables/
  shared/            api/client.js, components/, composables/, stores/, utils/
  layouts/           sidebar and breadcrumb
  router/            the one route list
  style.css          the one stylesheet
```

- Features: dashboard, companies, fleet, duty-slips, invoices, backups, settings.
- Only a feature's `api.js` imports the HTTP client. Company rates and guests
  are in `companies/api.js`.
- A component lives with the feature that owns it; other features import it
  from there. Put it in `shared/` when no feature owns it.

## Tests

- Backend: `api/<package>/tests/`, shared fixtures in `api/common/`. Run with
  `pipenv run test` from `backend/`.
- Frontend: `frontend/tests/`. Run with `pnpm --filter web test`.
- Test first. Check generated documents by their values, not their bytes.

## Known issues

Found during the restructure and deliberately left unchanged.

- A finalised invoice can be deleted, and its duty slips edited or deleted.
- Saving, assigning and re-totalling aren't one transaction and lock no rows.
- `GET /api/backup/` also pushes to GitHub, and GitHub requests have no timeout.
- Outstation slips store no `base_rate`, so the invoice Excel "Basic Rate"
  column shows today's rate. A test records this.
- A stored `outstation_rate` of 0 counts as missing and is priced again. A test
  records this.

## Integrating `feat/auth-users`

That branch changes the old `views.py`, `urls.py`, `models.py`, `tests.py` and
`settings.py`, so its code needs moving into packages (for example
`accounts`), its requests into an `api.js`, and its pages into a feature.

It has `0013_userprofile_invitationtoken` and
`0014_disable_default_password_accounts`; this line has `0013_dutyslip_rates`.
Both `0013`s depend on `0012` and both are applied to at least one local
database, so don't renumber by default. A merge migration is the likely answer;
check other databases first.
