from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.admin_login, name="adminpanel_login"),
    path("logout/", views.admin_logout, name="adminpanel_logout"),
    path("", views.dashboard, name="adminpanel_dashboard"),
    path("users/", views.users_list, name="adminpanel_users"),
    path("users/<int:user_id>/toggle-approval/", views.toggle_recruiter_approval, name="adminpanel_toggle_recruiter"),
    path("jobs/", views.jobs_list, name="adminpanel_jobs"),
    path("jobs/new/", views.job_create, name="adminpanel_job_create"),
    path("jobs/<int:pk>/edit/", views.job_edit, name="adminpanel_job_edit"),
    path("jobs/<int:pk>/delete/", views.job_delete, name="adminpanel_job_delete"),
    path("applications/", views.applications_list, name="adminpanel_applications"),
    path("applications/<int:pk>/edit/", views.application_edit, name="adminpanel_application_edit"),
    path("applications/<int:pk>/delete/", views.application_delete, name="adminpanel_application_delete"),
]
