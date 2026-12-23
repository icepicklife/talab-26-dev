import xlsxwriter
from django.http import HttpResponse
from django.contrib import admin, messages
from django.db.models import Sum
import re
import logging
from collections import defaultdict
from datetime import timedelta

# Import your Attendance model
from app_batching.models import *
from app_classes.models import *

logger = logging.getLogger(__name__)

def clean_worksheet_name(class_entry_name):
    # Use a regular expression to keep only alphanumeric characters
    alphanumeric_name = re.sub(r'[^a-zA-Z0-9]', '', class_entry_name)
    # Limit the name to the first 20 characters
    truncated_name = alphanumeric_name[:20]
    return truncated_name


@admin.action(description="Generate Attendance Report")
def generate_attendance_report(modeladmin, request, queryset):
    # Create a response with the XLSX content
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=attendance_report.xlsx'

    # Create a new XlsxWriter workbook
    workbook = xlsxwriter.Workbook(response, {'in_memory': True})

    for class_entry in queryset:
        # Create a worksheet for each ClassEntry
        worksheet = workbook.add_worksheet(clean_worksheet_name(str(class_entry.class_template.title)))

        # Add headers to the worksheet
        headers = ["ID Number", "Surname", "Given Name", "Year", "Course", "Time Enlisted", "Time Attended"]
        for col_num, header in enumerate(headers):
            worksheet.write(0, col_num, header)

        # Add attendance data for the current ClassEntry to the worksheet
        row = 1
        attendances = Attendance.objects.filter(class_entry=class_entry).select_related('student')
        for attendance in attendances:
            student = attendance.student
            worksheet.write(row, 0, student.id_number)
            worksheet.write(row, 1, student.surname)
            worksheet.write(row, 2, student.given_name)
            worksheet.write(row, 3, student.year)
            worksheet.write(row, 4, student.course)
            worksheet.write(row, 5, attendance.time_enlisted.strftime("%Y-%m-%d %H:%M:%S") if attendance.time_enlisted else "")
            worksheet.write(row, 6, attendance.time_attended.strftime("%Y-%m-%d %H:%M:%S") if attendance.time_attended else "")
            row += 1

    # Close the workbook to save it
    workbook.close()

    return response

@admin.action(description="Generate Attendance Report Summary")
def generate_attendance_report_summary(modeladmin, request, queryset):
    # Create a response with the XLSX content
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=attendance_report_summary.xlsx'

    # Create a new XlsxWriter workbook
    workbook = xlsxwriter.Workbook(response, {'in_memory': True})
    
    # Create a worksheet for each ClassEntry
    worksheet = workbook.add_worksheet(clean_worksheet_name("Summary of Enlistments"))

    # Add headers to the worksheet
    headers = ["Activity Name", "Nature of activity", "Date", "Timeslot", "Venue", "Total Enlistees", "Remaining Slots"]
    for col_num, header in enumerate(headers):
        worksheet.write(0, col_num, header)
    
    row = 1

    for activity in queryset:
        worksheet.write(row, 0, activity.class_template.title)
        worksheet.write(row, 1, activity.class_template.class_type)
        worksheet.write(row, 2, activity.date.strftime("%Y-%m-%d"))
        worksheet.write(row, 3, "{}-{}".format(str(activity.start_time), str(activity.end_time)))
        worksheet.write(row, 4, activity.venue)
        worksheet.write(row, 5, len(Attendance.objects.filter(class_entry=activity, time_enlisted__isnull=False)))
        worksheet.write(row, 6, ClassToBatch.objects.get(batch__batch_number=5, class_entry = activity).remaining_slots)

        row += 1

    # Close the workbook to save it
    workbook.close()

    return response
    
@admin.action(description="Generate Report for Activities per Speaker")
def generate_activities_per_speaker(modeladmin, request, queryset):
    # Create a response with the XLSX content
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=activities_per_speaker_report.xlsx'

    # Create a new XlsxWriter workbook
    workbook = xlsxwriter.Workbook(response, {'in_memory': True})

    # Create a worksheet for Activities per Speaker
    worksheet = workbook.add_worksheet("Activities per Speaker")

    row = 1
    for speaker in queryset:
        # Add headers to the worksheet
        headers = ["Speaker Name", "Activity Name", "Date", "Schedule", "Duration", "Venue"]
        for col_num, header in enumerate(headers):
            worksheet.write(0, col_num, header)

        # Add Activities data for the current Speaker to the worksheet
        # speaker_classes = ClassToSpeaker.objects.filter(speaker=queried_speaker)
        speaker_classes = speaker.classes.all()
        for speaker_class in speaker_classes:
            speaker = speaker_class.speaker
            class_entry = speaker_class.class_entry
            worksheet.write(row, 0, speaker.name)
            worksheet.write(row, 1, "({}) {}".format(class_entry.class_template.class_type, class_entry.class_template.title))
            worksheet.write(row, 2, class_entry.date.strftime("%Y-%m-%d %H:%M:%S"))
            worksheet.write(row, 3, "{}-{}".format(class_entry.start_time, class_entry.end_time))
            worksheet.write(row, 4, "{} hrs".format(class_entry.duration))
            worksheet.write(row, 5, class_entry.venue)
            row += 1

    # Close the workbook to save it
    workbook.close()

    return response


@admin.action(description="Generate Incomplete Attendance Report")
def generate_inc_attendance_report(modeladmin, request, queryset):
    # Create a response with the XLSX content
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=incomplete_attendance_report.xlsx'

    # Create a new XlsxWriter workbook
    workbook = xlsxwriter.Workbook(response, {'in_memory': True})
    worksheet = workbook.add_worksheet('attendance_list')
    headers = ["ID Number", "Surname", "Given Name", "Year", "Course", "Total Time Enlisted", "Attendance Status"]
    for col_num, header in enumerate(headers):
        worksheet.write(0, col_num, header)

    row = 1

    # Single annotated query instead of 1 query per student (N+1 fix)
    students_with_hours = Student.objects.annotate(
        attended_hours=Sum('activities__activity__duration',
                          filter=models.Q(activities__time_attended__isnull=False))
    ).filter(
        models.Q(attended_hours__isnull=True) | models.Q(attended_hours__lt=timedelta(hours=4))
    ).order_by('surname')

    for student in students_with_hours:
        attended_hours = student.attended_hours
        worksheet.write(row, 0, student.id_number)
        worksheet.write(row, 1, student.surname)
        worksheet.write(row, 2, student.given_name)
        worksheet.write(row, 3, student.year)
        worksheet.write(row, 4, student.course)
        worksheet.write(row, 5, attended_hours.total_seconds() / 3600 if attended_hours else 0)
        worksheet.write(row, 6, "Incomplete")

        row += 1
    # Close the workbook to save it
    workbook.close()

    return response

@admin.action(description="Release Remaining Slots to FFA")
def release_remaining_slots_ffa(modeladmin, request, queryset):
    # Get all class entries' batches
    # Add all the remaining slots of batches
    # Add to Batch 5's remaining and total slots
    for ce in ClassEntry.objects.all():
        try:
            ce_remaining_slots_aggregate = ce.batches.filter(batch__is_ffa=False).aggregate(Sum('remaining_slots'))
            ce_total_slots_aggregate = ce.batches.filter(batch__is_ffa=False).aggregate(Sum('total_slots'))
            ce_remaining_slots = ce_remaining_slots_aggregate['remaining_slots__sum']
            ce_total_slots = ce_total_slots_aggregate['total_slots__sum']
            ce.batches.filter(batch__is_ffa=False).update(remaining_slots=0)
            
            logger.info("%s total remaining slots: %s.", ce.class_template.title, ce_remaining_slots)

            ce_batch_ffa = ce.batches.get(batch__is_ffa=True)
            ce_batch_ffa.remaining_slots += ce_remaining_slots
            ce_batch_ffa.total_slots += ce_total_slots 
            ce_batch_ffa.save()
            logger.info("Slots for FFA: %s.", ce_batch_ffa.remaining_slots)
        except Exception:
            logger.exception("Error releasing slots for FFA")

@admin.action(description="Update Remaining Slots to FFA")
def update_remaining_slots_ffa(modeladmin, request, queryset):
    # Get all activities
    # Get all enlistments
    # Get the difference between activity's capacity and enlistments 
    # Set the difference to the FFA's remaining slots
    for ce in ClassEntry.objects.exclude(class_template__class_type='Trip'):
        try:
            enlistments = ce.attendees.all()
            available_slots = ce.capacity - enlistments.count()
            logger.info("%s total remaining slots: %s.", ce.class_template.title, available_slots)
            ce.batches.filter(batch__is_ffa=False).update(remaining_slots=0)

            ce_batch_ffa = ce.batches.get(batch__is_ffa=True)
            ce_batch_ffa.remaining_slots = available_slots
            ce_batch_ffa.total_slots = ce.capacity 
            ce_batch_ffa.save()
            logger.info("Slots for FFA: %s.", ce_batch_ffa.remaining_slots)
        except Exception:
            logger.exception("Error updating slots for FFA")

@admin.action(description="Generate Incomplete Enlistment Report")
def generate_inc_enlistment_report(modeladmin, request, queryset):
    # Create a response with the XLSX content
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=incomplete_enlistment_report.xlsx'

    # Create a new XlsxWriter workbook
    workbook = xlsxwriter.Workbook(response, {'in_memory': True})
    worksheet = workbook.add_worksheet('attendance_list')
    headers = ["ID Number", "Surname", "Given Name", "Year", "Course", "Total Time Enlisted", "Enlistment Status"]
    for col_num, header in enumerate(headers):
        worksheet.write(0, col_num, header)

    row = 1

    # Single annotated query instead of 1 query per student (N+1 fix)
    students_with_hours = Student.objects.annotate(
        enlistment_hours=Sum('activities__activity__duration')
    ).filter(
        models.Q(enlistment_hours__isnull=True) | models.Q(enlistment_hours__lt=timedelta(hours=4))
    ).order_by('surname')

    for student in students_with_hours:
        enlistment_hours = student.enlistment_hours
        worksheet.write(row, 0, student.id_number)
        worksheet.write(row, 1, student.surname)
        worksheet.write(row, 2, student.given_name)
        worksheet.write(row, 3, student.year)
        worksheet.write(row, 4, student.course)
        worksheet.write(row, 5, enlistment_hours.total_seconds() / 3600 if enlistment_hours else 0)
        worksheet.write(row, 6, "Incomplete")

        row += 1
    # Close the workbook to save it
    workbook.close()

    return response

@admin.action(description="Generate Complete Enlistment Report")
def generate_complete_attendance_report(modeladmin, request, queryset):
    # Create a response with the XLSX content
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=complete_attendance_report.xlsx'

    # Create a new XlsxWriter workbook
    workbook = xlsxwriter.Workbook(response, {'in_memory': True})
    workbook.formats[0].set_font_size(11)
    workbook.formats[0].set_font_name('Roboto')
    workbook.formats[0].set_align('vcenter')


    current_row = 0

    title_format = workbook.add_format({
        'font_name': 'Roboto',
        'bold': True,
        'font_size': 14,
        'valign': 'center',
        'align': 'center'
    })

    label_format = workbook.add_format({
        'font_name': 'Roboto',
        'bold': True,
        'align': 'left'
    })

    header_format = workbook.add_format({
        'font_name': 'Roboto',
        'bold': True,
        'align': 'center'
    })

    status_complete = workbook.add_format({
        'font_name': 'Roboto',
        'font_color': 'green',
        # 'bg_color': '#C6EFCE',
        'align': 'center',
        'valign': 'vcenter'
    })

    status_incomplete = workbook.add_format({
        'font_name': 'Roboto',
        'font_color': 'orange',
        # 'bg_color': '#FFEB9C',
        'align': 'center',
        'valign': 'vcenter'
    })

    status_no_attendance = workbook.add_format({
        'font_name': 'Roboto',
        'font_color': 'red',
        # 'bg_color': '#FFC7CE',
        'align': 'center',
        'valign': 'vcenter'
    })

    align_center = workbook.add_format({
        'font_name': 'Roboto',
        'align': 'center',
        'valign': 'vcenter',
    })

    align_right = workbook.add_format({
        'font_name': 'Roboto',
        'align': 'right'
    })


    for requiring in Requiring.objects.all():
        worksheet = workbook.add_worksheet(requiring.course + " " + requiring.section)
        
        worksheet.set_column('A:A', None, align_center)
        worksheet.set_column('E:E', None, align_center)
        worksheet.merge_range('A1:F1', "TALAB 2023", title_format)
        worksheet.merge_range('A2:F2', "Attendance Report", title_format)
        current_row = 2

        worksheet.write('A4', 'Course and Section', align_right)
        worksheet.write('B4', requiring.course + " " + requiring.section, label_format)

        worksheet.write('A5', 'Faculty', align_right)
        worksheet.write('B5', requiring.teacher, label_format)
        current_row = 6
        
        headers = ["ID Number", "Last Name", "Given Name", "TALAB Event", "Duration", "TALAB Status"]
        worksheet.write_row(current_row, 0, headers, header_format)
        
        current_row += 1
        for entry in requiring.students.all().order_by('student__surname'):
            start_row = current_row
            student = entry.student
            activities = student.classes.all().filter(time_attended__isnull = False)
            volunteers = student.organizer.all()

            enlistment_hours = activities.aggregate(Sum('class_entry__duration'))['class_entry__duration__sum']
            
            status = "NO ATTENDANCE"
            
            if len(volunteers) > 0:
                status = "COMPLETE"
                
                worksheet.write_row(current_row, 0, [student.id_number, student.surname, student.given_name,"TALAB Volunteer","--"])
                worksheet.write_row(current_row, 5, [status], status_complete)
                worksheet.merge_range(current_row, 3, current_row, 4, "TALAB Volunteer")
                current_row += 1
                pass

            elif enlistment_hours is not None:
                if enlistment_hours >= timedelta(hours=4):
                    status = "COMPLETE"
                elif enlistment_hours > timedelta(hours=0):
                    status = "PARTIALLY COMPLETE"
            
            for activity in activities:
                worksheet.write_row(current_row, 0, [student.id_number, student.surname, student.given_name, activity.class_entry.class_template.title, str( int(activity.class_entry.duration.total_seconds() / 3600)) + " hours"])
                worksheet.write_row(current_row, 5, [status], status_complete if status == "COMPLETE" else status_incomplete)
                current_row += 1
            
            if status == "NO ATTENDANCE":
                worksheet.write_row(current_row, 0, [student.id_number, student.surname, student.given_name, "N/A", "N/A"])
                worksheet.write_row(current_row, 5, [status], status_no_attendance)
                current_row += 1
            else:
                worksheet.merge_range(start_row, 0, current_row - 1, 0, student.id_number)
                worksheet.merge_range(start_row, 1, current_row - 1, 1, student.surname)
                worksheet.merge_range(start_row, 2, current_row - 1, 2, student.given_name)
                worksheet.merge_range(start_row, 5, current_row - 1, 5, status, status_complete if status == "COMPLETE" else status_incomplete)
    workbook.close()
    return response

@admin.action(description="Delist student from activity")
def delist_student_from_activity(modeladmin, request, queryset):
    for attendance in queryset:
        try:
            student_batch = attendance.student.batches.get().batch
            if Batch.objects.get(is_ffa=True).allowed:
                student_batch = Batch.objects.get(is_ffa=True)
            batch_activity = ClassToBatch.objects.get(batch=student_batch, class_entry=attendance.class_entry)
            Attendance.objects.get(student=attendance.student, class_entry=attendance.class_entry).delete()
            batch_activity.remaining_slots += 1
            batch_activity.save()
            messages.add_message(request, messages.INFO, "Student {} has been delisted from {}. Slots are added back to {}".format(attendance.student.id_number, attendance.class_entry.slug, batch_activity))
        except:
            raise Exception("Enlistment not found. Cannot delist from the enlistment.")