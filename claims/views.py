
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST

from items.models import Item
from .models import Claim


@login_required
def submit_claim(request, item_id):

    item = get_object_or_404(Item, id=item_id)

    if item.item_type != 'found' or item.status != 'open':
        messages.error(request, 'This item is not available for claiming.')
        return redirect('item_detail', id=item.id)

    if item.reported_by_id == request.user.id:
        messages.error(request, 'You cannot claim your own reported item.')
        return redirect('item_detail', id=item.id)

    existing_claim = Claim.objects.filter(
        item=item,
        claimant=request.user
    ).first()

    if existing_claim:
        messages.warning(request, 'You have already submitted a claim for this item.')
        return redirect('item_detail', id=item.id)

    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()

        if reason:
            Claim.objects.create(
                item=item,
                claimant=request.user,
                reason=reason
            )

            messages.success(request, 'Your claim request has been submitted.')
            return redirect('item_detail', id=item.id)

        messages.error(request, 'Please enter a reason for your claim.')

    return render(request, 'claims/submit_claim.html', {
        'item': item
    })


@login_required
def my_claims(request):

    claims = Claim.objects.filter(
        item__reported_by=request.user
    ).select_related(
        'item', 'claimant'
    ).order_by('-created_at')

    return render(request, 'claims/my_claims.html', {
        'claims': claims
    })


@login_required
def my_submitted_claims(request):

    claims = Claim.objects.filter(
        claimant=request.user
    ).select_related(
        'item', 'item__reported_by'
    ).order_by('-created_at')

    return render(request, 'claims/my_submitted_claims.html', {
        'claims': claims
    })


@login_required
def review_claim(request, claim_id):

    claim = get_object_or_404(Claim, id=claim_id)

    if claim.item.reported_by_id != request.user.id:
        messages.error(request, 'You are not allowed to review this claim.')
        return redirect('my_claims')

    if request.method == 'POST' and claim.status == 'pending':

        action = request.POST.get('action')

        if action == 'approve':

            claim.status = 'approved'
            claim.item.status = 'claimed'
            claim.item.claimed_at = timezone.now()
            claim.item.save()

        elif action == 'reject':

            claim.status = 'rejected'

        else:
            messages.error(request, 'Invalid action.')
            return redirect('my_claims')

        claim.reviewed_by = request.user
        claim.reviewed_at = timezone.now()
        claim.save()

        messages.success(request, 'Claim request updated successfully.')

    return redirect('my_claims')


# COLLEGE ADMIN - VIEW ALL CLAIMS
@login_required
def admin_claim_management(request):

    if request.user.role != 'college_admin':
        messages.error(request, 'You are not authorized to access this page.')
        return redirect('home')

    claims = Claim.objects.select_related(
        'item', 'claimant', 'item__reported_by'
    ).order_by('-created_at')

    selected_status = request.GET.get('status', 'all')

    if selected_status in ['pending', 'approved', 'rejected']:
        claims = claims.filter(status=selected_status)

    context = {
        'claims': claims,
        'selected_status': selected_status,
        'total_claims': Claim.objects.count(),
        'pending_count': Claim.objects.filter(status='pending').count(),
        'approved_count': Claim.objects.filter(status='approved').count(),
        'rejected_count': Claim.objects.filter(status='rejected').count(),
    }

    return render(request, 'claims/admin_claim_management.html', context)


# COLLEGE ADMIN - APPROVE OR REJECT CLAIM
@login_required
@require_POST
def admin_review_claim(request, claim_id):

    if request.user.role != 'college_admin':
        messages.error(request, 'You are not authorized to perform this action.')
        return redirect('home')

    claim = get_object_or_404(Claim, id=claim_id)

    if claim.status != 'pending':
        messages.warning(request, 'This claim has already been reviewed.')
        return redirect('admin_claim_management')

    action = request.POST.get('action')

    if action == 'approve':

        if claim.item.status != 'open':
            messages.error(request, 'This item is no longer available.')
            return redirect('admin_claim_management')

        claim.status = 'approved'
        claim.item.status = 'claimed'
        claim.item.claimed_at = timezone.now()
        claim.item.save()

        message = 'Claim approved successfully.'

    elif action == 'reject':

        claim.status = 'rejected'
        message = 'Claim rejected successfully.'

    else:
        messages.error(request, 'Invalid action.')
        return redirect('admin_claim_management')

    claim.reviewed_by = request.user
    claim.reviewed_at = timezone.now()
    claim.save()

    messages.success(request, message)

    return redirect('admin_claim_management')
