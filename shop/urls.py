from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='index'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('tables/', views.table_list, name='table_list'),
    path('table/<str:table_name>/', views.table_data, name='table_data'),
    path('table/<str:table_name>/add/', views.add_record, name='add_record'),
    path('table/<str:table_name>/edit/<int:record_id>/', views.edit_record, name='edit_record'),
    path('table/<str:table_name>/delete/<int:record_id>/', views.delete_record, name='delete_record'),
]
