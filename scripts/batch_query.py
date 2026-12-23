import django
import os

from datetime import datetime

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_classes.models import *
from app_batching.models import *

def count_unenlisted_students(b):
    batch = Batch.objects.get(batch_number=b)
    students_batch = Student.objects.filter(batches__batch=batch)
    counter = 0

    for student in students_batch:
        if Attendance.objects.filter(student=student).exists() or Organizer.objects.filter(student=student):
            continue
        else:
            counter += 1

    return counter

def count_slots(b):
    batch = Batch.objects.get(batch_number=b)
    activity_list = ClassToBatch.objects.filter(batch=b)
    # print(activity_list)
    remaining_slots = 0
    for activity in activity_list:
        remaining_slots += activity.remaining_slots
        

    print(remaining_slots)

print(count_unenlisted_students(1))
count_slots(1)