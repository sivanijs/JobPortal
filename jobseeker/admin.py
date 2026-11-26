from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import JobSeekerProfile, JobApplication
admin.site.register(JobSeekerProfile)
admin.site.register(JobApplication)
