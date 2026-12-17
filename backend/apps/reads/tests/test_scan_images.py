from uuid import UUID

import pytest
from rest_framework.test import APIClient

from apps.assignments import public as assignments
from apps.studies import public as studies
from conftest import PASSWORD

IMAGE_PATH = "/media/scans/{scan_id}/{name}"


def client_for(username: str | None) -> APIClient:
    client = APIClient()
    if username:
        assert client.login(username=username, password=PASSWORD)
    return client


@pytest.fixture
def assigned(radiologists: list, scan_id: UUID) -> UUID:
    assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[1].id])
    return scan_id


def get_first_slice(client: APIClient, scan_id: UUID):
    """Asks for the first slice at the address the reading screen is given."""
    return client.get(studies.image_urls_for_scan(scan_id)[0])


def test_an_assigned_radiologist_gets_the_slice(assigned: UUID) -> None:
    response = get_first_slice(client_for("rad1"), assigned)
    assert response.status_code == 200
    assert response["Content-Type"] == "image/png"
    assert b"".join(response.streaming_content) == b"synthetic"
    assert response["Cache-Control"] == "private, max-age=3600"


def test_a_radiologist_without_the_assignment_gets_nothing(assigned: UUID) -> None:
    assert get_first_slice(client_for("rad3"), assigned).status_code == 404


def test_an_anonymous_visitor_gets_nothing(assigned: UUID) -> None:
    assert get_first_slice(client_for(None), assigned).status_code in {401, 403}


def test_an_admin_may_open_any_slice(admin_user: object, assigned: UUID) -> None:
    assert get_first_slice(client_for("admin1"), assigned).status_code == 200


def test_an_unknown_slice_is_not_found(assigned: UUID) -> None:
    response = client_for("rad1").get(IMAGE_PATH.format(scan_id=assigned, name="099.png"))
    assert response.status_code == 404


@pytest.mark.parametrize("name", ["..%2F..%2Fdb.sqlite3", "000.png/../../x", "0.png", "000.exe"])
def test_a_name_that_is_not_a_slice_never_reaches_the_disk(assigned: UUID, name: str) -> None:
    assert client_for("rad1").get(f"/media/scans/{assigned}/{name}").status_code == 404
