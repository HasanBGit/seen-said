---
name: structure
description: "Use when adding or moving a file, or when you need to know where something lives: the repo layout, backend modules, frontend features, import direction, naming."
---

# Structure

```
backend/
  config/            settings/{base,dev,prod}.py, urls.py, wsgi.py
  apps/<module>/     models.py, services.py, selectors.py, api/, public.py, tests/
  tests/architecture/   blindness, permission and layout tests
  pyproject.toml  .importlinter  uv.lock
frontend/src/
  app/               router, providers, layout
  features/<name>/   api, components, hooks, types, index.ts
  components/        shared UI parts built on the design tokens
  lib/               api client, named helpers
  styles/            tokens.css, tailwind.config.ts
catalogue/           findings_v1.yaml, indications_v1.yaml (frozen before reads start)
branding/            tokens.json, the one source for colors
tools/branding/      make_halqa.py, check_contrast.py
docs/                architecture.md, reviewer-guide.md, metric.md, decisions/ (ADRs)
data/                README.md and DATASET_CARD.md only. No scans, reports or reads
.claude/skills/      these skills
```

Backend modules: `common`, `accounts`, `catalogue`, `studies`, `reference`, `assignments`, `reads`, `analysis`. What each owns is in `docs/architecture.md`. How to add one is in `django-modules`.

## Backend shape

- **`models.py`** holds the module's tables. Nothing outside the module imports it.
- **`services.py`** holds writes. One transaction per use case.
- **`selectors.py`** holds reads. No side effects.
- **`api/`** holds `views.py`, `serializers.py` and `urls.py`. Views call services and selectors, never the ORM.
- **`public.py`** is the only file other modules may import.
- **`tests/`** has factories and tests for the module.

Do not create a file until you have something to put in it. Name files by what they hold. Never `utils.py`, `helpers.py` or `common.py` (the `common` module is the shared kernel, not a dumping ground).

## Where does X go?

| You are adding | Put it in |
|---|---|
| A new table | `apps/<module>/models.py` and a migration (skill `database-changes`) |
| A rule, calculation or write | `apps/<module>/services.py`, with a test |
| A read | `apps/<module>/selectors.py` |
| An endpoint | `apps/<module>/api/` with a permission class |
| Something another module needs | A function in the owner's `public.py` |
| The agreement or accuracy formula | `apps/analysis/metrics.py`, one pure function with hand-computed tests |
| A finding or an indication | `catalogue/*.yaml`, as a new version. A frozen file is never edited |
| A new screen | `frontend/src/features/<name>/`, composed in `app/` |
| A part used by two features | `frontend/src/components/` |
| A helper used by two features | `frontend/src/lib/<what-it-does>.ts` |
| A color, radius or type size | `branding/tokens.json` (skill `frontend-and-design-tokens`) |
| An env variable | `.env.example`, `config/settings/` and the README |
| A dependency | `uv add` or `npm install`, with the lockfile. Ask first (skill `supply-chain`) |
| A decision that changes the layout or the build | `docs/decisions/ADR-NNN-what-it-decides.md`: context, decision, alternatives |
| A test | `tests/` in the module, or `backend/tests/architecture/` for rules about the whole backend |

## Import direction

Backend:

```
api -> services, selectors -> models
other modules -> <module>.public only
```

`reference` is imported only by `analysis`. Nothing on the radiologist path imports `reference` or `reads` of another reader. `lint-imports` enforces this.

Frontend:

```
app -> features -> components, lib
```

`components` and `lib` never import from `features` or `app`. Features never import each other. Use the `@/` alias across folders and relative paths inside a folder.

## Naming

- Python: modules and functions `snake_case`, classes `PascalCase`. Functions are verbs (`assign_reader`, `list_open_scans`). Booleans start with `is_`, `has_` or `can_`.
- TypeScript: components `PascalCase.tsx`, everything else `kebab-case.ts`. Hooks start with `use`.
- Tests: `test_<topic>.py` in the module, `<topic>.test.ts` beside the frontend file.
- Docs: new pages are lower case with hyphens. Only root files that GitHub and tools look for are upper case.
- No pull request number, ticket id or date in a code, test or doc name.
- Branches and commits: `pull-request` skill.

## Size

About 300 lines per file and about 40 per function. A longer one is a reason to split by responsibility.
