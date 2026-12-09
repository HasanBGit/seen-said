---
name: django-modules
description: "Use when adding or changing a backend module, an endpoint, a service or selector, a cross-module call, an import-linter contract, or anything near blindness."
---

# Django modules

The backend is a modular monolith: one deployable, one database, hard borders between modules. Rules are enforced by CI, not by trust. Where files go is in `structure`.

## The module shape

Every module in `backend/apps/<module>/` has the same files:

| File | Holds |
|---|---|
| `models.py` | Tables. Private to the module |
| `services.py` | Writes. One transaction per use case. Returns typed results |
| `selectors.py` | Reads. No side effects. Scoped to the caller where data is private |
| `api/views.py`, `serializers.py`, `urls.py` | HTTP. Views call services and selectors, never the ORM |
| `public.py` | The only thing other modules may import |
| `tests/` | Factories and tests |

## The rules

1. **Import direction:** `api -> services, selectors -> models`. A view never touches the ORM.
2. **Module borders:** other modules import only `apps.<module>.public`. Never `models`, `services` or `selectors` of another module directly.
3. **No cross-module foreign keys.** Import rules cannot see a `ForeignKey`. Store the other module's id as a plain integer or UUID field and read through its `public` selectors. A module can then move out without untangling the schema.
4. **Services write, selectors read.** A selector that writes, or a service that only reads, is in the wrong file.
5. **Typed results at the boundary.** A service returns a result or raises a named error. The DRF exception handler maps it to HTTP. No silent fallbacks.
6. **Parse at the edge.** Serializers validate once. Services take frozen dataclasses.
7. **Fail closed.** Every view declares a permission class. A test fails if one is missing.
8. **Append-only reads.** A submitted read is never updated. A correction is a new read linked to the old one. Every read stores the catalogue version.
9. **The server controls the worklist.** The server picks the next scan for a reader.

## Blindness is an architecture rule

A radiologist sees images only. No report, no report label, no indication, no other reader's answers.

- `reference` (report labels per scan and finding) is admin-only. Only `analysis` imports `reference.public`.
- Radiologist endpoints live in modules that never import `reference`, and never read another reader's reads.
- The `forbidden` contract in `.importlinter` enforces it. **Never weaken it** to make a build pass.
- The blindness test (`backend/tests/architecture/`) logs in as a radiologist, calls every endpoint they can reach, and fails if any response holds report text, a report label, the indication or another reader's answer. It is the most important test in the repo.
- Adding a report-like field to a radiologist serializer must break that test. If it does not, the test is too weak: fix the test.

The two-reader rule sits in `assignments`: it refuses to give one scan to the same reader twice or to a third reader.

## Add a module

1. Pick the owner of the data. If it fits in an existing module, put it there. A new module needs a reason in `docs/architecture.md`.
2. Create `backend/apps/<module>/` with the files in the table. Add `AppConfig` and register it in `config/settings/base.py`.
3. Write `public.py` first: the few functions other modules need, and nothing else. Re-export from `selectors.py` and `services.py` by name.
4. Add the module to `.importlinter`:
   - to the `independence` contract, so modules do not import each other's internals,
   - to the `layers` contract, in the right order,
   - to the `forbidden` blindness contract if it holds admin-only or other-reader data.
5. Write the first test through a service, and an API test for the permission class (admin, radiologist, anonymous).
6. Run `cd backend && uv run lint-imports && uv run pytest -q`.
7. Prove the contract is real: add a forbidden import, see `lint-imports` fail, then remove it.
8. Update `docs/architecture.md` and the `structure` skill if the layout changed.

## Contract shape

```ini
[importlinter]
root_packages = apps

[importlinter:contract:module-borders]
name = Modules import each other only through public
type = independence
modules =
    apps.accounts
    apps.catalogue
    apps.studies

[importlinter:contract:blind-readers]
name = Radiologist side never reaches reference
type = forbidden
source_modules = apps.reads.api
forbidden_modules = apps.reference
```

Use the exact names from the real `.importlinter`. An `independence` contract also blocks `public` imports, so each allowed one is listed in `ignore_imports`. Keep that list short and on purpose. A `layers` contract fixes the order of modules, and each blindness rule is a `forbidden` contract.

## Review checklist

- [ ] Other modules import only `public`
- [ ] No `ForeignKey` to another module's model
- [ ] Views call services and selectors only
- [ ] Every view has a permission class and an object check
- [ ] `lint-imports` passes, and a deliberate forbidden import fails
- [ ] The blindness test passes and was not edited to pass
- [ ] `public.py` is as small as it can be
