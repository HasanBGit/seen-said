# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "pillow", "pydicom"]
# ///
"""Download the chosen LIDC-IDRI practice scans one by one and turn them into slices and a manifest.

Run: uv run tools/import/prepare_lidc.py <data/external folder>
The picks are scans where all 4 LIDC radiologists agreed, so no rule is needed to join their answers.
"""

import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pydicom
from slices import write_manifest, write_slices

IMAGES = "https://services.cancerimagingarchive.net/nbia-api/services/v1/getImage?SeriesInstanceUID="


def load_series(series_uid: str) -> tuple[np.ndarray, float]:
    with urllib.request.urlopen(IMAGES + series_uid, timeout=300) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    files = [pydicom.dcmread(io.BytesIO(archive.read(n))) for n in archive.namelist() if n.endswith(".dcm")]
    by_height = {round(float(f.ImagePositionPatient[2]), 3): f for f in files}
    heights = sorted(by_height)
    gaps = np.diff(heights)
    if gaps.max() > 1.5 * np.median(gaps):
        raise ValueError("Slices are missing from this scan.")
    if any([round(float(v)) for v in f.ImageOrientationPatient] != [1, 0, 0, 0, 1, 0] for f in files):
        raise ValueError("The scan is not in the usual axial position.")
    ordered = [by_height[h] for h in heights]
    volume = [f.pixel_array.T * float(f.RescaleSlope) + float(f.RescaleIntercept) for f in ordered]
    return np.stack(volume, axis=2).astype(np.float32), float(np.median(gaps))


def main() -> None:
    external = Path(sys.argv[1]).resolve()
    picks = json.loads((external / "picks_lidc_5.json").read_text())
    scans = []
    for pick in picks:
        slice_dir = external / "slices" / pick["patient"]
        if not list(slice_dir.glob("*.png")):
            write_slices(*load_series(pick["series"]), slice_dir)
        scans.append(
            {
                "dataset": "lidc-idri",
                "external_id": pick["patient"],
                "indication": "not_given",
                "clinical_information": "",
                "slice_dir": str(slice_dir),
                "slices": len(list(slice_dir.glob("*.png"))),
                "labels": pick["labels"],
            }
        )
        print(f"{len(scans)}/{len(picks)}: {scans[-1]['slices']} slices", flush=True)
    write_manifest(external / "manifest_lidc.json", "lidc-idri", "LIDC-IDRI (practice)", "CC BY 3.0", scans)


if __name__ == "__main__":
    main()
