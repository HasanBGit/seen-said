import pytest
from django.core.exceptions import ImproperlyConfigured
from django.test import Client

from config.settings.env import database_from_url, required


def test_a_postgres_url_becomes_database_settings() -> None:
    settings = database_from_url("postgresql://reader:p%40ss@db.internal:5432/seen")
    assert settings["NAME"] == "seen"
    assert settings["USER"] == "reader"
    assert settings["PASSWORD"] == "p@ss"
    assert settings["HOST"] == "db.internal"
    assert settings["PORT"] == 5432


@pytest.mark.parametrize("url", ["", "sqlite:///db.sqlite3", "mysql://u:p@h/db"])
def test_any_other_database_url_stops_the_start(url: str) -> None:
    with pytest.raises(ImproperlyConfigured):
        database_from_url(url)


def test_a_missing_variable_stops_the_start(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOME_REQUIRED_SETTING", raising=False)
    with pytest.raises(ImproperlyConfigured):
        required("SOME_REQUIRED_SETTING")


def test_the_health_check_answers_without_a_login() -> None:
    response = Client().get("/healthz/")
    assert response.status_code == 200
    assert response.content == b"ok"
