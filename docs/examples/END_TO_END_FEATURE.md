# Example end-to-end feature: assigning duty slips to an invoice

It crosses every layer. **The current code is not yet the model to copy**: this
page gives the target and says where today's code falls short.

## Requirement

Put selected duty slips on a draft invoice. All must belong to its company and
match its duty type, and none may be on a finalised invoice. Totals of the
invoices gaining and losing slips stay correct.

## Path

| Step | Where |
|---|---|
| Tests first: success, each refusal, rollback | `backend/api/invoices/tests/test_assignment.py` |
| `POST /api/invoices/<id>/assign/` with `duty_slip_ids` | `backend/api/urls.py` |
| HTTP handling | `assign_duty_slips_to_invoice` in `invoices/views.py` |
| Totals | `compute_invoice_total` in `duty_slips/services.py` |
| Request | `frontend/src/features/invoices/api.js` |
| Screen, success and failure | `InvoiceDetail.vue` |

## Target

One service function, in one `transaction.atomic()`:

1. Lock the target and previous invoices, then the duty slips.
2. Check eligibility on the locked rows.
3. Assign.
4. Re-total every affected invoice.

The view only turns the result into a response.

## Gaps today

- The checks and writes are in the view, with no transaction and no locks.
- Unknown ids are ignored rather than refused.
- Tests cover refusals and re-totalling, not rollback or concurrency.
- Removing a slip doesn't check that the invoice is draft.

Fix these test-first in their own change, then treat this as canonical.
