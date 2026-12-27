# Terminology audit and rename plan

**Done.** The renames below have been applied; this is the record of why. It
describes the code as it was before them.

Audited on the working tree of `fix/data-and-billing-bugs`. Code has since
moved into packages; see `ARCHITECTURE.md` for current paths.
Nothing has been renamed.

## What differs from the proposal

1. **"Billed To" is wrong on screen.** `InvoiceSheet.vue` prints the guest
   there; the PDF (`invoice.html`) prints the company, then the guest.
2. **The user guide uses the old meanings.** Before migration 0010, "DutySlip"
   meant today's Invoice and "Entry" meant today's duty slip. `USER_GUIDE.md`
   still says so, so it needs rewriting, not search-and-replace.
3. **There is no duplicate Trip model.** `DutySlip` is the only journey model;
   "trip" survives in related names, URLs, files and labels.
4. **`invoice_type` is Duty Type.** `DutySlipSerializer.validate` requires it to
   equal each slip's `trip_type`.
5. **`driver_bhatta` is already the field name.** Only labels say "Bhatta".
6. **`EffectiveRates`, `TripType` and viewsets do not exist.** Views are functions
   and duty types are choice lists. No need to add any.

## By change type

| Change | Existing | Target | Where | Public API | Stored data |
|---|---|---|---|---|---|
| Label | Party, Party Name | Guest | forms, tables, report, Excel | | |
| Label | Vehicle | Car | `InvoiceSheet.vue`, `invoice.html` | | |
| Label | Trip Type, Bhatta | Duty Type, Driver Bhatta | tables, forms, PDF, Excel | | |
| Label | Entry, entries | Duty Slip | `Cars.vue`, `InvoiceList.vue`, `DutySlipTable.vue` | | |
| Internal | `TripList`, `TripFormModal`, `CreateTrip`, `trips` variables | `DutySlip...` | `frontend/src`, tests | | |
| Internal | `compute_trip` and similar, `get_car_rates` | `...duty_slip...`, `resolve_effective_rates` | services, views, tests, seed | | |
| API | `/trips/` | `/duty-slips/` | `urls.py`, frontend calls | yes | |
| API | `parties/`, `invoice-parties/` | `guests/`, `invoice-guests/` | `urls.py`, frontend calls | yes | |
| API, schema | `invoice.trips`, `company.trips` | `duty_slips` | models, serializer | yes (`trips` field) | |
| API, schema | `Party`, `party`, `party_name` | `Guest`, `guest`, `guest_name` | models, everywhere | yes | yes |
| API, schema | `trip_type`, `invoice_type` | `duty_type` | models, everywhere | yes | yes |
| API, schema | `row_total`, `grand_total` | `amount`, `total` | models, everywhere | yes | yes |
| Schema | `CompanyCarRate`, `car_rates`, `company_rates` | `CompanyRate`, `company_rates` | models, admin, backup | | yes |
| Documentation | entries, party, old "duty slip" | glossary terms | `USER_GUIDE.md`, `readme.md` | | |

## Compatibility

- **API consumers:** the bundled frontend, and the Electron health check, which
  only calls `/api/cars/`. They ship together, so no transitional aliases.
- **Database:** `RenameModel` and `RenameField` only. Check each generated
  migration renames rather than drops, on a populated and on a fresh database.
- **Backups:** version 1.0 files use `parties`, `trips`, `company_car_rates` and
  the old field names. Write version 2.0, keep accepting 1.0, and translate in
  the backup code only. Add a 1.0 fixture test before renaming anything.
- **Rate recovery:** restore imports `recover_rates` from migration 0013, which
  reads `trip_type` and `row_total`. After a rename it fails for old backups.
  Move that logic into the backup translation; leave the migration untouched.

## Order

1. Commit the current work.
2. Finish the restructure, which keeps all names and URLs as they are.
3. Add the backup 1.0 fixture test.
4. Labels and internal names, test-first.
5. Database and API renames, one concept at a time.
6. Rewrite the user guide and readme.

## Decisions (final)

1. The screen invoice shows the company under "Billed To" and the guest
   separately, as the PDF does.
2. The field stays `status`; it is not renamed to `workflow_status`.
3. `invoice_type` is renamed to `duty_type`.
