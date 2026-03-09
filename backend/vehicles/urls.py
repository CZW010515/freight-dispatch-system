from django.urls import path
from . import views

urlpatterns = [
    path('', views.VehicleListView.as_view(), name='vehicle-list'),
    path('my/', views.DriverVehicleListView.as_view(), name='driver-vehicle-list'),
    path('<int:pk>/', views.VehicleDetailView.as_view(), name='vehicle-detail'),
]
