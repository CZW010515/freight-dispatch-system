from django.urls import path
from . import views

urlpatterns = [
    path('', views.OrderListView.as_view(), name='order-list'),
    path('my/', views.DriverOrderListView.as_view(), name='driver-order-list'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
]
