from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('upload/', views.upload_contacts, name='upload_contacts'),
    path('add-category/', views.add_category, name='add_category'),
    path('search/', views.search_contacts, name='search_contacts'),
    path('view/', views.view_by_category, name='view_by_category'),
    path('download/<int:contact_id>/', views.download_contact, name='download_contact'),
    path('export-category/<int:category_id>/', views.export_category, name='export_category'),
    path('export-filtered/', views.export_filtered_results, name='export_filtered_results'),
    path('delete-category/<int:category_id>/', views.delete_category, name='delete_category'),
    path('delete-contact/<int:contact_id>/', views.delete_contact, name='delete_contact'),
    path('users/', views.user_list, name='user_list'),
    path('users/add/', views.user_add, name='user_add'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:user_id>/delete/', views.user_delete, name='user_delete'),
]