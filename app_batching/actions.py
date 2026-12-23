from django.contrib import admin
from .models import *

from app_batching.models import *

@admin.action(description="Enable Free-For-All (FFA) Mode")
def enable_ffa_mode(modeladmin, request, queryset):
    queryset.update(is_ffa=True)
    queryset.update(allowed=True)

@admin.action(description="Mark Batch as Full")
def mark_batch_as_full(modeladmin, request, queryset):
    queryset.update(is_full=True)

@admin.action(description="Set Batch as Current")
def set_batch_as_current(modeladmin, request, queryset):
    Batch.objects.all().update(allowed=False)
    queryset.update(allowed=True)