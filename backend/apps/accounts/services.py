from .models import User


def create_user(username: str, password: str, role: str) -> User:
    """Create an invite-only account. There is no sign-up page."""
    return User.objects.create_user(username=username, password=password, role=role)
