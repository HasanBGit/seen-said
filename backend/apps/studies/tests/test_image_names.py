import pytest
from django.core.files.base import ContentFile

from apps.common.result import Ok
from apps.studies import public as studies
from apps.studies.models import ScanImage

pytestmark = pytest.mark.django_db

SOURCE_SCAN_NAME = "SOURCE-SCAN-NAME-VALID-1234"


def test_stored_image_names_do_not_contain_the_source_scan_name() -> None:
    studies.create_dataset("source-dataset", "Source dataset")
    files = [ContentFile(b"png-bytes", name=f"{SOURCE_SCAN_NAME}-{i}.png") for i in range(2)]

    result = studies.add_scan("source-dataset", SOURCE_SCAN_NAME, files)

    assert isinstance(result, Ok)
    for image in ScanImage.objects.all():
        assert SOURCE_SCAN_NAME not in image.image.name
        assert "source-dataset" not in image.image.name
        assert str(image.scan_id) in image.image.name
        assert image.image.name.endswith(".png")
