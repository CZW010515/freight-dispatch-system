from django.urls import path
from . import views

urlpatterns = [
    path('report/', views.LocationReportView.as_view(), name='location-report'),
    path('latest/', views.LocationLatestView.as_view(), name='location-latest'),
    path('recent/', views.LocationRecentView.as_view(), name='location-recent'),
    path('vehicle/<int:vehicle_id>/', views.LocationHistoryView.as_view(), name='location-history'),
]
