# Dataset card

This file says what data the study uses, where it lives and what is not decided. No scan, report text or read is in this repository. See [README.md](README.md).

## Sample

Every dataset has its own full set. The 15 scans of the pilot are not divided between datasets.

| Dataset | Scans | Questions per scan | Use | Status |
|---|---|---|---|---|
| CT-RATE (validation split) | 15 | 18 | Study | Prepared, on the owner's computer only |
| BIMCV-R | 15 | 13 | Study | Prepared, on the owner's computer only |
| LIDC-IDRI | 5 | 3 | Reader practice, not in the results | Prepared, on the owner's computer only |

That is 30 study scans and 5 practice scans. Each scan is read by 2 radiologists. The numbers are a proposal until the supervisor agrees.

Source scan ids are not written in this repository, because a reader could use them to find the report. `python manage.py list_scans` prints them from the local database.

## Sources

| Source | Region | What comes from the report | Indication | Licence and access |
|---|---|---|---|---|
| CT-RATE | Chest, Turkey | Full report and 18 labels | Yes, free text | CC BY-NC-SA 4.0, gated |
| CT-RATE-Refined | Labels for CT-RATE | The same 18 labels, corrected | No | CC BY-NC-SA 4.0, open |
| BIMCV-R | Chest, Spain | Report in Spanish and English, 189 labels | For some scans, at the start of the Spanish report | Gated, automatic. The card says MIT and also academic use only. The original BIMCV agreement does not allow sharing copies |
| LIDC-IDRI | Chest, United States | No report. Marks from 4 radiologists, blinded in the first round | No | CC BY 3.0, open |

Merlin is on hold: its files list the findings text but no indication, and it needs an abdomen findings list. RAD-ChestCT is not used, because Duke gives access only on request. ReXGroundingCT is not a separate source, because it uses the same scans as CT-RATE.

## Where the questions come from

A question is a label the dataset was published with. We do not write new ones. The list is `catalogue/findings_v1.yaml`, and `applies_to` says which dataset each question belongs to.

- **CT-RATE:** its 18 labels.
- **LIDC-IDRI:** the 3 marks its radiologists used.
- **BIMCV-R:** 13 of its labels, the ones that match CT-RATE, so both datasets can be compared. The labels come from the original BIMCV COVID-19 data. It has no label for arterial wall calcification, coronary artery wall calcification, mosaic attenuation, peribronchial thickening or interlobular septal thickening that matches well enough.

| Question | Label in BIMCV-R |
|---|---|
| Medical material | Several, such as `central venous catheter`, `pacemaker`, `suture material`, `endotracheal tube` |
| Cardiomegaly | `cardiomegaly` |
| Pericardial effusion | `pericardial effusion` |
| Hiatal hernia | `hiatal hernia` |
| Lymphadenopathy | `adenopathy` |
| Emphysema | `emphysema` |
| Atelectasis | `atelectasis` and its types, such as `laminar atelectasis` |
| Lung nodule | `nodule`, `multiple nodules` |
| Lung opacity | `ground glass pattern`, `infiltrates`, `alveolar pattern`, `increased density` |
| Pulmonary fibrotic sequela | `fibrotic band`, `pulmonary fibrosis` |
| Pleural effusion | `pleural effusion`, `loculated pleural effusion` |
| Consolidation | `consolidation` |
| Bronchiectasis | `bronchiectasis` |

This mapping is ours, made from the label names. A radiologist should check it, first of all medical material, lung opacity and pulmonary fibrotic sequela, which join several labels.

## Where the report answers come from

- **CT-RATE:** the CT-RATE-Refined labels. They replace the first labels, which disagreed with the report text most often for lymphadenopathy.
- **BIMCV-R:** the labels in its full metadata file. A text model made them from the Spanish reports, after training on sentences labelled by radiologists. Its paper gives an F1 of 0.938 on new sentences. They are not checked by hand, so the 15 chosen reports should be read against their labels.
- **Not mentioned or written as absent:** for 250 validation reports, CT-RATE-Refined has two radiologists' answers in four levels: present, uncertain, negated, not mentioned. The 15 CT-RATE scans come from these reports. The platform stores only positive or negative today, so the four levels are not in the database yet.

## How the 15 CT-RATE scans were picked

From the 250 reports above, keep the ones with a usable indication. Leave out scans whose source id was ever public in this repository. Group them by indication type. Take scans from each group in turn, starting with those whose report leaves out the most of the 7 target findings in the literature review. Ties are broken at random with a fixed seed. The script and the picks stay local, because they would reveal the source ids. The pick covers 6 indication types.

This choice favours left-out findings, so the pilot cannot give the rate of left-out findings in CT-RATE.

## How the 15 BIMCV-R scans were picked

The release has 8,069 chest scans. 1,196 of them have a report that starts with an indication, and 866 of those have no COVID-19 label. Many scans in this source were made during the pandemic, so COVID-19 would fill the sample without this filter. From the 866, keep files of a usual size with a known indication type and a report that discusses at least 2 of the 7 target findings. Also drop scans not saved as thin axial slices (3 mm or less), because front-to-back slices would look stretched. That leaves 238. The source calls every file a chest scan, but some are abdomen scans that cut off the upper lungs. Most of those are 440 to 580 mm long, so that length is left out, and the converter refuses any scan whose first or last slice still shows a lot of lung. The next scan in order takes the place. Then pick as for CT-RATE: indication types in turn, reports that leave out more target findings first, ties broken at random with a fixed seed, one scan per patient.

## How the 5 LIDC-IDRI practice scans were picked

Only scans where all 4 LIDC radiologists agreed on all 3 marks, so no rule is needed to join their answers. The 5 cover different combinations of yes and no.

## How a scan is prepared

1. One script per source in `tools/import/` downloads the chosen scans one by one, makes the slices and deletes the volume. Run `uv run tools/import/prepare_ctrate.py <data/external folder>`, and the same for `prepare_bimcv.py` and `prepare_lidc.py`. Slices are about 4.5 mm thick, and each image has two panels: lung window on the left, soft tissue window on the right. All sources are turned to the same position.
2. `python manage.py import_scans <data/external folder>/manifest_ctrate.json` loads the slices and the report labels. Do the same for `manifest_bimcv.json` and `manifest_lidc.json`. Files are named by the internal scan id.
3. The pilot has its own database: set `SQLITE_NAME` and `MEDIA_ROOT` to paths inside `data/external/`, and `CATALOGUE_DIR=../catalogue`. Reads stay refused until the findings list is frozen.

## What the platform stores per scan

| Item | Module | Visible to radiologists |
|---|---|---|
| Slices | `studies` | yes |
| Dataset name and source scan id | `studies` | no. The source id would let a reader look up the report. Files are named by the internal scan id |
| Report labels per finding | `reference` | no |
| Indication | `reference` | no |
| Each radiologist's read | `reads` | their own only |

## Open points

- The number of scans per dataset, for the supervisor to agree.
- Whether each licence allows showing the scans to radiologists on a hosted site. BIMCV-R needs this most, because the original agreement bars sharing copies.
- The importance tag of each question, and the indication map. Both are frozen before reads start.
- Whether to repeat 3 scans per dataset to check each reader against themselves. The literature review plans 3 repeats.
- Whether to store the four levels, which needs a new field.

## Development data

Everything in the development database is synthetic. The images are drawn by `seed_demo`, and the report labels are random.
