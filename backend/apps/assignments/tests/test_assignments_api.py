from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from rest_framework.test import APIClient

from apps.assignments import public as assignments
from conftest import PASSWORD

URL = "/api/assignments/"


@pytest.fixture
def admin(admin_user) -> APIClient:
    client = APIClient()
    assert client.login(username="admin1", password=PASSWORD)
    return client


def test_the_admin_assigns_scans_and_gets_the_new_state(
    admin: APIClient, radiologists: list, make_scan: Callable[[str], UUID]
) -> None:
    first, second = make_scan("SOURCE-NAME-1"), make_scan("SOURCE-NAME-2")
    ids = [radiologists[0].id, radiologists[1].id]
    response = admin.post(URL, {"scan_ids": [str(first)], "reader_ids": ids}, format="json")
    assert response.status_code == 200
    assignments.mark_done(ids[0], first)

    body = admin.get(URL).json()
    assert [(r["name"], r["assigned"]) for r in body["radiologists"]] == [("rad1", 1), ("rad2", 1), ("rad3", 0)]
    scans = {s["scan_id"]: s for s in body["scans"]}
    assert scans[str(first)] == {
        "scan_id": str(first),
        "dataset": "Synthetic demo set",
        "slices": 1,
        "readers": [{"name": "rad1", "done": True}, {"name": "rad2", "done": False}],
    }
    assert scans[str(second)]["readers"] == []
    assert "SOURCE-NAME" not in str(body)


def test_a_taken_scan_is_a_conflict(admin: APIClient, radiologists: list, scan_id: UUID) -> None:
    body = {"scan_ids": [str(scan_id)], "reader_ids": [radiologists[0].id, radiologists[1].id]}
    assert admin.post(URL, body, format="json").status_code == 200
    assert admin.post(URL, body, format="json").status_code == 409


def test_an_unknown_scan_and_an_empty_list_are_refused(admin: APIClient, radiologists: list) -> None:
    ids = [radiologists[0].id, radiologists[1].id]
    assert admin.post(URL, {"scan_ids": [str(uuid4())], "reader_ids": ids}, format="json").status_code == 404
    assert admin.post(URL, {"scan_ids": [], "reader_ids": ids}, format="json").status_code == 400


def test_only_an_admin_reaches_the_assignments(radiologists: list, scan_id: UUID) -> None:
    body = {"scan_ids": [str(scan_id)], "reader_ids": [radiologists[0].id, radiologists[1].id]}
    radiologist, visitor = APIClient(), APIClient()
    assert radiologist.login(username="rad1", password=PASSWORD)
    for client in (radiologist, visitor):
        assert client.get(URL).status_code in (401, 403)
        assert client.post(URL, body, format="json").status_code in (401, 403)
    assert assignments.reader_ids_for_scan(scan_id) == []
