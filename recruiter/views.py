from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Job, RecruiterProfile
from jobseeker.models import JobApplication
from accounts.models import CustomUser, Notification
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from .models import RecruiterProfile
from .models import RecruiterProfile, Job
from .forms import RecruiterProfileEditForm



User = get_user_model()


# ================== REGISTER ==================
def recruiter_register(request): 
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        company = request.POST.get('company', '').strip()
        website = request.POST.get('website', '').strip()

        context = {
            'email': email,
            'company': company,
            'website': website,
        }

        if not all([email, password, company, website]):
            messages.error(request, "Please complete every field.")
            return render(request, 'recruiter/register.html', context)

        if User.objects.filter(email=email).exists():
            messages.error(request, "This email is already registered. Please login.")
            return render(request, 'recruiter/register.html', context)

        user = User.objects.create_user(
            email=email,              # ✅ ONLY email
            password=password,
            user_type='recruiter',
            is_approved=False
        )

        RecruiterProfile.objects.create(
            user=user,
            company_name=company,
            website=website
        )

        admins = CustomUser.objects.filter(is_staff=True)
        approval_message = f"Recruiter {company} ({user.email}) requested approval."
        for admin_user in admins:
            Notification.objects.create(
                user=admin_user,
                message=approval_message,
            )

        admin_emails = list(admins.values_list("email", flat=True))
        if admin_emails:
            from_email = getattr(settings, "DEFAULT_FROM_EMAIL", settings.EMAIL_HOST_USER)
            send_mail(
                subject="Recruiter Approval Request",
                message=approval_message,
                from_email=from_email,
                recipient_list=admin_emails,
                fail_silently=True,
            )

        return redirect('recruiter_login')

    return render(request, 'recruiter/register.html')


# ================== DASHBOARD ==================

@login_required
def recruiter_dashboard(request):

    if request.user.user_type != 'recruiter':
        return redirect('home')

    recruiter_profile = get_object_or_404(RecruiterProfile, user=request.user)

    jobs = Job.objects.filter(recruiter=recruiter_profile).order_by('-created_at')

    total_jobs = jobs.count()
    total_applications = JobApplication.objects.filter(job__recruiter=recruiter_profile).count()
    pending_applications = JobApplication.objects.filter(
        job__recruiter=recruiter_profile,
        status='screened'
    ).count()
    recent_applications = JobApplication.objects.filter(
        job__recruiter=recruiter_profile
    ).select_related('job', 'jobseeker').order_by('-applied_at')[:5]

    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')
    if notifications.exists():
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)

    return render(request, 'recruiter/dashboard.html', {
        'recruiter_profile': recruiter_profile,   # ⭐ ADD THIS

        'jobs': jobs,
        'total_jobs': total_jobs,
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'recent_applications': recent_applications,
        'notifications': notifications,
    })



# ================== POST JOB ==================

@login_required
def post_job(request):

    # Allow only recruiters
    if request.user.user_type != "recruiter":
        return redirect('main_home')

    recruiter = get_object_or_404(RecruiterProfile, user=request.user)

    # 🚫 Block job posting until the recruiter account is approved
    if not request.user.is_approved:
        return render(request, 'recruiter/not_approved.html')

    if request.method == "POST":
        Job.objects.create(
            recruiter=recruiter,
            title=request.POST['title'],
            location=request.POST['location'],
            description=request.POST['description']
        )
        return redirect('recruiter_dashboard')

    return render(request, 'recruiter/post_job.html')


# ================== DELETE JOB ==================
@login_required
def delete_job(request, job_id):
    if request.user.user_type != "recruiter":
        return redirect("main_home")

    recruiter_profile = get_object_or_404(RecruiterProfile, user=request.user)
    job = get_object_or_404(Job, id=job_id, recruiter=recruiter_profile)

    if request.method == "POST":
        job.delete()
    return redirect("recruiter_dashboard")


# ================== VIEW APPLICATIONS ==================
@login_required
def view_applications(request):

    if request.user.user_type != "recruiter":
        return redirect('main_home')

    recruiter_profile = get_object_or_404(RecruiterProfile, user=request.user)

    applications = JobApplication.objects.filter(
        job__recruiter=recruiter_profile
    ).select_related('job', 'jobseeker').order_by('-id')

    return render(request, 'recruiter/applications.html', {
        'applications': applications
    })





# ================== PROFILE ==================


def recruiter_login(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)

            # 👇 If Recruiter
            if user.user_type == 'recruiter':

                # If not approved → notify admin
                if not user.is_approved:
                    admins = CustomUser.objects.filter(is_staff=True)
                    recruiter_profile = RecruiterProfile.objects.filter(user=user).first()
                    company_name = recruiter_profile.company_name if recruiter_profile else "Unknown company"
                    approval_message = f"Recruiter {company_name} ({user.email}) requested approval."
                    for admin_user in admins:
                        if Notification.objects.filter(
                            user=admin_user,
                            message=approval_message,
                            is_read=False,
                        ).exists():
                            continue
                        Notification.objects.create(
                            user=admin_user,
                            message=approval_message,
                        )

                    admin_emails = list(admins.values_list("email", flat=True))
                    if admin_emails:
                        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", settings.EMAIL_HOST_USER)
                        send_mail(
                            subject='New Recruiter Approval Needed',
                            message=approval_message,
                            from_email=from_email,
                            recipient_list=admin_emails,
                            fail_silently=True,
                        )

                return redirect('recruiter_dashboard')

            # 👇 If Jobseeker logs in from recruiter page
            elif user.user_type == 'jobseeker':
                return redirect('job_list')

        else:
            messages.error(request, 'Invalid email or password.')

    # ✅ GET request → just open login page
    return render(request, 'recruiter/login.html')


@login_required
def recruiter_profile(request):
    if request.user.user_type != 'recruiter':
        return redirect('home')
    profile = get_object_or_404(RecruiterProfile, user=request.user)
    return render(request, 'recruiter/profile.html', {'profile': profile})
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

@login_required
def edit_recruiter_profile(request):
    if request.user.user_type != 'recruiter':
        return redirect('home')

    profile = get_object_or_404(RecruiterProfile, user=request.user)
    form = RecruiterProfileEditForm(
        request.POST or None,
        instance=profile,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company profile updated.")
        return redirect('recruiter_profile')

    return render(request, 'recruiter/profile.html', {
        'profile': profile,
        'form': form,
        'edit_mode': True,
    })
