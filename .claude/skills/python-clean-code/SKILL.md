---
name: python-clean-code
description: "Use when writing or reviewing Python in backend/: types, services and selectors, errors, ORM queries, function and module size, and the ruff and mypy checks."
---

# Python and clean code

Ruff and mypy are the cheapest reviewers. Write code so they can do their job. Where a file goes is in the `structure` skill, and how modules relate is in `django-modules`.

## Principles, and what they mean here

| Principle | In practice |
|---|---|
| Simple first | The simplest code that is correct. If a reader needs a diagram, simplify |
| No speculation | No option, parameter, layer or file for a need that does not exist yet. No event bus, no Celery, no cache until a need is written down |
| One home per rule | A rule lives in one function that everyone calls. Wait for the third copy before you abstract |
| One job | A function does one thing. A module has one reason to change |
| Pure apart from I/O | Parsing, rules and drawing are separate. Rules are plain functions with tests, not code inside a view or a queryset loop |
| Least surprise | A name says what the thing does. A function called `get_x` or `list_x` never writes |

## Types

- Every public function has type hints for its arguments and return. `mypy` runs in strict mode.
- **Parse at the edge, trust in the middle.** DRF serializers validate a request once. Services take a frozen `dataclass`. Inside the module nothing checks the same thing again.
- **No `Any` that leaks.** `dict[str, Any]` is fine for one row, not for a value that travels through five functions. Give it a name and fields.
- **No `# type: ignore` without a reason** on the same line.
- **States are enums or unions,** not three optional fields. End a `match` over them with `assert_never`.
- Use the standard library first: `datetime.UTC`, `str | None`, `list[str]`, `pathlib`.

## Services and selectors

- `services.py` writes. One public function per use case, one transaction (`transaction.atomic`). It returns a typed result.
- `selectors.py` reads. No side effects. Always scoped to the caller where the data is private.
- Views never touch the ORM. They call a service or a selector and map the result to HTTP.
- Expected failures (a third reader, a scan already read) are return values or a named exception that the DRF exception handler maps to HTTP. The caller can see them.

## Errors

- **No silent fallbacks.** A failed read, an unexpected shape or a missing setting is an error the caller sees, never a default that hides it. This matters most for answers: a finding that is not answered is not "negative".
- Catch the exception you expect (`IntegrityError`, `ValidationError`), not `Exception`. Never `except: pass`. Re-raise with `raise ... from err`.
- Catch once at a boundary, turn it into a plain message, and log the detail once. Logs carry ids and counts, not report text, reads or names.

## Functions and modules

- Small functions with early returns. More than two levels of nesting means split it.
- No boolean parameter that flips behavior. Use two functions or a named option.
- About 40 lines per function and about 300 per file are a smell. Split by responsibility, not by line count.
- Name by meaning: `next_scan_for_reader`, `is_complete`. Never `data`, `info`, `temp`, `utils.py` or `helpers.py`.
- No dead code, no commented-out code, no `TODO`. Delete what you replace, with its tests and docs.
- Comments say why (a constraint, a trap, a decision), never what.
- Times are timezone-aware: `django.utils.timezone.now()`.

## ORM

- No query in a loop. Use `select_related`, `prefetch_related` or one query with `in_bulk`.
- Name the fields you need with `.only()` or `.values()` when the model is wide.
- Write only through services. A model never calls another module's model.
- Raw SQL only with bound parameters. Never an f-string with a value in it.

## Run the checks

```bash
cd backend
uv run ruff check .
uv run ruff format --check .      # uv run ruff format <file> to fix a new file
uv run mypy
uv run pytest -q
```

## Review checklist

- [ ] Type hints on every public function, no stray `Any`, no unexplained `type: ignore`
- [ ] Input parsed once at the edge
- [ ] No broad `except`, no swallowed error, no default that hides a failure
- [ ] Views call services and selectors only
- [ ] No query in a loop
- [ ] No function or module that does several jobs
- [ ] Old code, tests and docs for what you replaced are gone
