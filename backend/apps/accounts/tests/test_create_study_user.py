from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.accounts.models import User

STRONG = "synthetic-test-password-1"


def run(*typed: str, role: str = "radiologist", username: str = "newrad") -> None:
    with patch("apps.accounts.management.commands.create_study_user.getpass", side_effect=list(typed)):
        call_command("create_study_user", username, "--role", role)


@pytest.mark.django_db
def test_the_account_is_created_with_the_role_given() -> None:
    run(STRONG, STRONG, role="admin", username="newadmin")
    user = User.objects.get(username="newadmin")
    assert user.role == "admin"
    assert user.check_password(STRONG)


@pytest.mark.django_db
def test_passwords_that_differ_create_nothing() -> None:
    with pytest.raises(CommandError):
        run(STRONG, STRONG + "x")
    assert not User.objects.filter(username="newrad").exists()


@pytest.mark.django_db
def test_a_weak_password_is_refused() -> None:
    with pytest.raises(CommandError):
        run("short", "short")
    assert not User.objects.filter(username="newrad").exists()


@pytest.mark.django_db
def test_an_existing_username_is_refused() -> None:
    run(STRONG, STRONG)
    with pytest.raises(CommandError):
        run(STRONG, STRONG)
