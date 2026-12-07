
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from datetime import timedelta
import secrets

from .forms import RegistrationForm, ProfileUpdateForm
from .models import EmailOTP, User


# GENERATE AND SEND OTP
def generate_and_send_otp(user):

    otp = str(secrets.randbelow(900000) + 100000)
    expires_at = timezone.now() + timedelta(minutes=5)

    EmailOTP.objects.update_or_create(
        user=user,
        defaults={
            'otp': otp,
            'expires_at': expires_at
        }
    )

    send_mail(
        subject='CampusFind Email Verification',
        message=(
            f"Hello {user.first_name or user.username},\n\n"
            f"Your CampusFind verification OTP is: {otp}\n\n"
            "This OTP is valid for 5 minutes.\n"
            "Do not share this OTP with anyone."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False
    )


# USER REGISTRATION
def register_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        form = RegistrationForm(request.POST)

        if form.is_valid():

            user = form.save()

            try:
                generate_and_send_otp(user)

                request.session['pending_verification_user_id'] = user.id

                messages.success(
                    request,
                    'OTP sent to your email. Please verify your account.'
                )

                return redirect('verify_otp')

            except Exception:
                user.delete()

                messages.error(
                    request,
                    'Unable to send verification email. Please try again.'
                )

    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


# VERIFY REGISTRATION OTP
def verify_otp(request):

    user_id = request.session.get(
        'pending_verification_user_id'
    )

    if not user_id:
        messages.error(request, 'Please register first.')
        return redirect('register')

    user = get_object_or_404(User, id=user_id)

    if user.is_email_verified:
        request.session.pop('pending_verification_user_id', None)
        return redirect('login')

    if request.method == 'POST':

        entered_otp = request.POST.get('otp', '').strip()

        try:
            otp_record = EmailOTP.objects.get(user=user)

            if otp_record.is_expired():

                otp_record.delete()

                messages.error(
                    request,
                    'OTP expired. Please register again.'
                )

            elif otp_record.otp == entered_otp:

                user.is_email_verified = True
                user.save(update_fields=['is_email_verified'])

                otp_record.delete()

                request.session.pop(
                    'pending_verification_user_id',
                    None
                )

                messages.success(
                    request,
                    'Email verified successfully! Please login.'
                )

                return redirect('login')

            else:
                messages.error(request, 'Invalid OTP. Please try again.')

        except EmailOTP.DoesNotExist:
            messages.error(request, 'OTP not found. Please register again.')

    return render(request, 'accounts/verify_otp.html', {
        'email': user.email
    })


# USER LOGIN
def login_view(request):

    if request.user.is_authenticated:

        if request.user.role == 'student':
            return redirect('student_dashboard')

        elif request.user.role == 'staff':
            return redirect('staff_dashboard')

        elif request.user.role == 'college_admin':
            return redirect('admin_dashboard')

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Check whether the account exists
        existing_user = User.objects.filter(
            username=username
        ).first()

        # Check password before checking inactive status
        if existing_user and existing_user.check_password(password):

            if not existing_user.is_active:
                return render(request, 'accounts/login.html', {
                    'error': (
                        'Your account has been deactivated. '
                        'Please contact the College Admin.'
                    )
                })

        # Authenticate active users normally
        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if not user.is_email_verified:

                messages.error(
                    request,
                    'Please verify your email before logging in.'
                )

                request.session['pending_verification_user_id'] = user.id

                return redirect('verify_otp')

            login(request, user)

            if user.role == 'student':
                return redirect('student_dashboard')

            elif user.role == 'staff':
                return redirect('staff_dashboard')

            elif user.role == 'college_admin':
                return redirect('admin_dashboard')

            logout(request)
            messages.error(request, 'Invalid user role.')
            return redirect('login')

        return render(request, 'accounts/login.html', {
            'error': 'Invalid username or password.'
        })

    return render(request, 'accounts/login.html')


# FORGOT PASSWORD - SEND OTP
def forgot_password(request):

    if request.method == 'POST':

        email = request.POST.get('email', '').strip()

        try:
            user = User.objects.get(email__iexact=email)

            if not user.is_email_verified:
                messages.error(
                    request,
                    'Please verify your email first.'
                )
                return redirect('forgot_password')

            otp = str(secrets.randbelow(900000) + 100000)

            expires_at = timezone.now() + timedelta(minutes=5)

            EmailOTP.objects.update_or_create(
                user=user,
                defaults={
                    'otp': otp,
                    'expires_at': expires_at
                }
            )

            send_mail(
                subject='CampusFind Password Reset OTP',
                message=(
                    f"Hello {user.first_name or user.username},\n\n"
                    f"Your password reset OTP is: {otp}\n\n"
                    "This OTP is valid for 5 minutes.\n"
                    "Do not share this OTP with anyone."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False
            )

            request.session['password_reset_user_id'] = user.id

            messages.success(
                request,
                'Password reset OTP sent to your email.'
            )

            return redirect('reset_password')

        except User.DoesNotExist:

            messages.error(
                request,
                'No account found with this email address.'
            )

        except Exception:

            messages.error(
                request,
                'Unable to send OTP. Please try again.'
            )

    return render(request, 'accounts/forgot_password.html')


# RESET PASSWORD - VERIFY OTP AND CHANGE PASSWORD
def reset_password(request):

    user_id = request.session.get('password_reset_user_id')

    if not user_id:
        messages.error(request, 'Please request a password reset first.')
        return redirect('forgot_password')

    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':

        entered_otp = request.POST.get('otp', '').strip()
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        try:
            otp_record = EmailOTP.objects.get(user=user)

            if otp_record.is_expired():

                otp_record.delete()

                messages.error(
                    request,
                    'OTP expired. Please request a new OTP.'
                )

            elif otp_record.otp != entered_otp:

                messages.error(
                    request,
                    'Invalid OTP. Please try again.'
                )

            elif new_password != confirm_password:

                messages.error(
                    request,
                    'Passwords do not match.'
                )

            else:

                try:
                    validate_password(new_password, user)

                    user.set_password(new_password)
                    user.save(update_fields=['password'])

                    otp_record.delete()

                    request.session.pop(
                        'password_reset_user_id',
                        None
                    )

                    messages.success(
                        request,
                        'Password changed successfully. Please login.'
                    )

                    return redirect('login')

                except ValidationError as error:

                    for message in error.messages:
                        messages.error(request, message)

        except EmailOTP.DoesNotExist:

            messages.error(
                request,
                'OTP not found. Please request a new OTP.'
            )

    return render(request, 'accounts/reset_password.html', {
        'email': user.email
    })


# USER LOGOUT
def logout_view(request):

    logout(request)
    return redirect('home')


# VIEW PROFILE
@login_required
def profile_view(request):

    return render(request, 'accounts/profile.html')


# EDIT PROFILE
@login_required
def edit_profile(request):

    if request.method == 'POST':

        form = ProfileUpdateForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Profile updated successfully!'
            )

            return redirect('profile')

    else:

        form = ProfileUpdateForm(
            instance=request.user
        )

    return render(request, 'accounts/edit_profile.html', {
        'form': form
    })
