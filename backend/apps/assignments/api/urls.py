from django.urls import path

from .views import AssignmentsView

urlpatterns = [path("", AssignmentsView.as_view())]
