
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q
from django.views.decorators.http import require_POST

from items.models import Item
from matching.models import MatchNotification

User = get_user_model()


@login_required
def student_dashboard(request):
    if request.user.role != 'student':
        return redirect('home')

    my_items = Item.objects.filter(
        reported_by=request.user
    ).order_by('-created_at')

    unread_notifications = MatchNotification.objects.filter(
        user=request.user,
        is_read=False
    ).count()

    context = {
        'my_items': my_items,
        'total_reports': my_items.count(),
        'lost_count': my_items.filter(item_type='lost').count(),
        'found_count': my_items.filter(item_type='found').count(),
        'unread_notifications': unread_notifications,
    }

    return render(request, 'dashboard/student.html', context)


@login_required
def staff_dashboard(request):
    if request.user.role != 'staff':
        return redirect('home')

    items = Item.objects.select_related(
        'category', 'reported_by'
    ).order_by('-created_at')

    context = {
        'items': items,
        'total_items': items.count(),
        'lost_count': items.filter(item_type='lost').count(),
        'found_count': items.filter(item_type='found').count(),
        'open_count': items.filter(status='open').count(),
    }

    return render(request, 'dashboard/staff_dashboard.html', context)


@login_required
def admin_dashboard(request):
    if request.user.role != 'college_admin':
        return redirect('home')

    items = Item.objects.all()

    context = {
        'total_users': User.objects.count(),
        'total_students': User.objects.filter(role='student').count(),
        'total_staff': User.objects.filter(role='staff').count(),
        'total_items': items.count(),
        'lost_count': items.filter(item_type='lost').count(),
        'found_count': items.filter(item_type='found').count(),
        'open_count': items.filter(status='open').count(),
    }

    return render(request, 'dashboard/admin_dashboard.html', context)


# CUSTOM USER MANAGEMENT
@login_required
def user_management(request):
    if request.user.role != 'college_admin':
        return redirect('home')

    users = User.objects.filter(
        role__in=['student', 'staff']
    ).order_by('-date_joined')

    search_query = request.GET.get('q', '').strip()
    selected_role = request.GET.get('role', '')
    selected_status = request.GET.get('status', '')

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    if selected_role in ['student', 'staff']:
        users = users.filter(role=selected_role)

    if selected_status == 'active':
        users = users.filter(is_active=True)
    elif selected_status == 'inactive':
        users = users.filter(is_active=False)

    context = {
        'users': users,
        'search_query': search_query,
        'selected_role': selected_role,
        'selected_status': selected_status,
        'total_users': User.objects.filter(
            role__in=['student', 'staff']
        ).count(),
        'active_users': User.objects.filter(
            role__in=['student', 'staff'],
            is_active=True
        ).count(),
        'inactive_users': User.objects.filter(
            role__in=['student', 'staff'],
            is_active=False
        ).count(),
    }

    return render(request, 'dashboard/user_management.html', context)


# ACTIVATE / DEACTIVATE USER
@login_required
@require_POST
def toggle_user_status(request, user_id):
    if request.user.role != 'college_admin':
        return redirect('home')

    user = get_object_or_404(
        User,
        id=user_id,
        role__in=['student', 'staff']
    )

    user.is_active = not user.is_active
    user.save(update_fields=['is_active'])

    if user.is_active:
        messages.success(
            request,
            f'{user.username} has been activated.'
        )
    else:
        messages.success(
            request,
            f'{user.username} has been deactivated.'
        )

    return redirect('user_management')
