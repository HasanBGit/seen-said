# Data

No scans, report text or radiologist reads are stored in git.

| Kind | Where it lives |
|---|---|
| Scan images (key slices) | App media folder, set by `MEDIA_ROOT`, outside git. Files are named by the scan's internal id and the slice number, never by the source's scan name |
| Report labels per scan and finding | App database, module `reference`. Admin only |
| Radiologist reads | App database, module `reads`. Append only |
| Findings list and indication map | `catalogue/` in git (no patient data) |

## Datasets

Each dataset has its own licence. Check the terms before a scan is shown to anyone outside the project.

| Dataset | Status | Note |
|---|---|---|
| CT-RATE (validation split) | first dataset | Gated. Terms to be checked before hosting images |
| Second dataset | not chosen | Needs the supervisor's choice. ReXGroundingCT is built from CT-RATE scans, so it is not independent of CT-RATE |

## Development data

`python manage.py seed_demo` creates synthetic scans, labels, two radiologists and an admin. Synthetic images are generated, never copied from a real scan.
