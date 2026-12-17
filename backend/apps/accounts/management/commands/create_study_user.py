"""Create an account on any environment, with the password typed at a prompt so it never appears in a shell history."""

from getpass import getpass
from typing import Any

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError, CommandParser

from apps.accounts.models import User
from apps.accounts.services import create_user


class Command(BaseCommand):
    help = "Create an admin or a radiologist. There is no sign-up page, so every account starts here."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("username")
        parser.add_argument("--role", choices=[role.value for role in User.Role], required=True)

    def handle(self, *args: Any, **options: Any) -> None:
        username, role = options["username"], options["role"]
        if User.objects.filter(username=username).exists():
            raise CommandError(f"The user {username} already exists.")
        password = getpass("Password: ")
        if password != getpass("Password again: "):
            raise CommandError("The two passwords differ.")
        try:
            validate_password(password)
        except ValidationError as error:
            raise CommandError(" ".join(error.messages)) from error
        create_user(username, password, role)
        self.stdout.write(f"Created {role} {username}.")
