from datetime import datetime, time
import django
import os

from django.db.models import Sum, Q

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_classes.models import *
from app_batching.models import *

def reporting(b):
    batch = Batch.objects.get(batch_number=b)
    student_list = Student.objects.filter(batches__batch=batch)
    activities_list = ClassToBatch.objects.filter(batch=batch)
    total_slots = activities_list.aggregate(Sum('total_slots'))['total_slots__sum']
    remaining_slots = activities_list.aggregate(Sum('remaining_slots'))['remaining_slots__sum']
    enlisted_slots = total_slots - remaining_slots
    enlisted_students_count = 0
    student_count = 0
    inactive_students_count = 0
    enlisted_complete_students_count = 0
    unenlisted_students_count = 0
    enlisted_incomplete_students_count = 0

    if batch.is_ffa:
        student_list = Student.objects.filter(classes__time_enlisted__gte=batch.start_date)

    for student in student_list:
        if Volunteer.objects.filter(student=student).exists() or student.user.is_superuser:
            pass
        else:
            if student.user.last_login is None:
                inactive_students_count += 1
            enlistment_list = Attendance.objects.filter(
                student__id_number=student.id_number, time_enlisted__isnull=False).order_by('class_entry__date', 'class_entry__start_time')
            credited_hours = enlistment_list.aggregate(Sum('class_entry__duration'))[
                'class_entry__duration__sum'
            ]
            if credited_hours:  
                enlisted_students_count += 1
                if credited_hours.seconds >= 14400:
                    enlisted_complete_students_count += 1
            student_count += 1

    
    if batch.is_ffa:
        unenlisted_students_count = student_count - enlisted_students_count
        student_count = len(Student.objects.exclude(user__is_superuser=True))
        inactive_students_count = 0
    else:
        unenlisted_students_count = student_count - enlisted_students_count - inactive_students_count
    enlisted_incomplete_students_count = enlisted_students_count - enlisted_complete_students_count
    print(f'=== REPORTING FOR BATCH {batch.batch_number} ===')
    print(f'Total slots available: {total_slots}')
    print(f'  Total slots enlisted: {enlisted_slots}')
    print(f'  Total slots remaining: {remaining_slots}')

    print("")

    print(f'Total students for Batch {batch.batch_number}: {student_count}')
    print(f'  Total students enlisted: {enlisted_students_count}')
    print(f'    Total students with complete enlistment: {enlisted_complete_students_count}')
    print(f'    Total students with incomplete enlistment (enlisted - complete): {enlisted_incomplete_students_count}')
    print(f'  Total students not enlisted (total - enlisted - inactive): {unenlisted_students_count}')
    print(f'  Total students inactive: {inactive_students_count}')

    print("")

def reporting_all():
    batch = Batch.objects.get(batch_number=5)
    activities_list = ClassToBatch.objects.filter(batch=batch)
    total_slots = activities_list.aggregate(Sum('total_slots'))['total_slots__sum']
    remaining_slots = activities_list.aggregate(Sum('remaining_slots'))['remaining_slots__sum']
    enlisted_slots = total_slots - remaining_slots
    
    print(f'=== REPORTING FOR ALL BATCHES ===')
    print(f'Total slots available: {total_slots}')
    print(f'  Total slots enlisted: {enlisted_slots}')
    print(f'  Total slots remaining: {remaining_slots}')
    student_list = Student.objects.exclude(user__is_superuser=True)
    enlisted_students_count = 0
    student_count = 0
    inactive_students_count = 0
    enlisted_complete_students_count = 0
    volunteer_attendance = 0
    volunteer_core = 0
    volunteer_organizer = 0
    volunteer_developer = 0
    volunteer_documentations = 0
    volunteer_events = 0
    total_volunteers = 0

    for student in student_list:
        if Volunteer.objects.filter(student=student).exists():
            vol = Volunteer.objects.filter(student=student).order_by('role')[0]
            total_volunteers += 1

            if "Attendance" in vol.role:
                volunteer_attendance += 1
            elif "Core Team" in vol.role:
                volunteer_core += 1
            elif "Event Ops" in vol.role:
                volunteer_events += 1
            elif "Activity Organizer" in vol.role:
                volunteer_organizer += 1
            elif "Developer" in vol.role:
                volunteer_developer += 1
            elif "Documentations" in vol.role:
                volunteer_documentations += 1
        elif student.user.is_superuser:
            pass
        else:
            enlistment_list = Attendance.objects.filter(
                student__id_number=student.id_number, time_enlisted__isnull=False
            ).order_by('class_entry__date', 'class_entry__start_time')
            credited_hours = enlistment_list.aggregate(Sum('class_entry__duration'))[
                'class_entry__duration__sum'
            ]
            if student.user.last_login is None:
                inactive_students_count += 1
            elif credited_hours and credited_hours.seconds >= 14400:
                enlisted_complete_students_count += 1
            student_count += 1
    
    for student in student_list:
        if Attendance.objects.filter(student=student).exists():
            enlisted_students_count += 1

    unenlisted_students_count = student_count - enlisted_students_count - inactive_students_count
    enlisted_incomplete_students_count = enlisted_students_count - enlisted_complete_students_count
    

    print("")

    print(f'REPORT FOR ALL YEAR LEVELS')
    print(f'Total students for FFA: {student_count}')
    print(f'  Total students enlisted: {enlisted_students_count}')
    print(f'    Total students with complete enlistment: {enlisted_complete_students_count}')
    print(f'    Total students with incomplete enlistment: {enlisted_incomplete_students_count}')
    print(f'  Total students not enlisted: {unenlisted_students_count}')
    print(f'  Total students inactive: {inactive_students_count}')
    print(f'Total students volunteers/organizers: {total_volunteers}')
    print(f'  Total Core Team members: {volunteer_core}')
    print(f'  Total Documentations members: {volunteer_documentations}')
    print(f'  Total Event Ops members: {volunteer_events}')
    print(f'  Total Attendance volunteers: {volunteer_attendance}')
    print(f'  Total Organizers: {volunteer_organizer}')
    print(f'  Total Developers: {volunteer_developer}')

def enlistments():
    print(f'REPORT FOR ENLISTMENTS')
    activities_list = ClassEntry.objects.exclude(class_template__class_type='Trip')

    for act in activities_list:
        enlistments = act.attendees.all()
        total_enlistments = enlistments.count()
        batch_one_enlistments = 0
        batch_two_enlistments = 0
        batch_three_enlistments = 0
        batch_four_enlistments = 0
        batch_five_enlistments = 0

        batch_one_total = 0
        batch_two_total = 0
        batch_three_total = 0
        batch_four_total = 0
        batch_five_total = 0

        try:
            batch_one_total = ClassToBatch.objects.get(batch__batch_number=1, class_entry=act).total_slots
            batch_two_total = ClassToBatch.objects.get(batch__batch_number=2, class_entry=act).total_slots
            batch_three_total = ClassToBatch.objects.get(batch__batch_number=3, class_entry=act).total_slots
            batch_four_total = ClassToBatch.objects.get(batch__batch_number=4, class_entry=act).total_slots
            batch_five_total = ClassToBatch.objects.get(batch__batch_number=5, class_entry=act).total_slots
        except:
            pass

        for entry in enlistments:
            num = BatchToStudent.objects.get(student=entry.student).batch.batch_number
            if num == 1:
                batch_one_enlistments += 1
            elif num == 2:
                batch_two_enlistments += 1
            elif num == 3:
                batch_three_enlistments += 1
            elif num == 4:
                batch_four_enlistments += 1
        print("==========")
        print(f'{act.slug} ; Slots: {act.capacity}')
        print(f'Batch one enlistments: {batch_one_enlistments} out of {batch_one_total} ({batch_one_total - batch_one_enlistments})')
        print(f'Batch two enlistments: {batch_two_enlistments} out of {batch_two_total} ({batch_two_total - batch_two_enlistments})')
        print(f'Batch three enlistments: {batch_three_enlistments} out of {batch_three_total} ({batch_three_total - batch_three_enlistments})')
        print(f'Batch four enlistments: {batch_four_enlistments} out of {batch_four_total} ({batch_four_total - batch_four_enlistments})')
        print(f'Batch FFA enlistments: 0 out of {batch_five_total}')
        print(f'Difference: {act.capacity - total_enlistments}')
        print("==========")


#batch = int(input("Batch to report: "))
#reporting(batch)
print("==================================")
reporting_all()
#reporting_ffa()
# enlistments()