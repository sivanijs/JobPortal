from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.models import CustomUser, Notification
from jobseeker.models import JobApplication, JobSeekerProfile
from recruiter.models import Job, RecruiterProfile

from .forms import ApplicationForm, JobForm, UserFilterForm


def _admin_required(view_func):
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("adminpanel_login")
        if not (request.user.is_staff or request.user.is_superuser):
            raise Http404()
        return view_func(request, *args, **kwargs)

    return _wrapped


def _admin_context(request):
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        notes = Notification.objects.filter(user=request.user, is_read=False).order_by("-created_at")[:5]
        return {
            "admin_notifications": notes,
            "admin_notifications_count": notes.count(),
        }
    return {
        "admin_notifications": [],
        "admin_notifications_count": 0,
    }


def admin_login(request):
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect("adminpanel_dashboard")

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=email, password=password)
        if user is None:
            messages.error(request, "Invalid credentials.")
        elif not (user.is_staff or user.is_superuser):
            messages.error(request, "You do not have admin access.")
        else:
            login(request, user)
            return redirect("adminpanel_dashboard")

    return render(request, "adminpanel/login.html")


@login_required
def admin_logout(request):
    logout(request)
    return redirect("adminpanel_login")


@_admin_required
def dashboard(request):
    context = {
        "total_users": CustomUser.objects.count(),
        "pending_recruiters": CustomUser.objects.filter(
            user_type="recruiter", is_approved=False
        ).count(),
        "total_jobs": Job.objects.count(),
        "total_applications": JobApplication.objects.count(),
    }
    context.update(_admin_context(request))
    return render(request, "adminpanel/dashboard.html", context)


@_admin_required
def users_list(request):
    form = UserFilterForm(request.GET or None)
    users = CustomUser.objects.all().order_by("-id")

    if form.is_valid():
        user_type = form.cleaned_data.get("user_type")
        approved = form.cleaned_data.get("approved")
        if user_type:
            users = users.filter(user_type=user_type)
        # Approval is required only for recruiter accounts. Job seekers are
        # active as soon as they complete registration.
        if approved in {"yes", "no"}:
            approval_value = approved == "yes"
            if user_type == "recruiter":
                users = users.filter(is_approved=approval_value)
            elif not user_type:
                users = users.filter(
                    Q(user_type="jobseeker")
                    | Q(user_type="recruiter", is_approved=approval_value)
                )

    context = {"users": users, "filter_form": form}
    context.update(_admin_context(request))
    return render(
        request,
        "adminpanel/users_list.html",
        context,
    )


@_admin_required
def toggle_recruiter_approval(request, user_id):
    if request.method != "POST":
        return redirect("adminpanel_users")

    user = get_object_or_404(CustomUser, pk=user_id, user_type="recruiter")
    user.is_approved = not user.is_approved
    user.save(update_fields=["is_approved"])

    was_approved = user.is_approved

    recruiter_profile = RecruiterProfile.objects.filter(user=user).first()
    if recruiter_profile:
        recruiter_profile.is_approved = user.is_approved
        recruiter_profile.save(update_fields=["is_approved"])

    if was_approved:
        Notification.objects.filter(
            user__is_staff=True,
            message__icontains=user.email,
            is_read=False,
        ).update(is_read=True)
        Notification.objects.create(
            user=user,
            message="Your recruiter account has been approved. You can now post jobs.",
        )
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", settings.EMAIL_HOST_USER)
        send_mail(
            subject="Recruiter Approval Granted",
            message="Your recruiter account has been approved. You can now post jobs.",
            from_email=from_email,
            recipient_list=[user.email],
            fail_silently=True,
        )

    messages.success(request, "Recruiter approval updated.")
    return redirect("adminpanel_users")


@_admin_required
def jobs_list(request):
    jobs = Job.objects.select_related("recruiter", "recruiter__user").order_by("-id")
    context = {"jobs": jobs}
    context.update(_admin_context(request))
    return render(request, "adminpanel/jobs_list.html", context)


@_admin_required
def job_create(request):
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job created.")
        return redirect("adminpanel_jobs")
    context = {"form": form, "mode": "create"}
    context.update(_admin_context(request))
    return render(request, "adminpanel/job_form.html", context)


@_admin_required
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk)
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job updated.")
        return redirect("adminpanel_jobs")
    context = {"form": form, "mode": "edit"}
    context.update(_admin_context(request))
    return render(request, "adminpanel/job_form.html", context)


@_admin_required
def job_delete(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if request.method == "POST":
        job.delete()
        messages.success(request, "Job deleted.")
        return redirect("adminpanel_jobs")
    context = {"title": "Delete job", "object_name": job.title}
    context.update(_admin_context(request))
    return render(
        request,
        "adminpanel/confirm_delete.html",
        context,
    )


@_admin_required
def applications_list(request):
    applications = (
        JobApplication.objects.select_related("job", "jobseeker")
        .order_by("-id")
    )
    context = {"applications": applications}
    context.update(_admin_context(request))
    return render(
        request,
        "adminpanel/applications_list.html",
        context,
    )


@_admin_required
def application_edit(request, pk):
    application = get_object_or_404(JobApplication, pk=pk)
    form = ApplicationForm(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Application updated.")
        return redirect("adminpanel_applications")
    context = {"form": form, "application": application}
    context.update(_admin_context(request))
    return render(
        request,
        "adminpanel/application_form.html",
        context,
    )


@_admin_required
def application_delete(request, pk):
    application = get_object_or_404(JobApplication, pk=pk)
    if request.method == "POST":
        application.delete()
        messages.success(request, "Application deleted.")
        return redirect("adminpanel_applications")
    context = {"title": "Delete application", "object_name": f"#{application.id}"}
    context.update(_admin_context(request))
    return render(
        request,
        "adminpanel/confirm_delete.html",
        context,
    )
