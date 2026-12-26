# API design

Rules for new endpoints under `/api/`. The full list of routes is
`backend/api/urls.py`. Existing endpoints that differ are listed at the end;
changing one is a breaking change and needs its own task.

## URLs

Plural kebab-case nouns with a trailing slash: `/duty-slips/`,
`/duty-slips/42/`, `/companies/7/guests/`. Payload fields are snake_case, named
as in the [glossary](DOMAIN_GLOSSARY.md). Use an action URL only when a plain
update would hide a real business operation, as `invoices/<id>/assign/` does.

## Methods

| Method | Meaning |
|---|---|
| GET | read; changes no business state |
| POST | create, or run an explicit operation |
| PUT | replace a resource |
| PATCH | change part of a resource |
| DELETE | remove a resource or association |

Generating a PDF or Excel file may use GET. Repeating a request must not create
duplicate invoices or assignments.

## Status codes

200 read or updated, 201 created, 202 accepted for later, 204 no content, 400
invalid, 401 not signed in, 403 not allowed, 404 not found, 409 conflicts with
the current state. A failure never returns 2xx. Existing state conflicts, such
as changing a finalised invoice, return 400.

## Bodies

Field errors are DRF's `{"field": ["message"]}`; other errors are
`{"error": "message"}`. Keep response shapes stable. A new list that can grow
without bound is paginated and ordered.

## Records and their details

`DELETE` hides a record. A response for one duty slip or invoice carries
`business_details`; so does `duty-slips/?ids=1,2`, which returns just those.

## Existing exceptions

- `GET /api/backup/` also pushes to GitHub.
- `POST /api/companies/<id>/rates/` creates or updates.
- Duty slips and cars update with PUT and have no PATCH.
- `backup/` and `restore/` are action URLs, not resources.
- List endpoints return everything; the frontend paginates.
  `duty-slip-drafts/` is the one paged by the server (`results`, `next`).
