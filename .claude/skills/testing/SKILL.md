---
name: testing
description: "Use when writing or running tests, and before opening a pull request: what to test, show the test fail first, the blindness and two-reader tests, the pre-PR checklist."
---

# Testing

pytest for the backend, Vitest with Testing Library for the frontend. Static checks come first: strict types and lint catch a large share of mistakes before anything runs.

| Layer | Tool | Covers |
|---|---|---|
| Static | `ruff`, `mypy`, ESLint, `tsc` | Types, unused code, import direction |
| Architecture | `lint-imports`, `backend/tests/architecture/` | Module borders, blindness, permission classes |
| Service tests | pytest-django | Rules in `services.py` and `selectors.py`. Most tests live here |
| API tests | pytest-django, DRF client | Status codes, permissions, response shape. Few and focused |
| Frontend | Vitest, Testing Library | Pure functions and components with their states |
| In the app | `make dev`, a browser | The flow you changed, with synthetic data |

## Rules for tests

- **Show the test fail first.** For a bug fix or a new rule, write the test, run it, and watch it fail for the right reason. Then write the code and watch it pass. A test that never failed proves nothing. Use the `tdd` skill.
- One behavior per test, named as a sentence: `test_third_reader_is_refused`.
- Arrange, act, assert. No logic in tests (no loop that computes the expected value).
- Test the edges: empty, one, many, too long, wrong role, not assigned.
- Test through services and selectors, not through private helpers. Test what goes in and what comes out.
- No network and no model calls. Use factories under each module's `tests/`.
- **Synthetic data only.** Invented scans, findings and users. Never a real scan, report text, read or patient detail, even in a fixture.
- Fix dates. Pass a time in, or freeze it. A test must not depend on today.
- Hand-computed cases for `analysis/metrics.py`: write the expected number on paper first, put the working in a comment, then assert.

## Two tests that must always exist

1. **Blindness** (`backend/tests/architecture/`). It logs in as a radiologist, calls every endpoint the radiologist can reach, and fails if any response holds report text, a report label, the indication or another reader's answer. Add a report field to a radiologist serializer and it must fail. Never weaken it to get a green run.
2. **Two-reader rule** (in `assignments/tests/`). One scan cannot go to the same reader twice or to a third reader.

Also keep: a test that fails when a view has no permission class, and a test that a reader cannot open a scan that is not assigned to them.

## Running

```bash
make check                                       # everything CI runs
cd backend && uv run pytest -q                   # all backend tests
cd backend && uv run pytest -q apps/reads -k blind   # one module, filtered
cd backend && uv run lint-imports                # module borders
cd frontend && npm test                          # Vitest
cd frontend && npm run lint && npm run build
```

## Frontend tests

- Test the rules (sorting, validation, "all findings answered") as plain functions.
- Test components by what a person sees and does: labels, roles, keyboard. Not by class names.
- Each screen test covers the five states: loading, empty, error, partial, success.
- The reader grid test proves an unanswered row blocks submit.

## Before you open a pull request

- [ ] `make check` passes (ruff, mypy, pytest, `lint-imports`, ESLint, Vitest, build, OpenAPI drift)
- [ ] New logic has tests. A bug fix has the test that failed first
- [ ] A new endpoint has a permission class and tests as admin, as radiologist, as anonymous
- [ ] A new module has its import-linter contract and passes the blindness test
- [ ] A migration applies on an empty database and the suite passes on it
- [ ] The generated OpenAPI types are up to date
- [ ] You opened the changed screens in the running app, light and dark, with synthetic data
- [ ] No scan, report text, read, key or real patient data in the diff
- [ ] The pull request says which tests you ran and their counts
