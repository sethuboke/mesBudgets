from django.urls import path

from . import views


urlpatterns = [
    path('operations/', views.operation_list, name='operation_list'),
    path('operations/nouvelle/', views.operation_create, name='operation_create'),
    path('operations/<int:pk>/modifier/', views.operation_update, name='operation_update'),
    path('operations/<int:pk>/supprimer/', views.operation_delete, name='operation_delete'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:pk>/modifier/', views.category_update, name='category_update'),
    path('categories/<int:pk>/supprimer/', views.category_delete, name='category_delete'),
    path('budgets/', views.budget_list, name='budget_list'),
]
