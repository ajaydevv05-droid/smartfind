
from django.urls import path
from . import views

urlpatterns = [
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('admin-dashboard/users/', views.user_management, name='user_management'),
    path(
        'admin-dashboard/users/toggle/<int:user_id>/',
        views.toggle_user_status,
        name='toggle_user_status'
    ),
]
