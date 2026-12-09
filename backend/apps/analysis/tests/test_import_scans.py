import json
from io import StringIO
from pathlib import Path

import pytest
from django.core.management import call_command
from PIL import Image

from apps.catalogue import public as catalogue
from apps.reference import public as reference
from apps.studies import public as studies

pytestmark = pytest.mark.django_db


def write_manifest(tmp_path: Path, labels: dict[str, bool]) -> Path:
    slice_dir = tmp_path / "slices" / "SRC-1"
    slice_dir.mkdir(parents=True)
    for n in range(2):
        Image.new("L", (8, 8), 100 + n).save(slice_dir / f"{n:03d}.png")
    manifest = {
        "datasets": {"demo": {"name": "Synthetic demo set", "licence": "synthetic"}},
        "scans": [
            {
                "dataset": "demo",
                "external_id": "SRC-1",
                "indication": "dyspnea",
                "slice_dir": str(slice_dir),
                "slices": 2,
                "labels": labels,
            }
        ],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    return path


def demo_labels() -> dict[str, bool]:
    return {f.id: i % 2 == 0 for i, f in enumerate(catalogue.findings_for_dataset("demo"))}


def test_import_stores_scan_slices_and_report_labels(tmp_path: Path) -> None:
    labels = demo_labels()
    call_command("import_scans", str(write_manifest(tmp_path, labels)), stdout=StringIO())

    (scan,) = studies.list_scan_sources()
    assert scan.dataset_slug == "demo"
    assert scan.external_id == "SRC-1"
    assert scan.slices == 2
    assert dict(reference.report_labels(scan.scan_id)) == labels
    assert reference.indication_for_scan(scan.scan_id) == "dyspnea"


def test_import_twice_does_not_duplicate(tmp_path: Path) -> None:
    manifest = write_manifest(tmp_path, demo_labels())
    call_command("import_scans", str(manifest), stdout=StringIO())
    out = StringIO()
    call_command("import_scans", str(manifest), stdout=out)

    assert len(studies.list_scan_sources()) == 1
    assert "already" in out.getvalue().lower()


def test_list_scans_names_the_dataset_of_every_scan(tmp_path: Path) -> None:
    call_command("import_scans", str(write_manifest(tmp_path, demo_labels())), stdout=StringIO())
    out = StringIO()
    call_command("list_scans", stdout=out)

    text = out.getvalue()
    assert "Synthetic demo set" in text
    assert "SRC-1" in text
    assert "1 scan" in text
