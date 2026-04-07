from django.shortcuts import render

# Create your views here.
# main/views.py
from django.shortcuts import render

from recruiter.models import Job
from django.db.models import Q

def home(request):
    return render(request, 'main/home.html')

from django.shortcuts import render
from recruiter.models import Job   # IMPORTANT

def main_home(request):
    query = request.GET.get('q')
    location = request.GET.get('location')

    jobs = Job.objects.all().order_by('-id')

    if query:
        jobs = jobs.filter(title__icontains=query)

    if location:
        jobs = jobs.filter(location__icontains=location)

    return render(request, 'main/job_list.html', {'jobs': jobs})
