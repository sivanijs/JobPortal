from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings

class JobSeekerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    dob = models.DateField()
    resume = models.FileField(upload_to='resumes/')
    skills = models.TextField()
    education = models.CharField(max_length=150, blank=True, null=True)
    tenth = models.CharField(max_length=200, blank=True, null=True)
    twelfth = models.CharField(max_length=200, blank=True, null=True)
    degree = models.CharField(max_length=200, blank=True, null=True)
class JobApplication(models.Model):
    STATUS_CHOICES = (
        ('screened', 'Passed AI'),
        ('rejected', 'Failed AI'),
        ('approved', 'Approved by Recruiter'),
    )

    job = models.ForeignKey('recruiter.Job', on_delete=models.CASCADE)
    jobseeker = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    resume = models.FileField(upload_to='applications/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    applied_at = models.DateTimeField(auto_now_add=True, null=True)

