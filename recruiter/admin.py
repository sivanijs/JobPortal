from django.contrib import admin
from .models import RecruiterProfile, Job

# Register Job
admin.site.register(Job)

# Custom admin for RecruiterProfile
class RecruiterProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'company_name', 'is_approved')  # show approval status
    list_editable = ('is_approved',)  # make approval checkbox editable
    search_fields = ('user__username', 'company_name')

# Register RecruiterProfile only once
admin.site.register(RecruiterProfile, RecruiterProfileAdmin)
