"""Shared by the prepare scripts: turn one CT volume into the slice images the platform shows.

Each image is one slice, about 4.5 mm thick (thinner neighbours averaged), with two panels side by
side: lung window on the left, soft tissue window on the right. Order is from the feet to the head.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PANEL = 512
SLICE_MM = 4.5
WINDOWS = {"lung": (-1350, 150), "soft": (-160, 240)}


def to_panel(slice_hu: np.ndarray, low: float, high: float) -> Image.Image:
    """slice_hu is indexed [towards the patient's left, towards the back]."""
    scaled = np.clip((slice_hu - low) / (high - low), 0, 1)
    image = Image.fromarray((scaled.T * 255).astype(np.uint8))
    if image.width != image.height:
        side = max(image.size)
        square = Image.new("L", (side, side))
        square.paste(image, ((side - image.width) // 2, (side - image.height) // 2))
        image = square
    return image.resize((PANEL, PANEL), Image.LANCZOS)


def cuts_off_the_lungs(end_hu: np.ndarray) -> bool:
    """True when the first or last slice still shows a lot of lung, as in an abdomen or a neck scan."""
    body = Image.fromarray(((end_hu > -300) * 255).astype(np.uint8)).resize((256, 256), Image.NEAREST)
    padded = Image.new("L", (258, 258))
    padded.paste(body, (1, 1))
    ImageDraw.floodfill(padded, (0, 0), 128)  # everything outside the body
    enclosed = np.asarray(padded)[1:-1, 1:-1] == 0
    if enclosed.sum() < 0.15 * np.asarray(body).astype(bool).sum():
        return False
    values = np.asarray(Image.fromarray(end_hu.astype(np.float32)).resize((256, 256)))
    return bool(np.median(values[enclosed]) > -900)  # plain air, such as under a blanket, is close to -1000


def write_slices(volume: np.ndarray, spacing_mm: float, out_dir: Path) -> int:
    """volume is in HU, indexed [left, back, head]. Returns the number of images."""
    if volume.min() > -500 or volume.max() < 200:
        raise ValueError("The values do not look like Hounsfield units.")
    block = max(1, round(SLICE_MM / spacing_mm))
    count = volume.shape[2] // block
    if not 40 <= count <= 200:
        raise ValueError(f"{count} slices of {block * spacing_mm:.1f} mm is not a usual chest scan.")
    for end in (0, count - 1):
        if cuts_off_the_lungs(volume[:, :, end * block : (end + 1) * block].astype(np.float32).mean(axis=2)):
            raise ValueError("The scan cuts off part of the lungs.")
    out_dir.mkdir(parents=True, exist_ok=True)
    for n in range(count):
        mean = volume[:, :, n * block : (n + 1) * block].astype(np.float32).mean(axis=2)
        sheet = Image.new("L", (PANEL * 2, PANEL))
        sheet.paste(to_panel(mean, *WINDOWS["lung"]), (0, 0))
        sheet.paste(to_panel(mean, *WINDOWS["soft"]), (PANEL, 0))
        sheet.save(out_dir / f"{n:03d}.png", optimize=True)
    return count


def load_nifti(path: Path) -> tuple[np.ndarray, float]:
    """The volume in the order write_slices wants, and the distance between slices in mm."""
    import nibabel as nib

    image = nib.load(path)
    if nib.aff2axcodes(image.affine)[2] not in "IS":
        raise ValueError("The scan was not saved as axial slices.")
    wanted = nib.orientations.axcodes2ornt(("L", "P", "S"))
    image = image.as_reoriented(nib.orientations.ornt_transform(nib.io_orientation(image.affine), wanted))
    across, down, between = (float(v) for v in image.header.get_zooms()[:3])
    if abs(across - down) > 0.01 * across:
        raise ValueError("The pixels are not square, so the images would look stretched.")
    return np.asarray(image.dataobj, dtype=np.float32), between


def write_manifest(path: Path, slug: str, name: str, licence: str, scans: list[dict]) -> None:
    datasets = {slug: {"name": name, "licence": licence}}
    path.write_text(json.dumps({"datasets": datasets, "scans": scans}, indent=1, ensure_ascii=False))
