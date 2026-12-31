<p align="center"><img src="assets/banner.png" alt="SeenSaid: Halqa, the CT ring with one eye and a speech bubble" width="720"></p>

# SeenSaid

A web platform where radiologists read CT scans from the images alone and record what they see. Their answers are then compared with the labels taken from the radiology reports.

Built at the Saudi Medical AI Lab (SMAIL). Author: Hassan Barmandah. Supervisor: Dr. Mohammed Baharoon.

> **Status:** in progress. The platform runs locally. No real scan has been read yet and there are no results.

## What it does

- **Radiologists** sign in and get one scan at a time. They scroll through the slices and answer each finding on a fixed list: positive, negative or uncertain. For a positive they also give a confidence. They never see the report, the indication or the other radiologist's answers.
- **Two radiologists read every scan**, independently.
- **The study team** sees how much has been read and how long it took: per radiologist, per scan and per finding. The comparisons with the report labels are computed by the analysis module and are not shown in the app.

## The reading screen

The scan is on the left. On the right, each finding is one card. Negative and uncertain move to the next finding by themselves, and a positive does so once it has a confidence. The window buttons (lung, soft tissue, both) and the zoom buttons sit above the findings, or under the scan on a phone. Zoom goes to 10 times: pinch, double click, Ctrl or Command with the wheel, or the buttons. When zoomed, drag to move around. The review card at the end lists everything before you submit. A line above the finding shows how many scans are left.

It works on phones, tablets and computers, on Windows and on a Mac. On a keyboard:

| Key | Does |
|---|---|
| `P` `N` `U` | Positive, negative, uncertain |
| `1` to `5` | Confidence (after a positive) |
| `Enter` or `→` | Next finding |
| `←` | Back |
| `↑` `↓`, `PgUp` `PgDn` | Scroll slices |
| `+` `-` `0` | Zoom in, zoom out, fit |
| `Ctrl Enter` (`⌘ Enter` on a Mac) | Submit the read |

## Built with

Django and Django REST Framework on the backend, React, TypeScript and Tailwind on the frontend. The backend is one project split into modules with hard borders, checked in CI. One of those borders keeps the report side out of reach of the reading screens. See `docs/architecture.md`.

## Repository layout

```
backend/     Django: the platform and the analysis
frontend/    React and Tailwind: the reading and results screens
catalogue/   the findings list
tools/       scan preparation and branding scripts
docs/        architecture, reviewer guide, metric notes, decisions
assets/      logo and banner
data/        dataset notes only. No scans, reports or reads are stored in git
.claude/     skills and rules for working on this repo with Claude Code
```

## Run it locally

You need Python 3.12 with `uv`, and Node 22.

| Command | What it does |
|---|---|
| `make setup` | Installs the backend and frontend and creates the local database |
| `make seed` | Adds synthetic scans, two radiologists and an admin. Development only |
| `make dev` | Starts Django on port 8000 and the frontend on port 5173 |
| `make check` | Runs every check that CI runs |

The seeded accounts are `rad1`, `rad2` and `admin1`. Their password is in `backend/demo/management/commands/seed_demo.py`. Radiologists see the reading cards. The admin sees the activity page and the page that assigns scans.

## Hosting

The repo is ready to run on Railway with synthetic data. Real study data is not hosted yet. See [docs/deploy.md](docs/deploy.md) and [ADR-003](docs/decisions/ADR-003-railway-hosting.md).

## Responsible use

Scans and report labels come from public datasets with their own licences. They are not stored here. Radiologist reads are research data and stay in the app database, not in git. Do not put real patient data in issues or pull requests.

## Contributing

Issues and pull requests are welcome. See `CONTRIBUTING.md`.

## Citation

See `CITATION.cff`.

## License

Code is MIT. See `LICENSE`.
