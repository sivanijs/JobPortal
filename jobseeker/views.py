from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate, login
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings
from jobseeker.models import JobApplication
from accounts.models import CustomUser   # your custom user model

from recruiter.models import Job
from django.db.models import Q
from .models import JobApplication, JobSeekerProfile
from .forms import JobSeekerRegisterForm
from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect
from django.contrib import messages
import random

User = get_user_model()


def jobseeker_register(request):
    if request.method == 'POST':
        form = JobSeekerRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            # ✅ Create user with correct type
            user = CustomUser.objects.create_user(
                email=email,
                password=password,
                user_type='jobseeker',  # Job seekers do not require admin approval.
                is_approved=True,
            )

            # ✅ Save profile
            profile = form.save(commit=False)
            profile.user = user
            profile.save()

            messages.success(request, "Registration successful! Please login.")
            return redirect('jobseeker_login')   # ✅ Go to JOBSEEKER login

    else:
        form = JobSeekerRegisterForm()

    return render(request, 'jobseeker/register.html', {'form': form})


# ================== JOB LIST PAGE ==================
def job_list(request):
    q = (request.GET.get("q") or "").strip()
    location = (request.GET.get("location") or "").strip()

    jobs = Job.objects.select_related('recruiter').filter(
        recruiter__is_approved=True,
        recruiter__user__is_approved=True,
    )
    if q:
        jobs = jobs.filter(
            Q(title__icontains=q) | Q(description__icontains=q)
        )
    if location:
        jobs = jobs.filter(location__icontains=location)

    jobs = jobs.order_by('-created_at')
    return render(request, 'jobseeker/job_list.html', {
        'jobs': jobs,
        'query': q,
        'location': location,
    })


# ================== APPLY FOR JOB ==================
@login_required(login_url="jobseeker_login")
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if request.user.user_type != "jobseeker":
        return redirect("job_list")

    # Prevent duplicate application
    if JobApplication.objects.filter(job=job, jobseeker=request.user).exists():
        return redirect('jobseeker_dashboard')

    if request.method == 'POST' and request.FILES.get('resume'):
        ai_result = random.choice(['screened', 'rejected'])

        JobApplication.objects.create(
            job=job,
            jobseeker=request.user,   # ✅ correct field name
            resume=request.FILES['resume'],
            status=ai_result
        )

        return redirect('jobseeker_dashboard')

    return render(request, 'jobseeker/apply_job.html', {'job': job})


# ================== JOBSEEKER DASHBOARD ==================
@login_required
def jobseeker_dashboard(request):

    # 🔒 Allow only jobseekers
    if request.user.user_type != 'jobseeker':
        return redirect('home')

    applications = JobApplication.objects.filter(
        jobseeker=request.user
    ).select_related('job')

    return render(request, 'jobseeker/dashboard.html', {
        'applications': applications
    })

from django.contrib.auth import authenticate, login
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings

from django.contrib.auth import authenticate, login
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages

def jobseeker_login(request):
    next_url = request.POST.get("next") or request.GET.get("next")

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)

        if user is not None and user.user_type == "jobseeker":
            login(request, user)
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("job_list")
        else:
            messages.error(request, "Invalid email or password")

    return render(request, "jobseeker/login.html", {"next": next_url})

