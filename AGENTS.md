# DutySlip engineering standards

The single source of repository-wide rules, for developers and AI agents alike.
Add new rules here, not in tool-specific files. Keep this file to rules;
explanations and examples belong in `docs/`. Agents read only this file, so a
skill or guide counts only when it is linked here.

## Read before changing code

| Changing | Read |
|---|---|
| Any name, label or field | [Domain glossary](docs/DOMAIN_GLOSSARY.md) |
| Where code goes, dependencies, known issues | [Architecture](docs/ARCHITECTURE.md) |
| A new package or feature | [Package layout](Package-layout.md) |
| Django or DRF code | [Backend](docs/BACKEND.md) |
| Vue code | [Frontend](docs/FRONTEND.md) |
| Endpoints | [API design](docs/API_DESIGN.md) |
| Models, writes, queries, migrations | [Database](docs/DATABASE.md) |
| Tests | [Testing](docs/TESTING.md) |

To review a pull request, follow
[the PR review skill](.claude/skills/pr-review/SKILL.md).

Worked examples from this repository: [backend](docs/examples/BACKEND_FEATURE.md),
[frontend](docs/examples/FRONTEND_FEATURE.md),
[end to end](docs/examples/END_TO_END_FEATURE.md).

Where code and these documents disagree, say so. Don't quietly copy either one.
Existing code that breaks a rule is listed under
[Known issues](docs/ARCHITECTURE.md#known-issues); it is not a pattern to follow.

## Workflow

1. Understand the requirement. Ask before building on an unclear business rule,
   and before any schema or API change that is hard to undo.
2. Find what already does it, and reuse it.
3. Write a failing test and check it fails for the intended reason.
4. Write the smallest complete solution, then refactor.
5. Run the [checks](docs/TESTING.md#checks).
6. Update the documents that the change makes wrong.
7. Review the whole diff.

## Design

- Write a plain hyphen (`-`), never an em or en dash, in code, on-screen text,
  comments and docs.
- Prefer the simpler option that matches what the repository already does.
- No speculative abstractions, layers, dependencies or optimisation.
- No empty packages, placeholders, dead code or debugging statements.
- Fix understood root causes; don't work around them.
- Preserve behaviour unless a change was asked for.
- Keep refactoring and functional changes separate.

## Business rules

- A duty slip is one hired journey and belongs to at most one invoice.
- A guest travels; a company pays. The business is the firm issuing invoices.
- A duty slip has an **amount**; an invoice has a **total**.
- Effective rate: the company rate over the standard rate, field by field. An
  explicit `0` is a rate, an empty value is not.
- A priced duty slip keeps its stored rates. Never reprice history at today's
  rates.
- Duty slips and invoices are snapshots. A later change to a rate, company, car
  or business detail never changes one already created.
- A finalised invoice and its duty slips are locked until it is reopened.
- An issued invoice number never changes, and its serial is never reused.
- Delete means soft delete. Nothing is removed from the database.
- Every change is recorded in the audit log, and the user confirms it first.
  Autosaving a duty slip draft is the one exception; discarding one is both.
- Only `billing` resolves rates and prices duty slips. Views, PDF, Excel and the
  frontend use the stored results.
- Money is `Decimal`, never a binary float. Don't change rounding by accident.
- A change to a financial rule needs a regression test and a documented reason.

## Code

- Views handle HTTP. Serializers validate. Services hold multi-step writes.
- A write that changes several rows is one transaction.
- Use the Django ORM. Raw SQL needs a stated reason, parameters and a test.
- New endpoints are RESTful, and `GET` never changes business state.
- Frontend requests go through the feature's `api.js`; only it imports the
  HTTP client.
- A user-facing feature handles loading, empty, error and success states, and
  confirms destructive actions.

## Security

- Treat all input as untrusted and check it in the backend.
- Never commit credentials, tokens, secrets or production data, and never return
  them in responses, logs or backups.
- Treat an Aikido finding as real, even one that looks like a false positive:
  add a guard and fix it.
- There is no authentication yet. Don't expose this app to an untrusted network.

## Migrations

- Never edit, rename or delete an existing migration.
- Never reset a database to get past a migration problem.
- Plan for existing data and existing backups. See [Database](docs/DATABASE.md).

## Git

- Don't commit, push, open or merge pull requests, or run destructive Git
  commands without the user's approval.
- Keep changes focused; no unrelated files or generated output.

## Done

- The requirement works, its tests exist and pass, and the checks pass.
- Documents are up to date.
- Anything not verified, and any risk left open, is stated. Never report a test
  as run when it wasn't; a passing build alone isn't done.

Agents verify UI changes with tests, lint and build. Open a browser only when
the user asks.
