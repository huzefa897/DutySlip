# Frontend conventions

Vue 3 with `<script setup>`, Vue Router, Axios, reka-ui, Lucide icons, Tailwind
and one stylesheet (`src/style.css`). The folder layout is in
[ARCHITECTURE.md](ARCHITECTURE.md).

## Commands, from the repository root

```sh
pnpm install
pnpm nx run web:serve
pnpm nx run web:test
pnpm nx run web:lint
pnpm nx run web:build
```

`web:lint` runs with `--fix`, so it edits files.

## Before adding anything

Look for it in `shared/` and in the owning feature. Extend what exists rather
than copying it. A component lives with the feature that owns it and moves to
`shared/` only when no feature owns it.

| Need | Use |
|---|---|
| Loading placeholder | `shared/components/SkeletonList.vue` |
| Confirm before destroying | `ConfirmDialog.vue` with `useConfirm` |
| Pages of a list | `PaginationBar.vue` with `usePagination` |
| Ticking rows of a list | `useSelection` |
| Row menu | `RowActionMenu.vue` |
| Label on hover | `HoverHint.vue` |
| Search, badges, sort and filter | `FilterBar.vue` with `utils/listFilters.js` |
| Row tick box | `SelectBox.vue` |
| Icon from a one-colour image | `MaskIcon.vue` |
| Page actions | `ActionBar.vue` |
| Toast message | `notify` in `shared/stores/notification.js` |
| Currency symbol | `shared/stores/currency.js` |

Use a library for icons, menus and skeletons instead of hand-building them.

## Requests

A feature's `api.js` is the only file that imports `shared/api/client.js`. Add a
case to `tests/featureApi.spec.js` for every new request.

## State

Keep it in the component, then in a composable (see `useDutySlips`). Use a store
only for state the whole app shares. The server's values are the truth; the
frontend never prices a duty slip.

## Complete screens

Handle loading, empty, load failure, validation errors, failed saves and
deletes, double submission, confirmation of destructive actions and refreshing
after a change. No controls that do nothing.

## Appearance

Use the variables and classes in `style.css` before adding new ones.

Example: [a frontend feature](examples/FRONTEND_FEATURE.md).
