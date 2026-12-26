# Package layout

How a package is arranged and how to add one. Ownership, dependencies and
billing rules are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## A backend package: `backend/api/<name>/`

Create only the files it needs.

| File | Holds |
|---|---|
| `models.py` | its models |
| `serializers.py` | validation and response shape |
| `views.py` | HTTP handling only |
| `services.py` | changes that take several steps |
| other modules | one clear job each, such as `pdf.py` or `excel.py` |
| `tests/test_*.py` | its tests |

`__init__.py` is needed in the package and in `tests/`.

## A frontend feature: `frontend/src/features/<name>/`

| File | Holds |
|---|---|
| `api.js` | its requests; the only file that imports the client |
| `pages/` | routed screens |
| `components/`, `composables/` | parts it owns |

## Adding a package

1. Name it from [the glossary](docs/DOMAIN_GLOSSARY.md).
2. Write a failing test in `api/<name>/tests/`.
3. Add the files. For a model: import it in `api/models.py` (and register it in
   `api/admin.py`), add it to `management/tests/test_layout.py`, then
   `makemigrations`. Refer to other packages' models by name (`"api.Car"`).
4. Add its URLs to `api/urls.py`.
5. Check it imports only downwards: see Dependencies in the architecture doc.
6. For the frontend: add `api.js` with a case in `tests/featureApi.spec.js`,
   the pages, then the route in `router/index.js` and in `tests/router.spec.js`
   and `tests/pageLoad.spec.js`.
