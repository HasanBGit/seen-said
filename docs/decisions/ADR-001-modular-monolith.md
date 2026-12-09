# ADR-001: Modular monolith

Status: accepted, 2026-12-09

## Context

The platform is small: a few radiologists, a few dozen scans. It also has one rule that must never break: a radiologist must not see the report, the indication or the other reader's answers. We want hard borders between parts of the code without running several services.

## Decision

One Django project, one database, one deployment. The code is split into modules under `backend/apps/`. Each module has `models.py`, `services.py` (writes), `selectors.py` (reads), `api/`, `public.py` and `tests/`.

- Other modules may import only `<module>.public`.
- No foreign keys between modules. Reference by id and read through `public`.
- Import Linter contracts and a test in `tests/architecture/` check these rules in CI.
- The `reference` module (report labels, indications) cannot be imported by the modules a radiologist reaches. This is the blindness rule, and a test checks it at the API level too.

The frontend uses feature folders with one-way imports, checked by ESLint.

## Why not microservices

There is one team and one deployment. Services would add network calls, deployment work and failure cases with no gain. Borders enforced in CI give most of the benefit, and a module with its own `public.py` and no foreign keys can be moved out later.

## Consequences

- Adding a module means adding its `public.py` and an entry in `.importlinter`.
- Joins across modules are done in code, through `public`, not in SQL. This is fine at this size.
- No event bus, no task queue and no cache until a need is written down here.

Sources: [Platform Django, the modular monolith](https://platform-django-template.readthedocs.io/en/latest/0-introduction/the-modular-monolith.html), [HackSoft Django Styleguide](https://github.com/HackSoftware/Django-Styleguide/blob/master/README.md), [Import Linter contract types](https://import-linter.readthedocs.io/en/stable/contract_types/).
