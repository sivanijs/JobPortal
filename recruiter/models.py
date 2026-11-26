from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from django.db import models
from django.contrib.auth.models import User


class RecruiterProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=200)
    website = models.URLField(blank=True,null=True)
    is_approved = models.BooleanField(default=False)  # <-- add this

    def __str__(self):
        return self.company_name


class Job(models.Model): 
    recruiter = models.ForeignKey('RecruiterProfile', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title