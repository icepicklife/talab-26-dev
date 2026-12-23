import csv
import os, django

from datetime import datetime

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()
from app_classes.models import ClassEntry, Attendance
from app_batching.models import Student

df_attendances = 'csvs/attendances.csv'

def generate_attendances(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row['time_enlisted'] == '':
                attendance = Attendance(
                    student=Student.objects.get(id_number=row['student_id']),
                    class_entry=ClassEntry.objects.get(id=row['class_id']),
                    time_attended=datetime.strptime(row['time_attended'], '%Y-%m-%d %H:%M:%S')
                )
            elif row['time_attended'] == '':
                attendance = Attendance(
                    student=Student.objects.get(id_number=row['student_id']),
                    class_entry=ClassEntry.objects.get(id=row['class_id']),
                    time_enlisted=datetime.strptime(row['time_enlisted'], '%Y-%m-%d %H:%M:%S')
                )
            else:
                attendance = Attendance(
                    student=Student.objects.get(id_number=row['student_id']),
                    class_entry=ClassEntry.objects.get(id=row['class_id']),
                    time_enlisted=datetime.strptime(row['time_enlisted'], '%Y-%m-%d %H:%M:%S'),
                    time_attended=datetime.strptime(row['time_attended'], '%Y-%m-%d %H:%M:%S')
                )
            attendance.save()

generate_attendances(df_attendances)