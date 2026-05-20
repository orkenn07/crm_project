from django.contrib import admin
from .models import Client, Deal, Task, Activity

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'status', 'email', 'phone', 'assigned_to', 'created_at']
    list_filter = ['status', 'assigned_to']
    search_fields = ['name', 'email', 'company']

@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = ['title', 'client', 'amount', 'stage', 'assigned_to', 'expected_close']
    list_filter = ['stage', 'assigned_to']
    search_fields = ['title', 'client__name']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'client', 'priority', 'status', 'due_date', 'assigned_to']
    list_filter = ['status', 'priority', 'assigned_to']

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['activity_type', 'client', 'created_by', 'created_at']
    list_filter = ['activity_type']
