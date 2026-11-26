from django.contrib import admin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('email', 'user_type', 'is_approved', 'is_staff')
    list_filter = ('user_type', 'is_approved')
    actions = ['approve_recruiters']

    def approve_recruiters(self, request, queryset):
        queryset.update(is_approved=True)
