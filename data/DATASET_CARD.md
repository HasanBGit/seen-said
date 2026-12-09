# Dataset card

This file says what data the study uses, where it lives and what is not decided. No scan, report text or read is in this repository. See [README.md](README.md).

## Sample

15 scans in total, each read by 2 radiologists. A scan is a stack of slices. The radiologist scrolls the whole stack.

## Sources

| Source | Region | Reports | Licence and access | Status |
|---|---|---|---|---|
| CT-RATE (validation split) | Chest | Yes | CC-BY-NC-SA, academic use, gated | Chosen |
| Merlin | Abdomen and pelvis | Yes | Not found. Downloads are on a Stanford AIMI page | Proposed. Licence unchecked |
| RAD-ChestCT | Chest | Not checked | Not checked | Candidate. Unverified |
| ReXGroundingCT | Chest | Reuses CT-RATE reports | CC BY-NC-SA 4.0 | Not a separate source. Same scans as CT-RATE |

## Proposed split (open, needs the supervisor)

| Source | Scans |
|---|---|
| CT-RATE | 6 |
| Merlin | 6 |
| RAD-ChestCT | 3 |

If RAD-ChestCT fails the check, its 3 scans move to CT-RATE or Merlin. Scans from CT-RATE may be picked from the ReXGroundingCT subset, so masks exist for later work, but they still count as CT-RATE. Each scan needs a real indication, and the 15 should cover at least 3 different indications.

## The 15 scans, and where each comes from

`python manage.py list_scans` prints this from the database, with the dataset of every scan. Radiologists never see the dataset name or the source scan id.

| # | Dataset | Source scan | Indication type | Status |
|---|---|---|---|---|
| 1 | CT-RATE | valid_911_a_1 | dyspnea | loaded |
| 2 | CT-RATE | valid_978_a_1 | cough | loaded |
| 3 | CT-RATE | valid_958_a_1 | fever or infection | loaded |
| 4 | CT-RATE | valid_880_a_1 | cancer | loaded |
| 5 | CT-RATE | valid_728_a_1 | pain | loaded |
| 6 | CT-RATE | valid_1096_a_1 | follow-up | loaded |
| 7 to 12 | Merlin | not picked | | waiting for access |
| 13 to 15 | RAD-ChestCT | not picked | | waiting for access and licence check |

The indication type is a keyword match on the clinical information text. It is not the final indication map.

## How a scan is prepared

1. `uv run tools/import/prepare_ctrate.py` turns each volume into slices about 4.5 mm thick (about 80 per scan). Each image has two panels: lung window on the left, soft tissue window on the right.
2. `python manage.py import_scans data/external/manifest.json` loads the slices and the report labels. Files are named by the internal scan id.
3. Real scans use their own database: set `SQLITE_NAME=real.sqlite3` and `CATALOGUE_DIR=../catalogue`. Reads stay refused until the findings list is frozen.

## What the platform stores per scan

| Item | Module | Visible to radiologists |
|---|---|---|
| Slices | `studies` | yes |
| Dataset name and source scan id | `studies` | no. The source id would let a reader look up the report. Files are named by the internal scan id |
| Report labels per finding | `reference` | no |
| Indication | `reference` | no |
| Each radiologist's read | `reads` | their own only |

## Open points

- The split above, and whether Merlin and RAD-ChestCT are in.
- The Merlin and RAD-ChestCT licences, and whether either allows showing images to radiologists on a hosted site.
- A findings list and importance tags per body region. The chest list does not cover the abdomen.
- Who labels each finding important or non-important, and who writes the indication map. Both are frozen before reads start.
- How the 15 scans are picked, so omissions can show up (prefer scans whose report labels are negative for the findings being tested).

## Development data

Everything in the development database is synthetic. The images are drawn by `seed_demo`, and the report labels are random.
