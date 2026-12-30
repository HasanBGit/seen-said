# /// script
# requires-python = ">=3.12"
# dependencies = ["huggingface-hub", "nibabel", "numpy", "pillow"]
# ///
"""Download the chosen CT-RATE scans one by one and turn them into slices and a manifest.

Run: uv run tools/import/prepare_ctrate.py <data/external folder>
Report labels come from CT-RATE-Refined, the corrected version of the CT-RATE labels (same columns).
Needs a Hugging Face login that has accepted the CT-RATE terms. A downloaded volume is deleted after use.
"""

import csv
import json
import re
import sys
import tempfile
from pathlib import Path

from huggingface_hub import hf_hub_download
from slices import load_nifti, write_manifest, write_slices


def finding_id(column: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", column.lower()).strip("_")


def rows_by_volume(path: Path) -> dict[str, dict[str, str]]:
    with path.open() as f:
        return {r["VolumeName"]: r for r in csv.DictReader(f)}


def main() -> None:
    external = Path(sys.argv[1]).resolve()
    picks = json.loads((external / "picks_ctrate_15.json").read_text())
    reports = rows_by_volume(external / "dataset/radiology_text_reports/validation_reports.csv")
    labels = rows_by_volume(external / "ct-rate-refined/valid_predicted_labels.csv")
    scans = []
    for indication, volume in picks:
        external_id = volume.removesuffix(".nii.gz")
        slice_dir = external / "slices" / external_id
        if not list(slice_dir.glob("*.png")):
            patient, series = external_id.rsplit("_", 2)[0], external_id.rsplit("_", 1)[0]
            with tempfile.TemporaryDirectory(dir=external) as tmp:
                name = f"dataset/valid_fixed/{patient}/{series}/{volume}"
                file = hf_hub_download("ibrahimhamamci/CT-RATE", name, repo_type="dataset", local_dir=tmp)
                write_slices(*load_nifti(Path(file)), slice_dir)
        scans.append(
            {
                "dataset": "ct-rate",
                "external_id": external_id,
                "indication": indication,
                "clinical_information": reports[volume]["ClinicalInformation_EN"].strip(),
                "slice_dir": str(slice_dir),
                "slices": len(list(slice_dir.glob("*.png"))),
                "labels": {finding_id(k): bool(int(float(v))) for k, v in labels[volume].items() if k != "VolumeName"},
            }
        )
        print(f"{len(scans)}/{len(picks)}: {scans[-1]['slices']} slices", flush=True)
    write_manifest(external / "manifest_ctrate.json", "ct-rate", "CT-RATE (validation split)", "CC-BY-NC-SA 4.0", scans)


if __name__ == "__main__":
    main()
