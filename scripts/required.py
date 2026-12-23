import csv
import django
import os

from datetime import timedelta

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from django.db import connections
from app_batching.models import *

df = 'requiring.csv'
df2 = 'required.csv'

def generate_requiring(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            uid = int(row['id'])
            year = int(row['year'])
            sem = int(row['sem'])
            course = row['course']
            section = row['section']
            teacher = row['teacher']

            try:
                if not Required.objects.filter(id=uid):
                    req = Requiring()
                    req.id = uid
                    req.year = year
                    req.sem = sem
                    req.course = course
                    req.section = section
                    req.teacher = teacher

                    req.save()

                    print("Required {} {} under {} inserted!".format(course, year, teacher))

            except Exception as e:
                print("Error on {}: {}".format(uid, e))
                continue

def generate_required(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            uid = int(row['id'])
            req_id = int(row['requiring_id'])
            student_id = int(row['student_id'])

            try:
                if not Required.objects.filter(id=uid):
                    req = Required()
                    req.id = uid
                    req.requiring = Requiring.objects.get(id=req_id)
                    req.student = Student.objects.get(id=student_id)

                    req.save()

                    print("Required student {} to {} inserted!".format(req.student.id_number, str(req.requiring)))

            except Exception as e:
                print("Error on {}: {}".format(uid, e))
                continue
generate_requiring(df)
generate_required(df2)