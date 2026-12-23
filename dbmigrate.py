import csv
import django
import os

from datetime import datetime, time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from django.contrib.auth.models import User

from app_classes.models import *
from app_batching.models import *

df_batch_slots = 'csvs/batch_slots.csv'
df_batches = 'csvs/batches.csv'
df_activities = 'csvs/activities.csv'
df_speakers = 'csvs/speakers.csv'
df_students = 'csvs/students.csv'
df_user = 'csvs/users.csv'
df_class_templates = 'csvs/classtemplates.csv'
df_class_to_speakers = 'csvs/class_to_speakers.csv'
df_attendances = 'csvs/attendances.csv'

def generate_batch_slots(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                class_entry_id = row['Class_ID']  
                batch_id = row['Batch_ID']  
                total_slots = row['Total_Slots']
                remaining_slots = row['Remaining_Slots']

                # Retrieve the related ClassEntry and Batch objects
                class_entry = ClassEntry.objects.get(id=class_entry_id)
                batch = Batch.objects.get(id=batch_id)  # Replace 'Batch' with the actual related model

                # Create a new ClassToBatch instance and save it
                obj = ClassToBatch(
                    class_entry=class_entry,
                    batch=batch,
                    total_slots=total_slots,
                    remaining_slots=remaining_slots
                )
                print(f'Inserting {obj}')
                obj.save()
            except Exception as e:
                print(e)
                continue

def generate_batches(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                b = Batch()
                b.batch_number = row['batch_number']
                print("Creating batch " + str(b.batch_number))
                b.year = row['year']
                b.semester = row['semester']
                b.start_date = datetime.strptime(row['start_date'], '%Y-%m-%d %H:%M:%S')
                b.end_date = datetime.strptime(row['end_date'], '%Y-%m-%d %H:%M:%S')
                b.allowed = row['allowed'] == 'True'

                b.save()
            except Exception as e:
                print(e)
                continue

def generate_activities(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                ct_id = ClassTemplate.objects.get(id = int(row['CT_Code']))
                x = datetime.strptime(row['Start_Time'], '%H:%M')
                y = datetime.strptime(row['End_Time'], '%H:%M')
                
                obj = ClassEntry()
                obj.class_template = ct_id
                obj.date = datetime.strptime(row['Date'], '%Y-%m-%d')
                obj.start_time = x
                obj.end_time = y
                obj.venue = row['Venue']

                print(f'Inserting {obj}')
                obj.save()
            except Exception as e:
                print(e)
                continue
            
def generate_speakers(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                speaker = Speaker(name=row['name'])
                speaker.save()
            except Exception as e:
                print(e)
                continue

def generate_students(csv_file):
    with open(csv_file, 'r', encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                id_number = row['id_number']
                surname = row['surname']
                given_name = row['given_name']
                year = row['year']
                course = row['course']
                email = row['email']
                batch_number = row['batch_number_id']
                password = "{}123$".format(id_number)

                # if Student.objects.filter(id_number = id_number) > 0:
                #     continue
                
                s = Student()
                if len(User.objects.filter(username=id_number)) == 0:
                    u = User()
                    u.email = email
                    u.username = id_number
                    u.set_password(password)
                    u.save()
                print("Student: " + id_number)

                s.id_number = id_number
                s.user = User.objects.get(username = id_number)
                s.email = email
                s.given_name = given_name
                s.surname = surname
                s.year = year
                s.course = course
                s.save()

                bts = BatchToStudent()
                bts.student = Student.objects.get(id_number = id_number)
                bts.batch = Batch.objects.get(batch_number = batch_number)
                bts.save()
                print("Student " + id_number + " created.")
                    
            except Exception as e:
                print(e)
                continue

def generate_admin_users(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                u = User(username=row['username'])
                print("Creating user " + str(u))
                u.email = row['email address']  
                u.set_password(row['password'])
                u.is_superuser = True
                u.is_staff = True
                u.save()
            except Exception as e:
                print(e)
                continue

def generate_class_templates(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                obj = ClassTemplate()
                obj.title = row['Title']
                obj.description = row['Description']
                obj.year = row['Year']
                obj.semester = row['Sem']
                obj.class_type = row['Class_Type']
                print(f'Inserting {obj}')
                obj.save()
            except Exception as e:
                continue

def generate_class_to_speakers(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                obj = ClassToSpeaker(
                    class_entry=ClassEntry.objects.get(id=row['class_entry']),
                    speaker=Speaker.objects.get(id=row['speaker'])
                )
                print(f'Inserting {obj}')
                obj.save()
            except Exception as e:
                print(e)
                continue

def generate_attendances(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                if row['time_enlisted'] == '':
                    obj = Attendance(
                        student=Student.objects.get(id_number=row['student_id']),
                        class_entry=ClassEntry.objects.get(id=row['class_id']),
                        time_attended=datetime.strptime(row['time_attended'], '%Y-%m-%d %H:%M:%S')
                    )
                elif row['time_attended'] == '':
                    obj = Attendance(
                        student=Student.objects.get(id_number=row['student_id']),
                        class_entry=ClassEntry.objects.get(id=row['class_id']),
                        time_enlisted=datetime.strptime(row['time_enlisted'], '%Y-%m-%d %H:%M:%S')
                    )
                else:
                    obj = Attendance(
                        student=Student.objects.get(id_number=row['student_id']),
                        class_entry=ClassEntry.objects.get(id=row['class_id']),
                        time_enlisted=datetime.strptime(row['time_enlisted'], '%Y-%m-%d %H:%M:%S'),
                        time_attended=datetime.strptime(row['time_attended'], '%Y-%m-%d %H:%M:%S')
                    )
                obj.save()
            except Exception as e:
                print(e)
                continue

generate_admin_users(df_user)
generate_speakers(df_speakers)
generate_batches(df_batches)
generate_class_templates(df_class_templates)
generate_activities(df_activities)
generate_batch_slots(df_batch_slots)
generate_students(df_students)
generate_class_to_speakers(df_class_to_speakers)
generate_attendances(df_attendances)