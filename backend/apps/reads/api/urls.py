from django.urls import path

from .views import NextScanView, SubmitReadView

urlpatterns = [
    path("next/", NextScanView.as_view()),
    path("reads/", SubmitReadView.as_view()),
]
