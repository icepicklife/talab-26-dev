"""
This script checks and handles volunteer assignments. 
This script assumes that there are NO EXISTING ENTRIES in the Volunteers table when executing the scipts.
"""
import csv
import django
import os
import pandas as pd
import numpy as np
from pandas import ExcelWriter, ExcelFile

from datetime import timedelta
from django.db import IntegrityError

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_batching.models import *
from app_classes.models import *

df = './gen/volunteers.xlsx'
sheet = 'Attendance'

def save_entries_in_list(list):
    for entry in list:
        print(f'Saving {entry}')
        entry.save()

def insert_data_from_excel(file):
    df = pd.read_excel(file, sheet_name=sheet)
    organizer_list = []
    collector_list = []
    total_count = 0
    encoded_count = 0
    lev = 0

    for index, row in df.iterrows():
        id_number = int(row['ID Number'])
        category = row['Category']
        activity_code = row['Activity Code']
        hours = row['Hours']
        if not isinstance(hours, list) and pd.isna(hours):
            hours = 0
        total_count += 1
        try:
            student = Student.objects.get(id_number=id_number)
            org = Volunteer()
            org.student = student
            org.role = category
            org.duration_credited = timedelta(hours=hours)

            activity = ClassEntry.objects.filter(slug=activity_code)
            if activity.exists():
                org.class_entry = activity[0]
            
            organizer_list.append(org)
                

            """
            possible_enlistments = Attendance.objects.filter(student=student)
            if possible_enlistments.exists():
                for entry in possible_enlistments:
                    student_batch = student.batches.get().batch
                    batch_activity = ClassToBatch.objects.get(batch=student_batch, class_entry=entry.class_entry)
                    print(f'{entry} is DELISTED.')
                    entry.delete()
                    batch_activity.remaining_slots += 1
                    batch_activity.save()
                    pass
            """

            if not AttendanceCollector.objects.filter(user=student.user, class_entry__slug=activity_code).exists() and category not in ('Documentations', 'Activity Organizer'):
                entries = ClassEntry.objects.filter(slug=activity_code)

                if activity_code == 'ALL':
                    entries = ClassEntry.objects.all()
                    lev += 1

                for entry in entries:
                    collector = AttendanceCollector()
                    collector.user = student.user
                    collector.class_entry = ClassEntry.objects.get(slug=entry.slug)
                    collector_list.append(collector)
            
            encoded_count += 1
            
        except UnicodeDecodeError:
            print("******ERROR ON THIS ENTRY******")
            pass
        except IntegrityError:
            print(f'******DUPLICATE ENTRY {id_number}******')
            pass
        except Exception as e:
            print(f'Issue: {id_number} - {category} - {e} - {activity_code}')
    save_entries_in_list(organizer_list)
    save_entries_in_list(collector_list)

    print(f'=== ENCODING ENTRIES: {sheet} ===')
    print(f'Total entries: {total_count}')
    print(f'Total encoded: {encoded_count}')
    print(f'Lev: {lev}')

def vol_enlistment_cleanup():
    for vol in Volunteer.objects.all():
        possible_enlistments = Attendance.objects.filter(student=vol.student)

        if possible_enlistments.exists():
            for entry in possible_enlistments:
                student_batch = vol.student.batches.get().batch
                batch_activity = ClassToBatch.objects.get(batch=student_batch, class_entry=entry.class_entry)
                print(f'{entry} is DELISTED.')
                entry.delete()
                batch_activity.remaining_slots += 1
                batch_activity.save()

def data_validation(file):
    df = pd.read_excel(file, sheet_name=sheet)
    organizer_list = []
    collector_list = []
    total_count = 0
    encoded_count = 0

    for index, row in df.iterrows():
        # columns: Category, ID Number, Name, Hours, Activity Assigned
        id_number = row['ID Number']
        activity_code = row['Activity Code']
        category = row['Category']
        activity = row['Activity Code']
        name = row['Full Name']
        try:
            student = Student.objects.get(id_number=id_number)
            class_entry = ClassEntry.objects.all()

            if activity is not None and activity != 'ALL' and not pd.isna(activity):
                class_entry = ClassEntry.objects.get(slug=activity)

            # check correctness
            if not student.surname in name.upper():
                print(f'MISMATCH: Student {student} may not be {name}')
            
            # check if volunter has enlistments
            if Attendance.objects.filter(student=student).exists():
                print(f'ENLISTMENT: Student {student} has enlisted activities.')
            
        except UnicodeDecodeError:
            print("******ERROR ON THIS ENTRY******")
            pass
        except IntegrityError:
            print(f'******DUPLICATE ENTRY {id_number}******')
            pass
        except Exception as e:
            print(f'Issue raised: {id_number} - {category} - {e} - {activity_code}')
        pass

insert_data_from_excel(df)
#data_validation(df)