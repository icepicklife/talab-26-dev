import csv
import django
import os

from datetime import datetime

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from django.contrib.auth.models import User
from app_batching.models import Student, Batch, BatchToStudent

df_students = 'student-list.csv'

def update_student_names(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                id_number = row['STUDENT_ID']
                given_name = row['GIVEN_NAME'].strip('\'')
                surname = row['SURNAME'].strip('\'')

                stu = Student.objects.get(id_number=id_number)
                stu.surname = surname
                stu.given_name = given_name
                stu.save()
            except Exception:
                continue

update_student_names(df_students)