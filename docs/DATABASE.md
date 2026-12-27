# Database

PostgreSQL through the Django ORM, configured by the `POSTGRES_*` variables.

## Transactions

Writes that form one business operation succeed or fail together, inside
`transaction.atomic()`. Examples: saving a duty slip and re-totalling its
invoice, moving several duty slips between invoices, restoring a backup
(`backups/restore.py` already does this). Don't wrap plain reads.

`atomic()` alone doesn't stop two requests overwriting each other. Where two can
change the same rows:

- lock them with `select_for_update()`, always in the same order (invoices by
  id, then duty slips by id);
- or use `F()` expressions, conditional updates or unique constraints.

An external call can't be rolled back. Run it after the commit
(`transaction.on_commit`), give it a timeout, and report its failure.

## Integrity

Use foreign keys, unique and check constraints and required fields, as well as
serializer validation. Choose `on_delete` so history survives: a duty slip's
company and car are `PROTECT`, its invoice `SET_NULL`.

## Deleting and snapshots

Delete with `soft_delete()`, never `delete()`; only a restore removes rows.
Unique constraints apply to live rows only. Don't read a company's, car's or the
business's current details for an existing record: use what it stored.

## Queries

- `select_related` for foreign keys, `prefetch_related` for collections, when
  the access pattern needs them.
- No queries inside loops without a reason.
- `exists()`, `count()` and aggregation instead of loading rows into Python.
- Bulk operations and `update()` skip `save()` and signals; check nothing
  depends on them.
- Protect a performance fix with `assertNumQueries`.

Correctness comes first: an optimisation never skips validation or a transaction.

## Migrations

- Never edit, rename or delete an existing one.
- Check the generated file renames rather than drops, and try it on a populated
  and on an empty database.
- Run `makemigrations --check` after model changes.
- A renamed model or field also needs a translation in `backups/legacy.py`, so
  old backups keep restoring.
- Moving code must not change the schema.

The current gaps are under [Known issues](ARCHITECTURE.md#known-issues).
