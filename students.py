import csv
from sqlite3 import IntegrityError
import pandas as pd
from datetime import datetime, time
import django
import os

from datetime import datetime

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_batching.models import Batch
from app_classes.models import *

df_students = 'gen/students2.csv'

def save_entries_in_list(list):
    for entry in list:
        print(f'Saving {entry}')
        entry.save()

def generate_students(csv_file):
    with open(csv_file, 'r', encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                id_number = int(row['id_number'])
                surname = row['surname']
                given_name = row['given_name']
                year = int(row['year'])
                course = row['course']
                email = row['email']
                batch_number = row['batch_id']
                password = "{}123$".format(id_number)

                if Student.objects.filter(id_number = id_number).exists():
                    continue
                
                s = Student()
                s.username = id_number
                s.set_password(password)
                s.id_number = id_number
                s.email = email
                s.save()

                s.email = email
                s.given_name = given_name
                s.surname = surname
                s.year = year
                s.course = course
                s.batch = Batch.objects.get(batch_number=batch_number)
                s.save()
                    
            except Exception as e:
                print(e)
                continue

def insert_data_from_excel(file):
    df = pd.read_excel(file, sheet_name='Sheet1')
    student_list = []
    for index, row in df.iterrows():
        try:
            id_number = int(row['id_number'])
            surname = row['surname']
            given_name = row['given_name']
            year = int(row['year'])
            course = row['course']
            email = row['email']
            batch_number = row['batch_number_id']
            password = "{}123$".format(id_number)

            print("Creating student: " + str(id_number))
            
            s = Student()
            s.username = id_number
            s.set_password(password)
            s.id_number = id_number
            s.email = email
            s.save()

            s.email = email
            s.given_name = given_name
            s.surname = surname
            s.year = year
            s.course = course
            s.batch = Batch.objects.get(batch_number=batch_number)
            student_list.append(s)
        except UnicodeDecodeError:
            print("******ERROR ON THIS ENTRY******")
            pass
        except IntegrityError:
            print(f'******DUPLICATE ENTRY {s.id_number}******')
            pass
    save_entries_in_list(student_list)
generate_students(df_students)