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
| CT-RATE (validation split) | in use | Gated. Terms to be checked before hosting images |
| CT-RATE-Refined | in use | Corrected labels for the CT-RATE scans |
| BIMCV-R | access granted | Second hospital source. Reports in Spanish and English |
| LIDC-IDRI | ready to download | Reader practice only |

Numbers, questions and sources are in [DATASET_CARD.md](DATASET_CARD.md).

## Development data

`python manage.py seed_demo` creates synthetic scans, labels, two radiologists and an admin. Synthetic images are generated, never copied from a real scan.
