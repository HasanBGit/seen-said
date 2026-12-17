"""Plain views that are not part of the API: the health check and the React app."""

from django.conf import settings
from django.http import FileResponse, HttpRequest, HttpResponse


def health(request: HttpRequest) -> HttpResponse:
    """For the host's health check. It says nothing about the data."""
    return HttpResponse("ok", content_type="text/plain")


def frontend(request: HttpRequest) -> FileResponse:
    """Every page of the React app is the same HTML file. The browser router picks the screen."""
    response = FileResponse(open(settings.FRONTEND_DIST / "index.html", "rb"), content_type="text/html")
    response["Cache-Control"] = "no-cache"
    return response
