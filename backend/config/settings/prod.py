"""Production. Everything that differs from the base comes from the environment, and a missing value stops the start."""

from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import ALLOWED_HOSTS, FRONTEND_DIST, MIDDLEWARE, REPO_ROOT
from .env import database_from_url, required

if not ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS must be set in production")
DATABASES = {"default": database_from_url(required("DATABASE_URL"))}
MEDIA_ROOT = Path(required("MEDIA_ROOT"))  # a persistent volume, outside the image

# One container serves the API, the admin and the built React app. Same origin, so cookies and CSRF need no setup.
SERVE_FRONTEND = True
STATIC_ROOT = REPO_ROOT / "backend" / "staticfiles"
MIDDLEWARE = [MIDDLEWARE[0], "whitenoise.middleware.WhiteNoiseMiddleware", *MIDDLEWARE[1:]]
WHITENOISE_ROOT = FRONTEND_DIST
WHITENOISE_INDEX_FILE = True

SECURE_SSL_REDIRECT = True
SECURE_REDIRECT_EXEMPT = [r"^healthz/$"]
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_AGE = 12 * 60 * 60  # a radiologist signs in again after twelve hours
