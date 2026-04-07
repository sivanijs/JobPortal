from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.recruiter_register, name='recruiter_register'),
    path('dashboard/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('post-job/', views.post_job, name='post_job'),
    path('jobs/<int:job_id>/delete/', views.delete_job, name='recruiter_delete_job'),
    path('applications/', views.view_applications, name='recruiter_applications'),
     path('login/', views.recruiter_login, name='recruiter_login'),
     path('profile/', views.recruiter_profile, name='recruiter_profile'),
     path('profile/edit/', views.edit_recruiter_profile, name='edit_recruiter_profile'),
    path('applications/', views.view_applications, name='view_applications'),



]
