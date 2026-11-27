from django.urls import path

from . import views


urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('annee/<int:year>/', views.annual, name='annual'),
]
