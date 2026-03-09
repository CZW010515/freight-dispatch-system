from django.urls import path
from . import views

urlpatterns = [
    path('assign/', views.AssignOrderView.as_view(), name='assign-order'),
    path('route/', views.RoutePlanView.as_view(), name='route-plan'),
    path('routes/', views.RouteListView.as_view(), name='route-list'),
    path('route/<int:pk>/', views.RouteDetailView.as_view(), name='route-detail'),
    path('records/', views.DispatchRecordListView.as_view(), name='dispatch-records'),
]
