from django.contrib import admin

from app_classes.models import *
from app_classes.actions import *
# Register your models here.

# Admin views iteration
class StudentAdmin(admin.ModelAdmin):
    model = Student
    search_fields = ['surname', 'given_name', 'id_number',]
    list_display = ['surname', 'given_name', 'id_number', 'year', 'course',]
    actions = [generate_inc_attendance_report, generate_inc_enlistment_report]

class SpeakerAdmin(admin.ModelAdmin):
    model = Speaker
    search_fields = ['name',]
    list_display = ['name',]
    actions = [generate_activities_per_speaker]

class ActivityAdmin(admin.ModelAdmin):
    model = Activity
    search_fields = ['slug', 'title']
    list_display = ['title', 'activity_type', 'price', 'year', 'semester', 'slug', 'date', 'start_time', 'end_time', 'duration', 'venue',]
    actions = [generate_attendance_report, generate_attendance_report_summary, release_remaining_slots_ffa, generate_complete_attendance_report, update_remaining_slots_ffa]

class ActivityToBatchAdmin(admin.ModelAdmin):
    model = ActivityToBatch
    search_fields = ['activity__slug', 'batch__batch_number']
    list_display = ['activity', 'batch', 'remaining_slots', 'total_slots',]


class ActivityToSpeakerAdmin(admin.ModelAdmin):
    model = ActivityToSpeaker
    search_fields = ['activity__slug', 'activity__title', 'speaker__name']
    list_display = ['activity', 'speaker',]


class AttendanceAdmin(admin.ModelAdmin):
    model = Attendance
    list_display = ['student', 'activity', 'time_enlisted', 'time_attended']
    search_fields = ['student__id_number', 'student__surname', 'activity__slug']
    actions = [delist_student_from_activity]


class AttendanceCollectionAdmin(admin.ModelAdmin):
    model = AttendanceCollection
    search_fields = ['collector', 'attendance__activity__slug', 'attendance__student__id_number']
    list_display = ['collector', 'attendance', 'time_collected', 'is_walkin', 'is_attended']

class VolunteerAdmin(admin.ModelAdmin):
    model = Volunteer
    search_fields = ['student__id_number', 'activity__slug', 'activity__title', 'role']
    list_display = ['student', 'activity', 'role', 'credited_hours', 'attended_hours']


# Register your Attendance model with the custom admin
admin.site.register(Speaker, SpeakerAdmin)
admin.site.register(Activity, ActivityAdmin)
admin.site.register(ActivityToBatch, ActivityToBatchAdmin)
admin.site.register(ActivityToSpeaker, ActivityToSpeakerAdmin)
admin.site.register(Attendance, AttendanceAdmin)
admin.site.register(AttendanceCollection, AttendanceCollectionAdmin)
admin.site.register(Volunteer, VolunteerAdmin)