from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView

from apps.reads.api.views import ScanImageView

from .frontend import frontend, health

urlpatterns = [
    path("healthz/", health),
    path("django-admin/", admin.site.urls),
    path("api/auth/", include("apps.accounts.api.urls")),
    path("api/reader/", include("apps.reads.api.urls")),
    path("api/assignments/", include("apps.assignments.api.urls")),
    path("api/analysis/", include("apps.analysis.api.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # Scans are never a static route. Only a signed-in user who may read the scan gets a slice.
    path("media/scans/<uuid:scan_id>/<str:filename>", ScanImageView.as_view()),
]
if settings.SERVE_FRONTEND:
    urlpatterns.append(re_path(r"^(?!api/|django-admin/|media/|static/|healthz/).*$", frontend))
