# /// script
# requires-python = ">=3.12"
# dependencies = ["nibabel", "numpy", "pillow"]
# ///
"""Turn the chosen CT-RATE volumes into slice images and a manifest the backend can load.

Run: uv run tools/import/prepare_ctrate.py
Reads data/external/ (never committed) and writes data/external/slices/ and data/external/manifest.json.

Each output image is one slice, about 4.5 mm thick (3 neighbouring 1.5 mm slices averaged),
with two panels side by side: lung window on the left, soft tissue window on the right.
"""

import csv
import glob
import json
import re
from pathlib import Path

import nibabel as nib
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
EXTERNAL = ROOT / "data" / "external"
PANEL = 512
BLOCK = 3  # 1.5 mm x 3 = 4.5 mm
WINDOWS = {"lung": (-1350, 150), "soft": (-160, 240)}


def finding_id(column: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", column.lower()).strip("_")


def to_panel(slice_hu: np.ndarray, low: float, high: float) -> Image.Image:
    scaled = np.clip((slice_hu - low) / (high - low), 0, 1)
    image = Image.fromarray((np.flipud(np.rot90(scaled)) * 255).astype(np.uint8))
    return image.resize((PANEL, PANEL), Image.LANCZOS)


def write_slices(volume_path: str, out_dir: Path) -> int:
    data = np.asarray(nib.load(volume_path).dataobj).astype(np.float32)
    out_dir.mkdir(parents=True, exist_ok=True)
    count = data.shape[2] // BLOCK
    for n in range(count):
        block = data[:, :, n * BLOCK : (n + 1) * BLOCK].mean(axis=2)
        sheet = Image.new("L", (PANEL * 2, PANEL))
        sheet.paste(to_panel(block, *WINDOWS["lung"]), (0, 0))
        sheet.paste(to_panel(block, *WINDOWS["soft"]), (PANEL, 0))
        sheet.save(out_dir / f"{n:03d}.png", optimize=True)
    return count


def main() -> None:
    picks = json.loads((EXTERNAL / "picks_ctrate.json").read_text())
    reports = {r["VolumeName"]: r for r in csv.DictReader(open(EXTERNAL / "dataset/radiology_text_reports/validation_reports.csv"))}
    labels = {r["VolumeName"]: r for r in csv.DictReader(open(EXTERNAL / "dataset/multi_abnormality_labels/valid_predicted_labels.csv"))}
    scans = []
    for indication, volume in picks:
        source = glob.glob(str(EXTERNAL / f"dataset/valid_fixed/*/*/{volume}"))[0]
        external_id = volume.removesuffix(".nii.gz")
        slice_dir = EXTERNAL / "slices" / external_id
        count = write_slices(source, slice_dir)
        row = labels[volume]
        scans.append(
            {
                "dataset": "ct-rate",
                "external_id": external_id,
                "indication": indication,
                "clinical_information": reports[volume]["ClinicalInformation_EN"].strip(),
                "slice_dir": str(slice_dir),
                "slices": count,
                "labels": {finding_id(k): bool(int(v)) for k, v in row.items() if k != "VolumeName"},
            }
        )
        print(external_id, count, "slices")
    datasets = {"ct-rate": {"name": "CT-RATE (validation split)", "licence": "CC-BY-NC-SA 4.0"}}
    (EXTERNAL / "manifest.json").write_text(json.dumps({"datasets": datasets, "scans": scans}, indent=1))


if __name__ == "__main__":
    main()
