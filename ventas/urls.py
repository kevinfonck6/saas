from django.urls import path
from . import views

urlpatterns = [
    path('', views.VentaListView.as_view(), name='venta-list'),
    path('<int:pk>/', views.VentaDetailView.as_view(), name='venta-detail'),
    path('<int:pk>/accion/', views.VentaDetailView.as_view(), name='venta-accion'),
]