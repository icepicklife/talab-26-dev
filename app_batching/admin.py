from django.contrib import admin
from app_batching.models import *
from app_classes.actions import *
from app_batching.actions import *

# Admin views iteration
class StudentAdmin(admin.ModelAdmin):
    model = Student
    search_fields = ['surname', 'given_name', 'id_number',]
    list_display = ['surname', 'given_name', 'id_number', 'year', 'course',]
    actions = [generate_inc_attendance_report, generate_inc_enlistment_report]


class BatchAdmin(admin.ModelAdmin):
    model = Batch
    list_display = ['batch_number', 'allowed', 'year', 'semester', 'start_date', 'end_date',]
    actions = [enable_ffa_mode, mark_batch_as_full, set_batch_as_current]

class RequiringAdmin(admin.ModelAdmin):
    model = Requiring
    list_display = ['year', 'sem', 'course', 'section', 'teacher']

class RequiredAdmin(admin.ModelAdmin):
    model = Required
    list_display = ['student', 'requiring',]


# Register models to admin views
admin.site.register(Batch, BatchAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(Requiring, RequiringAdmin)
admin.site.register(Required, RequiredAdmin)