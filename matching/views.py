
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from .models import MatchNotification


@login_required
def my_notifications(request):
    notifications = MatchNotification.objects.filter(
        user=request.user
    ).select_related(
        'lost_item',
        'found_item',
        'found_item__reported_by'
    ).order_by('-created_at')

    return render(request, 'matching/notifications.html', {
        'notifications': notifications
    })


@login_required
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        MatchNotification,
        id=notification_id,
        user=request.user
    )

    if request.method == 'POST':
        notification.is_read = True
        notification.save(update_fields=['is_read'])

    return redirect('my_notifications')
