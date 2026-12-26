# Example backend feature: company rates

A company's own price for a car. Read the real files; this page only says what
to take from them.

| Concern | File under `backend/api/` |
|---|---|
| Model, relationships, one row per company and car | `billing/models.py` |
| Response shape | `billing/serializers.py` |
| Rate resolution, stored rate over both | `billing/rates.py` |
| Pricing | `billing/calculators.py` |
| Resolution tests, including `0` | `billing/tests/test_rate_resolution.py` |
| API and history tests | `billing/tests/test_api.py`, `test_historical_pricing.py` |

## Follow

- The package that owns the concept holds its model, rules and tests.
- Optional fields fall back one at a time, and `0` is a value.
- One function resolves rates; nothing else repeats it.

## Don't copy

- `billing/views.py` writes `request.data` to the model without the serializer
  validating it, so bad input becomes a server error. For validation follow
  `duty_slips/serializers.py` and `duty_slips/views.py`; for multi-step writes,
  `duty_slips/services.py`.
- The resolver and the rates list don't use `select_related`.
