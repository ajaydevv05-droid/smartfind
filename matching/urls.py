
from django.urls import path
from . import views

urlpatterns = [
    path('notifications/', views.my_notifications, name='my_notifications'),
    path(
        'notifications/read/<int:notification_id>/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),
]
