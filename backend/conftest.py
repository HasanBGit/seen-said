"""Shared test fixtures. Everything here is synthetic."""

from collections.abc import Callable
from uuid import UUID

import pytest
from django.core.files.base import ContentFile

from apps.accounts import public as accounts
from apps.catalogue import public as catalogue
from apps.common.result import Ok
from apps.studies import public as studies

PASSWORD = "synthetic-test-password-1"


@pytest.fixture(autouse=True)
def _fresh_catalogue() -> None:
    catalogue.clear_cache()
    yield  # type: ignore[misc]
    catalogue.clear_cache()


@pytest.fixture
def radiologists(db: None) -> list:
    return [accounts.create_user(f"rad{i}", PASSWORD, accounts.ROLE_RADIOLOGIST) for i in (1, 2, 3)]


@pytest.fixture
def admin_user(db: None):
    return accounts.create_user("admin1", PASSWORD, accounts.ROLE_ADMIN)


@pytest.fixture
def make_scan(db: None) -> Callable[[str], UUID]:
    studies.create_dataset("demo", "Synthetic demo set")

    def make(external_id: str = "S1") -> UUID:
        result = studies.add_scan("demo", external_id, [ContentFile(b"synthetic", name=f"{external_id}.png")])
        assert isinstance(result, Ok)
        return result.value

    return make


@pytest.fixture
def scan_id(make_scan: Callable[[str], UUID]) -> UUID:
    return make_scan("S1")
