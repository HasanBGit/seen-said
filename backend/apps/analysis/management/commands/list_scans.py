"""Print every scan with the dataset it came from, and the total per dataset."""

from collections import Counter

from django.core.management.base import BaseCommand

from apps.studies import public as studies


class Command(BaseCommand):
    help = "List every scan with its dataset and source id."

    def handle(self, *args: object, **options: object) -> None:
        sources = studies.list_scan_sources()
        for s in sources:
            self.stdout.write(f"{s.dataset_name:32} {s.external_id:20} {s.slices:4} slices   id {s.scan_id}")
        totals = Counter(s.dataset_name for s in sources)
        self.stdout.write("")
        for name, count in totals.items():
            self.stdout.write(f"{name}: {count}")
        self.stdout.write(f"Total: {len(sources)} scan(s)")
