from django.urls import path

from . import views

urlpatterns = [
    path("summary/", views.SecuritySummaryView.as_view(), name="security-summary"),
    path("events/", views.SecurityRecentEventsView.as_view(), name="security-events"),
]

