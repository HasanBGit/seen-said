# /// script
# requires-python = ">=3.12"
# dependencies = ["huggingface-hub", "nibabel", "numpy", "pillow"]
# ///
"""Download the chosen BIMCV-R scans one by one and turn them into slices and a manifest.

Run: uv run tools/import/prepare_bimcv.py <data/external folder>
Reads single files out of the 21 GB archives, so only the chosen scans are downloaded.
Needs a Hugging Face login that has accepted the BIMCV-R terms. A downloaded volume is deleted after use.
"""

import ast
import csv
import io
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from huggingface_hub import HfFileSystem
from slices import load_nifti, write_manifest, write_slices

REPO = "datasets/cyd0806/BIMCV-R"
TUBES_AND_DEVICES = """central venous catheter|central venous catheter via subclavian vein|central venous catheter via jugular vein
central venous catheter via umbilical vein|reservoir central venous catheter|catheter|pacemaker|dual chamber device
single chamber device|electrical device|endotracheal tube|tracheostomy tube|nsg tube|gastrostomy tube|chest drain tube
nephrostomy tube|ventriculoperitoneal drain tube|double j stent|suture material|metal|sternotomy|artificial heart valve
artificial aortic heart valve|artificial mitral heart valve|endoprosthesis|aortic endoprosthesis|prosthesis
humeral prosthesis|mammary prosthesis|osteosynthesis material|bone cement"""
# Our question -> the labels BIMCV-R was published with. The table is in data/DATASET_CARD.md.
LABELS = {
    "medical_material": TUBES_AND_DEVICES.replace("\n", "|").split("|"),
    "cardiomegaly": ["cardiomegaly"],
    "pericardial_effusion": ["pericardial effusion"],
    "hiatal_hernia": ["hiatal hernia"],
    "lymphadenopathy": ["adenopathy"],
    "emphysema": ["emphysema"],
    "atelectasis": [
        "atelectasis",
        "laminar atelectasis",
        "lobar atelectasis",
        "segmental atelectasis",
        "total atelectasis",
        "round atelectasis",
        "atelectasis basal",
    ],
    "lung_nodule": ["nodule", "multiple nodules"],
    "lung_opacity": ["ground glass pattern", "infiltrates", "alveolar pattern", "increased density"],
    "pulmonary_fibrotic_sequela": ["fibrotic band", "pulmonary fibrosis"],
    "pleural_effusion": ["pleural effusion", "loculated pleural effusion"],
    "consolidation": ["consolidation"],
    "bronchiectasis": ["bronchiectasis"],
}


def published_labels(external: Path) -> dict[str, set[str]]:
    csv.field_size_limit(10**9)
    with zipfile.ZipFile(external / "bimcv-r/meta_1.zip") as z:
        name = next(n for n in z.namelist() if n.endswith("curated_ct_report_path_En.csv") and "__MACOSX" not in n)
        rows = list(csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig")))
    result = {}
    for row in rows:
        groups = [g if isinstance(g, (list, tuple)) else [g] for g in ast.literal_eval(row["Labels"])]
        result[row["path"]] = {str(label).strip().lower() for group in groups for label in group}
    return result


def main() -> None:
    external = Path(sys.argv[1]).resolve()
    picks = json.loads((external / "picks_bimcv_15.json").read_text())
    published = published_labels(external)
    scans = []
    for pick in picks:
        external_id = pick["path"].removesuffix(".nii.gz")
        slice_dir = external / "slices" / external_id
        if not list(slice_dir.glob("*.png")):
            with tempfile.TemporaryDirectory(dir=external) as tmp:
                file = Path(tmp) / "volume.nii.gz"
                with (
                    HfFileSystem().open(f"{REPO}/{pick['archive']}", "rb", block_size=2**24) as remote,
                    zipfile.ZipFile(remote).open(pick["member"]) as source,
                    file.open("wb") as target,
                ):
                    shutil.copyfileobj(source, target, 2**24)
                write_slices(*load_nifti(file), slice_dir)
        found = published[pick["path"]]
        scans.append(
            {
                "dataset": "bimcv-r",
                "external_id": external_id,
                "indication": pick["indication"],
                "clinical_information": pick["clinical_information"],
                "slice_dir": str(slice_dir),
                "slices": len(list(slice_dir.glob("*.png"))),
                "labels": {question: bool(found & set(names)) for question, names in LABELS.items()},
            }
        )
        print(f"{len(scans)}/{len(picks)}: {scans[-1]['slices']} slices", flush=True)
    write_manifest(external / "manifest_bimcv.json", "bimcv-r", "BIMCV-R", "Academic research only", scans)


if __name__ == "__main__":
    main()
