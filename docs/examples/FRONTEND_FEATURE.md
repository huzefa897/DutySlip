# Example frontend feature: cars

The smallest full create, edit and delete screen.

| Concern | File under `frontend/src/` |
|---|---|
| Requests | `features/fleet/api.js` |
| Page, form and state | `features/fleet/pages/Cars.vue` |
| HTTP client | `shared/api/client.js` |
| Route | `router/index.js` |
| Request tests | `../tests/featureApi.spec.js` |

## Follow

- Requests only through `api.js`.
- Shared `SkeletonList`, `ConfirmDialog`, `useConfirm`, `RowActionMenu`,
  `PaginationBar` and `usePagination`.
- Submit button disabled while saving, server errors shown in the form.
- A failed delete is reported; the list updates from the response.

## Don't copy

- A failed load shows the empty state. Show an error instead, as
  `DutySlipTable.vue` does with `useDutySlips`.
- The page has no interaction tests. A new screen needs them: see
  `tests/pages.spec.js`.
