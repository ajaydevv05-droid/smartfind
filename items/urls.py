
from django.urls import path
from . import views

urlpatterns = [
    # Report Lost and Found
    path('report-lost/', views.report_lost, name='report_lost'),
    path('report-found/', views.report_found, name='report_found'),

    # Browse items
    path('all/', views.item_list, name='item_list'),

    # Item details
    path('detail/<int:id>/', views.item_detail, name='item_detail'),

    # College Admin - Item Management
    path('admin-items/', views.admin_item_management, name='admin_item_management'),
    path('admin-items/edit/<int:item_id>/', views.admin_edit_item, name='admin_edit_item'),
    path('admin-items/delete/<int:item_id>/', views.admin_delete_item, name='admin_delete_item'),
]
