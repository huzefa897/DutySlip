# Package layout: restructuring plan

Working notes for the restructure. Read this file again after every phase.
When all phases are done, replace its contents with only: how a package is
arranged, and how to add a new one.

## Rules

- Move code, don't change behaviour. API URLs, payloads, database tables,
  migrations and calculations stay the same.
- Tests first. Reuse code; no new layers, interfaces or dependencies.
- Names follow `docs/DOMAIN_GLOSSARY.md` for anything new (packages, files,
  tests). Existing identifiers and URLs keep their names until the rename work
  in `docs/TERMINOLOGY_AUDIT.md`.
- Bugs found on the way are listed below, not fixed inside a move.
- Each phase is committed on its own, after approval. All of it stays on
  `fix/data-and-billing-bugs` (PR 25).
- Baseline: the pushed commit `2bb79af`.
- Electron may be discontinued. Don't restructure it, don't delete it, don't
  break it. `docker-compose.prod.yml` and `.env.example` are packaged into it.
- Don't touch the untracked root `Pipfile`, or another session's changes.
- Don't merge or change `feat/auth-users`.

## Status

| Phase | State |
|---|---|
| 1. Assessment and baseline commit | Done |
| 2. Contract tests and repository hygiene | Done |
| 3. Billing package | Done |
| 4. Backups package | Done |
| 5. Views, serializers, services by package | Done |
| 6. Models by package | Done |
| 7. Frontend by feature | Done |
| 8. Verification | Done (Docker, Electron packaging, browser not run) |
| 9. Documentation, then clear this file | Not started |

## Baseline (before any move)

| Check | Result |
|---|---|
| `manage.py test api` | 27 passed |
| `manage.py check` | no issues |
| `makemigrations --check` | no changes |
| Migrations | 0001 to 0013 applied |
| Locked pnpm install | passed |
| Frontend tests | 19 passed |
| Frontend lint and build | passed |
| Electron lint | passed |
| Ruff and ruff-format | passed (commit hook) |
| Docker builds and startup | **not run**, Docker not running |
| Electron packaging | **not run** |
| Browser check | **not run** (only on request) |

## Findings

Structure:
- `api/views.py` was 1495 lines mixing everything; Phases 4 and 5 split it.
- Backend tests were in one file; since Phase 2 they sit in `api/<package>/tests/`.
- Rates: `billing/rates.py` resolves them; the invoice Excel now uses it too.
- Hours are worked out twice, both in `billing/calculators.py`:
  `compute_regular_trip` (unrounded) and `display_hours` (2 decimals). Keep both.
- `company_parties` and `company_invoice_parties` are identical; both URLs stay.
- Frontend: `src/api/index.js` is only the 7-line client. Endpoint calls are
  written inside pages and components.
- `components/DutySlipTable.vue` is 750 lines, `style.css` 2042.
- No pricing arithmetic found in the frontend; it only displays rates.

Where the brief differs from the code:
- A **DutySlip is one trip**. An **Invoice** groups duty slips. So the packages
  are `duty_slips` and `invoices`, with no separate `trips`.
- Rates are already stored on each duty slip (migration 0013).
- `InvoiceItemsTable` no longer exists.
- There is no authentication on this branch.

Historical pricing (preserve exactly):
- A duty slip stores `base_rate`, `extra_km_rate`, `extra_hr_rate` (regular)
  and `outstation_rate`. Stored values win over current rates.
- Changing a slip's car or company clears them, so it is priced afresh.

Behaviour problems, to report and not fix here:
- A finalised invoice can be deleted, and its duty slips can be edited or
  deleted.
- Saving, assigning and re-totalling don't run in one transaction or lock rows.
- `GET /api/backup/` also pushes to GitHub.
- Outstation slips store no `base_rate`, so the invoice Excel "Basic Rate"
  column shows today's rate and changes when rates change.
- A stored `outstation_rate` of 0 counts as missing and is priced again.

## Backend target

`api` stays the only Django app.

```text
api/
  models.py        imports every model, so Django and old imports still work
  urls.py          stays the one URL list
  admin.py  apps.py  migrations/  management/  templates/
  common/          amount in words, currency symbol
  companies/       models, serializers, views, tests/
  fleet/           models, serializers, views, tests/
  billing/         models, rates, calculators, serializers, views, tests/
  duty_slips/      models, serializers, services, views, excel, tests/
  invoices/        models, serializers, views, pdf, excel, tests/
  backups/         export, restore, github, views, tests/
  business_settings/ models, serializers, views, tests/
```

`invoice.html` stays in `api/templates/`; moving it needs a settings change
and gains little.

| Model | Package |
|---|---|
| Company, Party | companies |
| Car | fleet |
| CompanyCarRate | billing |
| DutySlip | duty_slips |
| Invoice | invoices |
| BusinessSettings (GitHub fields included) | business_settings |

| Endpoints under `/api/` | Package |
|---|---|
| `companies/`, `companies/<id>/`, `parties/`, `invoice-parties/` | companies |
| `companies/<id>/rates/...` | billing |
| `cars/...` | fleet |
| `trips/...` | duty_slips |
| `invoices/...` including `edit/`, `assign/`, `pdf/`, `excel/` | invoices |
| `settings/` | business_settings |
| `backup/...`, `restore/` | backups |

Dependency direction (arrow means "may import"), one way only:

```text
invoices ──> duty_slips ──> billing ──> fleet, companies
backups ──> every package's models
every package ──> common          (common imports no package)
```

`duty_slips` imports nothing from `invoices`. Re-totalling an invoice moves to
`duty_slips/services.py`, the one place duty slips are changed: it sums the
slips of the invoice it is given. Assign and remove in `invoices` call it. The
model link is by name (`"api.Invoice"`).

### Billing design

Four different things, kept apart:

| Term | Where it lives |
|---|---|
| Standard Rate | fields on `Car` |
| Company Rate | `CompanyCarRate`; each field optional, `0` counts |
| Effective Rate | Company Rate over Standard Rate, at the time of pricing |
| Stored rate | fields on `DutySlip`; always wins for that slip |

- `billing/rates.py` holds `get_car_rates` (effective rates) and the "stored
  value first" rule. No renames here.
- `billing/calculators.py` keeps the current rules: 80 km, 8 hours, overnight,
  unrounded hours when pricing, 2 decimals for display.
- The Excel fallback may call the resolver only after the stored `base_rate`,
  as it does now.

### Backup isolation

Move as is: same JSON format (`version` 1.0), same restore. Split into export,
restore and GitHub transport. No provider interface.

### Models and migrations

- Keep the `api` app label and every class name, so table names, content types
  and permissions don't change.
- Never edit or rename a migration. `backup.py` imports
  `api.migrations.0013_dutyslip_rates` by name (now `backups/restore.py`).
- After Phase 6: `makemigrations --check` shows nothing, and a fresh database
  migrates from zero.

## Frontend target

```text
src/
  App.vue  main.js  router/
  features/<name>/   pages/  components/  composables/  api.js
      dashboard, companies, fleet, duty-slips, invoices, backups, settings
  shared/            api/client.js, components/, composables/, stores/,
                     utils/, directives/
  layouts/           BottomNav, AppBreadcrumb
  style.css          stays one file
```

- A component used by one feature lives in it; used by two or more, in
  `shared/`, unless one feature clearly owns it (for example the duty slip
  sheet and form belong to `duty-slips` and `invoices` imports them).
- Route paths don't change.
- Move files first. Pull API calls into `api.js` as a second step, one feature
  at a time, each covered by a test first.

## Phases

Each ends with all baseline checks, one commit (after approval), and a re-read
of this file.

2. **Characterisation tests and hygiene.**
   - Untrack the 4 `.pyc` files (the ignore rule already exists).
   - Delete `git-tree-full.txt`: a `tree` listing from one old commit, with no
     references.
   - Split `api/tests.py` into `api/<package>/tests/`, keeping all 27 tests.
   - Add only what protects a move: company rate precedence (full, partial,
     zero); exactly and over 80 km and 8 hours; overnight; outstation; standard
     and company rates changed after pricing, checked in the invoice total, PDF
     and Excel; re-total after remove and delete; response fields of moved
     endpoints. Documents are checked by their values, not their bytes.
3. **Billing.** Move rate and charge logic out of `services.py`.
4. **Backups.** Move export, restore and GitHub code; same format and behaviour.
5. **API by package.** Move views, serializers and services, one package at a
   time, including the re-total move above.
6. **Models.** Move one package at a time. Keep the single file if any check
   shows a schema change.
7. **Frontend.** Move files first; then move API calls, one feature at a time.
8. **Verification.** All checks, a fresh-database migrate, Docker builds,
   Electron packaging and smoke tests. Record anything that can't run.
9. **Documentation.** Write `docs/ARCHITECTURE.md`: layout, ownership,
   dependencies, adding a package, where code and tests go, billing and stored
   rates, backups, migration rules, link to the glossary. Then cut this file
   down to short package instructions without repeating it.

## Notes from Phase 2

- 62 backend tests pass (27 moved, 35 new). Deliberately breaking the
  thresholds, overnight rule, zero rate, stored rate, Excel fallback and
  re-total each made tests fail.
- Shared fixtures: `api/common/testing.py` and `testing_documents.py`.
- When tested code moves, change only the import and patch paths in tests,
  never the expected values.
- Two tests named `test_current_behaviour_...` record listed defects.

## Notes from Phase 3

- `billing/rates.py` and `billing/calculators.py` hold the rate and charge
  logic. `services.py` keeps only `compute_invoice_total` until Phase 5.
- `_calc_total_hrs` became `billing.calculators.display_hours`.
- The invoice Excel now queries the company rate once per slip that has no
  stored base rate, not once per invoice.
- 63 backend tests pass.

## Notes from Phase 4

- `api/backup.py` is gone. `backups/` has `export`, `restore`, `github` (all
  GitHub requests) and `views`. Same JSON format and responses.
- 68 backend tests pass; 5 were added for GitHub restore, the failure
  responses and unusable files, before the move.
- GitHub requests have no timeout (unchanged; a separate fix).

## Notes from Phase 5

- `api/views.py`, `serializers.py` and `services.py` are gone; each package has
  its own. `urls.py` is still the one URL list.
- `duty_slips/services.py` creates, updates, deletes and re-totals. No package
  below `invoices` imports it.
- Helpers made public where they cross modules: `amount_to_words`,
  `currency_symbol`, `invoice_reference`, `build_invoice_sheet`,
  `build_trips_sheet`, `build_invoice_html`.
- `common/money.py` holds amount in words and the one currency-symbol rule.
- 76 backend tests pass; 8 were added for error responses, car and company
  create/update, and logo upload, before the move.
- A real PDF render is not covered by tests (the renderer is mocked). Check it
  in Phase 8.

## Notes from Phase 6

- Each package has `models.py`; `api/models.py` only imports them. Relations to
  another package are by name (`"api.Company"`).
- `makemigrations --check` shows no changes; app label and table names are
  asserted in `management/tests/test_layout.py`. 77 backend tests pass.

## Notes from Phase 7

- `src/features/<name>/`, `src/shared/`, `src/layouts/`. Route paths unchanged.
- Every request goes through a feature's `api.js`; only those import the client.
  Company rates and guests are in `companies/api.js`.
- A page with its own function of the same name imports it as `...Request`.
- 59 frontend tests pass (route paths and every API function added).
- Components were moved, not split; `DutySlipTable.vue` and `style.css` are as before.

## Authentication branch (separate integration task)

- `feat/auth-users` has `0013_userprofile_invitationtoken` and
  `0014_disable_default_password_accounts`. This branch has
  `0013_dutyslip_rates`. Both `0013`s depend on `0012`.
- **Both `0013`s are already applied to the local database**, so don't renumber
  by default. A merge migration is the likely answer; decide at integration,
  after checking any other databases.
- Affected files: `backend/api/{admin,models,tests,urls,views}.py`,
  `backend/dutyslip/settings.py`, plus its new auth modules, which will need a
  package. Frontend pages, router and `style.css` overlap too.

## Risks

- **PR 25 size.** It holds bug fixes, the redesign and the restructure; the
  commit per phase is the review boundary.
- **Shared folder.** Another session works here; files will move under it.
