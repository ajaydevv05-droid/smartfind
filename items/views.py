
from datetime import timedelta

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.utils import timezone

from .forms import ItemReportForm, AdminItemForm
from .models import Item
from claims.models import Claim

from matching.matching_engine import (
    find_matching_items,
    calculate_match_score
)

from matching.models import MatchNotification


def is_college_admin(user):
    return user.is_authenticated and user.role == 'college_admin'


@login_required
def report_lost(request):

    if request.method == 'POST':
        form = ItemReportForm(
            request.POST,
            request.FILES,
            image_required=False
        )

        if form.is_valid():
            item = form.save(commit=False)
            item.item_type = 'lost'
            item.reported_by = request.user
            item.save()

            matches = find_matching_items(item)

            return render(request, 'items/matching_results.html', {
                'lost_item': item,
                'matches': matches,
            })

    else:
        form = ItemReportForm(image_required=False)

    return render(request, 'items/report_item.html', {
        'form': form,
        'page_title': 'Report Lost Item',
        'button_text': 'Submit Lost Report'
    })


@login_required
def report_found(request):

    if request.method == 'POST':
        form = ItemReportForm(
            request.POST,
            request.FILES,
            image_required=True
        )

        if form.is_valid():
            item = form.save(commit=False)
            item.item_type = 'found'
            item.reported_by = request.user
            item.save()

            lost_items = Item.objects.filter(
                item_type='lost',
                status='open'
            ).exclude(
                reported_by=request.user
            ).select_related('category', 'reported_by')

            matches = []

            for lost_item in lost_items:
                score = calculate_match_score(
                    lost_item,
                    item
                )

                if score >= 40:
                    matches.append({
                        'item': lost_item,
                        'score': score
                    })

                    MatchNotification.objects.get_or_create(
                        user=lost_item.reported_by,
                        lost_item=lost_item,
                        found_item=item,
                        defaults={
                            'match_score': score
                        }
                    )

            matches.sort(
                key=lambda match: match['score'],
                reverse=True
            )

            return render(
                request,
                'items/found_matching_results.html',
                {
                    'found_item': item,
                    'matches': matches,
                }
            )

    else:
        form = ItemReportForm(image_required=True)

    return render(request, 'items/report_item.html', {
        'form': form,
        'page_title': 'Report Found Item',
        'button_text': 'Submit Found Report'
    })


@login_required
def item_list(request):

    # Normal users can see only open items.
    items = Item.objects.filter(
        status='open'
    ).select_related(
        'category', 'reported_by'
    ).order_by('-created_at')

    search_query = request.GET.get('q', '')

    if search_query:
        items = items.filter(
            Q(item_name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query)
        )

    item_type = request.GET.get('type', '')

    if item_type in ['lost', 'found']:
        items = items.filter(item_type=item_type)

    context = {
        'items': items,
        'search_query': search_query,
        'selected_type': item_type,
    }

    return render(request, 'items/item_list.html', context)


@login_required
def item_detail(request, id):

    item = get_object_or_404(
        Item.objects.select_related('category', 'reported_by'),
        id=id
    )

    # Hide claimed item details after 24 hours.
    # College Admin can still access them.
    if (
        item.status == 'claimed'
        and item.claimed_at
        and timezone.now() >= item.claimed_at + timedelta(hours=24)
        and not is_college_admin(request.user)
    ):
        messages.warning(
            request,
            'This item is no longer available for public viewing.'
        )
        return redirect('item_list')

    existing_claim = Claim.objects.filter(
        item=item,
        claimant=request.user
    ).first()

    can_claim = (
        item.item_type == 'found'
        and item.status == 'open'
        and item.reported_by_id != request.user.id
        and existing_claim is None
    )

    return render(request, 'items/item_detail.html', {
        'item': item,
        'can_claim': can_claim,
        'existing_claim': existing_claim,
    })


# ==========================================
# COLLEGE ADMIN - ITEM MANAGEMENT
# ==========================================

@login_required
def admin_item_management(request):

    if not is_college_admin(request.user):
        messages.error(request, 'You are not allowed to access this page.')
        return redirect('home')

    items = Item.objects.select_related(
        'category',
        'reported_by'
    ).all().order_by('-created_at')

    search_query = request.GET.get('q', '').strip()
    selected_type = request.GET.get('type', '')
    selected_status = request.GET.get('status', '')

    if search_query:
        items = items.filter(
            Q(item_name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query) |
            Q(reported_by__username__icontains=search_query)
        )

    if selected_type in ['lost', 'found']:
        items = items.filter(item_type=selected_type)

    valid_statuses = ['open', 'claimed', 'returned', 'closed']

    if selected_status in valid_statuses:
        items = items.filter(status=selected_status)

    context = {
        'items': items,
        'search_query': search_query,
        'selected_type': selected_type,
        'selected_status': selected_status,
        'total_items': Item.objects.count(),
        'lost_count': Item.objects.filter(item_type='lost').count(),
        'found_count': Item.objects.filter(item_type='found').count(),
    }

    return render(
        request,
        'items/admin_item_management.html',
        context
    )


@login_required
def admin_edit_item(request, item_id):

    if not is_college_admin(request.user):
        messages.error(request, 'You are not allowed to edit items.')
        return redirect('home')

    item = get_object_or_404(Item, id=item_id)

    if request.method == 'POST':
        form = AdminItemForm(
            request.POST,
            request.FILES,
            instance=item
        )

        if form.is_valid():

            updated_item = form.save(commit=False)

            # Start the 24-hour timer when status changes to claimed.
            if updated_item.status == 'claimed':
                if item.status != 'claimed' or not item.claimed_at:
                    updated_item.claimed_at = timezone.now()

            # Reset the timer if the item is moved out of claimed status.
            else:
                updated_item.claimed_at = None

            updated_item.save()

            messages.success(
                request,
                'Item details updated successfully.'
            )

            return redirect('admin_item_management')

    else:
        form = AdminItemForm(instance=item)

    return render(request, 'items/admin_edit_item.html', {
        'form': form,
        'item': item,
    })


@login_required
@require_POST
def admin_delete_item(request, item_id):

    if not is_college_admin(request.user):
        messages.error(request, 'You are not allowed to delete items.')
        return redirect('home')

    item = get_object_or_404(Item, id=item_id)

    item_name = item.item_name
    item.delete()

    messages.success(
        request,
        f'"{item_name}" was deleted successfully. Related claims were also deleted.'
    )

    return redirect('admin_item_management')
