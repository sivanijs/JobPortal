from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.jobseeker_register, name='jobseeker_register'),
    path('jobs/', views.job_list, name='job_list'),
    path('apply/<int:job_id>/', views.apply_job, name='apply_job'),
    path('dashboard/', views.jobseeker_dashboard, name='jobseeker_dashboard'),
    path("login/", views.jobseeker_login, name="jobseeker_login"),
    path('jobs/', views.job_list, name='job_list'),  # this points to your job_list view

]
