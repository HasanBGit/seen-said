# Architecture

SeenSaid is one Django project and one React app. The backend is a modular monolith: one deployment, one database, hard borders between modules. The reasons are in [ADR-001](decisions/ADR-001-modular-monolith.md).

## What the system must do

1. Show a radiologist a scan, and only the scan.
2. Record, for every finding on the list, positive, negative or uncertain.
3. Give each scan to exactly two different radiologists, who never see each other's answers.
4. Let the study team compare the two reads with the report labels, by how important each finding is.

Rule 1 is the one that must not break. It is built into the code layout, not left to the screens.

## Backend modules

| Module | Owns | Who can reach it |
|---|---|---|
| `common` | `Result` type, error responses, small shared helpers. No business logic | all modules |
| `accounts` | Users, the two roles (`admin`, `radiologist`), login and logout | all modules |
| `catalogue` | Loads and checks the findings list from `catalogue/*.yaml` | reader side, analysis |
| `studies` | Datasets, scans, scan images | reader side, analysis |
| `assignments` | Which two radiologists read which scan, and which scan is next for a reader | reads, analysis, and the admin screen that assigns scans |
| `reads` | A radiologist's read: one answer per finding, confidence, notes. Append only | the radiologist API, analysis |
| `reference` | Report labels per scan and finding, and the indication | `analysis` only |
| `analysis` | Reading activity for the study team, and the study's comparisons (not served) | admin only |

Each module has `models.py`, `services.py` (writes), `selectors.py` (reads), `api/`, `public.py` and `tests/`. Other modules import only `public.py`. There are no foreign keys between modules: a module stores another module's id and reads through its `public.py`.

## Rules the checks enforce

`backend/.importlinter` holds two contracts, run by `lint-imports`:

- **Layers.** `analysis` may import `reads` and `reference`, which may import `assignments`, then `studies` and `catalogue`, then `accounts`, then `common`. Never upward.
- **Blindness.** `reads`, `studies`, `assignments`, `catalogue`, `accounts` and `common` may not import `reference`.

Tests add what imports cannot see:

- `tests/test_blindness.py` signs in as a radiologist and checks that no response contains the report, report labels, the indication, importance, or another reader's answers. It fails if a serializer adds one of those fields.
- `assignments` refuses a third reader for a scan and the same reader twice. An admin assigns several scans at once, all of them or none, and radiologists read them in that order. The app has no way to undo an assignment.
- Every view declares a permission class, and a test fails if one is missing.
- Submitted reads are not edited. A correction is a new read. Every read stores the version of the findings list it was made against.
- The server chooses the next scan. A radiologist cannot browse the list of scans.

Writes go through `services.py` and return a typed `Ok` or `Err`. The API layer turns an `Err` into an HTTP error. A failed write is never hidden.

## Frontend

```
frontend/src/
  app/          session, role switch, header, the study team's pages
  features/     auth, reader, analysis, assignments (each feature owns its screens and logic)
  components/   shared parts built on the design tokens (Ring, Button, StateMessage)
  lib/          API client and generated API types
  styles/       tokens.css (generated), index.css
```

Imports go one way: `app` to `features` to `components` and `lib`. ESLint rejects the default Tailwind palette, hex colours, gradients and arbitrary values. Colours come from `branding/tokens.json` only, through `tools/branding/build_tokens.py`.

The reader is a stepper of cards. Each card holds one finding with three choices (positive, negative, uncertain). A positive also asks for a confidence. The last card lists every answer and has a notes box. Submit stays off until every finding is answered, so "not answered" can never pass as "negative".

## API types

`drf-spectacular` writes `backend/openapi.json`. `openapi-typescript` turns it into `frontend/src/lib/api-types.ts`. `make drift` regenerates both and fails if they changed, and CI runs it.

## Checks

`make check` runs `ruff`, `mypy`, `lint-imports`, `pytest`, ESLint, Vitest, the production build, the colour contrast check, the drift check and the em dash scan. CI runs the same steps.

## Not built yet

- A full scrollable CT volume viewer. The first version shows pre-rendered slices that scroll. A blind read needs the whole volume, so a volume viewer is a later decision and gets its own ADR.
- The consensus rule and the indication-aware accuracy. They are open points in [metric.md](metric.md) and are not coded.
- Hosting real study data. The app is ready to run on Railway with synthetic data ([ADR-003](decisions/ADR-003-railway-hosting.md), [deploy.md](deploy.md)). Where real scans and reads may be stored is not decided.
