
from django.urls import path
from . import views

urlpatterns = [
    # Student claim routes
    path('submit/<int:item_id>/', views.submit_claim, name='submit_claim'),
    path('my-claims/', views.my_claims, name='my_claims'),
    path('my-submitted-claims/', views.my_submitted_claims, name='my_submitted_claims'),
    path('review/<int:claim_id>/', views.review_claim, name='review_claim'),

    # College Admin claim management
    path('admin-claims/', views.admin_claim_management, name='admin_claim_management'),
    path(
        'admin-claims/review/<int:claim_id>/',
        views.admin_review_claim,
        name='admin_review_claim'
    ),
]
