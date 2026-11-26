import logging
from smtplib import SMTPAuthenticationError

from django.shortcuts import render,redirect

# Create your views here.
from recruiter.models import RecruiterProfile
import random
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta, datetime

User = get_user_model()
logger = logging.getLogger(__name__)


OTP_TTL_MINUTES = 10
OTP_RESEND_COOLDOWN_SECONDS = 60
OTP_MAX_PER_HOUR = 5


def _otp_rate_limited(request):
    now = timezone.now()
    last_sent = request.session.get('otp_last_sent')
    if last_sent:
        last_sent_dt = datetime.fromisoformat(last_sent)
        if timezone.is_naive(last_sent_dt):
            last_sent_dt = timezone.make_aware(last_sent_dt)
        if (now - last_sent_dt).total_seconds() < OTP_RESEND_COOLDOWN_SECONDS:
            return True, f"Please wait {OTP_RESEND_COOLDOWN_SECONDS} seconds before requesting another OTP."

    window_start = request.session.get('otp_window_start')
    if window_start:
        ws_dt = datetime.fromisoformat(window_start)
        if timezone.is_naive(ws_dt):
            ws_dt = timezone.make_aware(ws_dt)
    else:
        ws_dt = now
        request.session['otp_window_start'] = ws_dt.isoformat()
        request.session['otp_count'] = 0

    if now - ws_dt > timedelta(hours=1):
        request.session['otp_window_start'] = now.isoformat()
        request.session['otp_count'] = 0

    if request.session.get('otp_count', 0) >= OTP_MAX_PER_HOUR:
        return True, "Too many OTP requests. Please try again later."

    return False, ""


def _send_otp(request, user):
    otp = random.randint(100000, 999999)
    request.session['reset_user_id'] = user.id
    request.session['otp'] = str(otp)
    request.session['otp_expires_at'] = (timezone.now() + timedelta(minutes=OTP_TTL_MINUTES)).isoformat()
    request.session['otp_verified'] = False
    request.session['otp_last_sent'] = timezone.now().isoformat()
    request.session['otp_count'] = request.session.get('otp_count', 0) + 1

    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', settings.EMAIL_HOST_USER)
    try:
        return send_mail(
            'Your OTP Code',
            f'Your OTP for password reset is {otp}',
            from_email,
            [user.email],
            fail_silently=False,
        )
    except SMTPAuthenticationError as exc:
        logger.error('SMTP authentication failed - check the Gmail App Password: %s', exc)
        raise
    except PermissionError:
        logger.error('SMTP connection blocked - check network access or firewall')
        raise
    except OSError as exc:
        logger.error('SMTP connection blocked - check network access or firewall: %s', exc)
        raise


def logout_view(request):
    logout(request)
    return redirect('login')


def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        user = User.objects.filter(email=email).first()

        if not user:
            return render(request, 'accounts/forgot_password.html', {
                'error': 'No account found with that email.'
            })

        limited, message = _otp_rate_limited(request)
        if limited:
            return render(request, 'accounts/forgot_password.html', {
                'error': message
            })

        try:
            sent = _send_otp(request, user)
        except SMTPAuthenticationError:
            return render(request, 'accounts/forgot_password.html', {
                'error': 'Gmail rejected the SMTP credentials. Update EMAIL_HOST_PASSWORD with a valid Gmail App Password.'
            })

        if not sent:
            return render(request, 'accounts/forgot_password.html', {
                'error': 'The reset email could not be sent. Please try again later.'
            })
        return redirect('verify_otp')

    return render(request, 'accounts/forgot_password.html')


def resend_otp(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('forgot_password')

    user = User.objects.filter(id=user_id).first()
    if not user:
        return redirect('forgot_password')

    limited, message = _otp_rate_limited(request)
    if limited:
        return render(request, 'accounts/verify_otp.html', {
            'error': message
        })

    try:
        sent = _send_otp(request, user)
    except SMTPAuthenticationError:
        return render(request, 'accounts/verify_otp.html', {
            'error': 'Gmail rejected the SMTP credentials. Update EMAIL_HOST_PASSWORD with a valid Gmail App Password.'
        })

    if not sent:
        return render(request, 'accounts/verify_otp.html', {
            'error': 'The reset email could not be sent. Please try again later.'
        })
    return render(request, 'accounts/verify_otp.html', {
        'success': 'A new OTP has been sent to your email.'
    })


def verify_otp(request):
    otp = request.session.get('otp')
    expires_at = request.session.get('otp_expires_at')

    if not otp or not expires_at:
        return redirect('forgot_password')

    expires_dt = datetime.fromisoformat(expires_at)
    if timezone.is_naive(expires_dt):
        expires_dt = timezone.make_aware(expires_dt)
    if timezone.now() > expires_dt:
        request.session.flush()
        return render(request, 'accounts/forgot_password.html', {
            'error': 'OTP expired. Please request a new one.'
        })

    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '')
        if str(entered_otp) == str(otp):
            request.session['otp_verified'] = True
            return redirect('reset_password')
        return render(request, 'accounts/verify_otp.html', {
            'error': 'Invalid OTP. Please try again.'
        })

    return render(request, 'accounts/verify_otp.html')


def reset_password(request):
    if not request.session.get('otp_verified'):
        return redirect('forgot_password')

    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('forgot_password')

    user = User.objects.filter(id=user_id).first()
    if not user:
        return redirect('forgot_password')

    if request.method == 'POST':
        password = request.POST.get('password')
        user.set_password(password)
        user.save()

        for key in ['reset_user_id', 'otp', 'otp_expires_at', 'otp_verified', 'otp_last_sent', 'otp_window_start', 'otp_count']:
            request.session.pop(key, None)

        if user.user_type == 'jobseeker':
            return redirect('jobseeker_login')
        return redirect('recruiter_login')

    return render(request, 'accounts/reset_password.html')

def login_view(request):
    if request.method == "POST":
        email = request.POST["email"]
        password = request.POST["password"]

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            return redirect("main_home")   # 🔥 BOTH USERS GO HERE

    return render(request, "accounts/login.html")


@login_required
def dashboard_redirect(request):
    if request.user.user_type == "jobseeker":
        return redirect("jobseeker_dashboard")

    elif request.user.user_type == "recruiter":
        if request.user.is_approved:
            return redirect("recruiter_dashboard")
        else:
            return render(request, "accounts/wait_approval.html")
