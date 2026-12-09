"""Load scans, their slices and their report labels from a manifest written by tools/import/.

Run: python manage.py import_scans ../data/external/manifest.json
Real scans never go in git. The manifest, the slices and the database all stay local.
"""

import json
from pathlib import Path
from typing import Any

from django.core.files.base import ContentFile, File
from django.core.management.base import BaseCommand, CommandError, CommandParser

from apps.common.result import Err, Ok
from apps.reference import public as reference
from apps.studies import public as studies


class Command(BaseCommand):
    help = "Import scans, slices and report labels from a manifest.json."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("manifest", type=Path)

    def handle(self, *args: object, **options: object) -> None:
        manifest_path = options["manifest"]
        assert isinstance(manifest_path, Path)
        if not manifest_path.is_file():
            raise CommandError(f"No manifest at {manifest_path}.")
        manifest = json.loads(manifest_path.read_text())
        for slug, info in manifest["datasets"].items():
            studies.create_dataset(slug, info["name"], info.get("licence", ""))

        added = skipped = 0
        for entry in manifest["scans"]:
            slice_files = sorted(Path(entry["slice_dir"]).glob("*.png"))
            if not slice_files:
                raise CommandError(f"No slices in {entry['slice_dir']}.")
            images: list[File[Any]] = [ContentFile(f.read_bytes(), name=f.name) for f in slice_files]
            result = studies.add_scan(entry["dataset"], entry["external_id"], images)
            if isinstance(result, Err):
                self.stdout.write(f"{entry['external_id']}: skipped, already imported ({result.message})")
                skipped += 1
                continue
            assert isinstance(result, Ok)
            stored = reference.import_reference(result.value, entry["indication"], entry["labels"])
            if isinstance(stored, Err):
                raise CommandError(f"{entry['external_id']}: {stored.message}")
            self.stdout.write(f"{entry['external_id']}: {len(images)} slices, {stored.value} report labels")
            added += 1
        self.stdout.write(self.style.SUCCESS(f"Imported {added} scan(s), skipped {skipped}."))
