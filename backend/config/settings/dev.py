import os
from pathlib import Path

os.environ.setdefault("DJANGO_SECRET_KEY", "dev-only-not-a-secret")

from .base import *  # noqa: E402,F403
from .base import BASE_DIR  # noqa: E402

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
# The Vite dev server on port 5173 is a different origin from Django on 8000.
CSRF_TRUSTED_ORIGINS = ["http://127.0.0.1:5173", "http://localhost:5173"]
INSTALLED_APPS = [*INSTALLED_APPS, "demo"]  # noqa: F405
# Demo findings list with synthetic tags, so reading works before the real list is frozen.
CATALOGUE_DIR = Path(os.environ.get("CATALOGUE_DIR", BASE_DIR / "demo_catalogue"))
