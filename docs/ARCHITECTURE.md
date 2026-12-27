# Architecture

DutySlip is a Django REST backend and a Vue frontend, both arranged by business
feature. Names follow the [domain glossary](DOMAIN_GLOSSARY.md). For the short
rules on adding a package, see [Package-layout.md](../Package-layout.md).

## Backend

One Django app, `api`, split into packages.

| Package | Owns | Endpoints under `/api/` |
|---|---|---|
| `companies` | Company, Guest | `companies/`, `guests/` |
| `fleet` | Car | `cars/` |
| `billing` | CompanyRate, rates, charges | `companies/<id>/rates/`, `cars/<id>/rates/`, `cars/<id>/price-history/` |
| `duty_slips` | DutySlip, its changes, invoice totals, report, slip PDF, unfinished drafts | `duty-slips/`, `duty-slip-drafts/` |
| `invoices` | Invoice, its number, PDF, Excel | `invoices/` |
| `backups` | export, restore, GitHub | `backup/`, `restore/` |
| `business_settings` | BusinessSettings, BusinessSnapshot | `settings/` |
| `audit` | AuditEntry, writing and reading the log | none |
| `common` | soft delete, PDF rendering, spreadsheet styling, money in words and symbols, test fixtures | none |

`api/models.py` only imports every model; `api/urls.py` is the one URL list;
migrations and management commands stay in `api/`.

### Dependencies

```text
invoices ──> duty_slips ──> billing ──> fleet, companies
backups ──> every package's models
every package ──> common, audit, business_settings
```

- One way only. `duty_slips` never imports `invoices`.
- Creating, updating, deleting and re-totalling live in
  `duty_slips/services.py`. It re-totals whatever invoice a slip belongs to.
- `common` imports no package.
- A model refers to another package's model by name (`"api.Invoice"`).
- Code may import models from `api.models`.

Which guest, duty slip and invoice may go together is written once, in
`duty_slips/rules.py`; serializers and services call it.

### Changes that arrive together

- Invoice changes live in `invoices/services.py`, duty slip changes in
  `duty_slips/services.py`. Views don't write invoices.
- Both lock the invoice (`lock_invoices`) before checking it, so a change and a
  finalise take turns. Lock invoices first, in id order, then duty slips.
- Save only the fields you changed on an invoice (`update_fields`).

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

### Records that never change under you

- Deleting sets `deleted_at` (`common/models.py`). `objects` and related
  managers show live rows; backups and invoice serials use `all_objects`.
- Duty slips and invoices store company, car and business details when created.
  Business details are shared `BusinessSnapshot` rows.
- A finalised invoice and its duty slips can't be edited, deleted or removed
  until it is reopened (`duty_slips/services.py:check_unlocked`).
- An invoice stores its number: the prefix in Settings plus a serial that never
  restarts. Invoices older than this kept `786/110/<year><id>`.
- Every change is written to `AuditEntry` in the same transaction. A car or
  company rate entry also keeps the old and new prices in `changes`.

### Zip download

`GET invoices/<id>/zip/` holds the invoice PDF and, two to a page, its duty
slips. `templates/duty_slips.html` follows `DutySlipSheet.vue`: change both.
Likewise `templates/invoice.html` follows `InvoiceSheet.vue`.

### Car 3D model

A car may hold a sketchfab.com link (`model_url`), the only host accepted. Its
page shows Sketchfab's embed in a frame, or waits for a click on a slow connection.
Sketchfab's scripts are never loaded into the app itself.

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

- Audit entries name nobody until there is a login.
- Lists show amounts in today's currency symbol; only documents keep their own.
- Records older than snapshots hold the details as they were when migrated.
- There is no authentication, CORS allows every origin, and `DEBUG` and the
  secret key have unsafe defaults.
- `.env.example` holds a fixed secret key that installs may copy unchanged.
- GitHub list and restore requests have no timeout.

## Integrating `feat/auth-users`

That branch changes the old `views.py`, `urls.py`, `models.py`, `tests.py` and
`settings.py`, so its code needs moving into packages (for example
`accounts`), its requests into an `api.js`, and its pages into a feature.

It has `0013_userprofile_invitationtoken` and
`0014_disable_default_password_accounts`; this line has `0013_dutyslip_rates`.
Both `0013`s depend on `0012` and both are applied to at least one local
database, so don't renumber by default. A merge migration is the likely answer;
check other databases first.
