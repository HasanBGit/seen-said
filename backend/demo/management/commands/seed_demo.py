"""Create synthetic demo data: two radiologists, an admin, three fake scans with report labels.

Development only. The images are drawn here (ellipses and noise), never copied from a real scan.
Run: python manage.py seed_demo
"""

import io
import random

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFilter

from apps.accounts import public as accounts
from apps.accounts.models import User
from apps.assignments import public as assignments
from apps.catalogue import public as catalogue
from apps.common.result import Ok
from apps.reference import public as reference
from apps.studies import public as studies

PASSWORD = "demo-password-12345"
SLICES = 16
SIZE = 384


def synthetic_slice(rng: random.Random, index: int) -> bytes:
    """A grey chest-like slice: body, two dark lungs, a few bright blobs. Different on every index."""
    img = Image.new("L", (SIZE, SIZE), 8)
    d = ImageDraw.Draw(img)
    d.ellipse([40, 70, 344, 330], fill=95)
    squeeze = abs(index - SLICES / 2) * 3
    d.ellipse([70 + squeeze, 110, 185, 300 - squeeze], fill=22)
    d.ellipse([200, 110, 314 - squeeze, 300 - squeeze], fill=22)
    d.ellipse([165, 170, 225, 235], fill=130)
    for _ in range(5):
        x, y, r = rng.randint(80, 300), rng.randint(130, 280), rng.randint(3, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rng.randint(60, 150))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    noisy = Image.effect_noise((SIZE, SIZE), 14)
    img = Image.blend(img, noisy, 0.12)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


class Command(BaseCommand):
    help = "Create synthetic demo users, scans and report labels (development only)."

    def handle(self, *args: object, **options: object) -> None:
        rng = random.Random(7)
        users = {}
        accounts_to_make = (
            ("rad1", accounts.ROLE_RADIOLOGIST),
            ("rad2", accounts.ROLE_RADIOLOGIST),
            ("admin1", accounts.ROLE_ADMIN),
        )
        for name, role in accounts_to_make:
            user = User.objects.filter(username=name).first() or accounts.create_user(name, PASSWORD, role)
            users[name] = user

        studies.create_dataset("demo", "Synthetic demo set", "synthetic, no licence")
        findings = catalogue.findings_for_dataset("demo")
        indications = ["dyspnea", "nodule_followup", "dyspnea"]
        created = 0
        for n, indication in enumerate(indications, start=1):
            external_id = f"DEMO-{n:03d}"
            images = [ContentFile(synthetic_slice(rng, i), name=f"{external_id}-{i:02d}.png") for i in range(SLICES)]
            result = studies.add_scan("demo", external_id, images)
            if not isinstance(result, Ok):
                continue
            scan_id = result.value
            reference.import_reference(scan_id, indication, {f.id: rng.random() < 0.3 for f in findings})
            assignments.assign_scan(scan_id, [users["rad1"].id, users["rad2"].id])
            created += 1
        message = f"Seeded {created} new scan(s). Users rad1, rad2, admin1. Password: {PASSWORD}"
        self.stdout.write(self.style.SUCCESS(message))
