from django.shortcuts import render

from django.db.models import Q
from recruiter.models import Job

def home(request):
    featured_jobs = Job.objects.select_related('recruiter').filter(
        recruiter__is_approved=True,
        recruiter__user__is_approved=True,
    ).order_by('-created_at')[:3]
    return render(request, 'main/home.html', {'featured_jobs': featured_jobs})

def main_home(request):
    query = (request.GET.get('q') or '').strip()
    location = (request.GET.get('location') or '').strip()

    jobs = Job.objects.select_related('recruiter').filter(
        recruiter__is_approved=True,
        recruiter__user__is_approved=True,
    )

    if query:
        jobs = jobs.filter(Q(title__icontains=query) | Q(description__icontains=query))

    if location:
        jobs = jobs.filter(location__icontains=location)

    jobs = jobs.order_by('-created_at')
    return render(request, 'main/job_list.html', {
        'jobs': jobs,
        'query': query,
        'location': location,
    })
