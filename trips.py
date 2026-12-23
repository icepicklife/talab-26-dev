import django
import os
import pandas as pd

from datetime import datetime
from django.db import IntegrityError

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_classes.models import *


def save_entries_in_list(list):
    for entry in list:
        print(f'Saving {entry}')
        entry.save()

def insert_data_from_excel(file):
    df = pd.read_excel(file, sheet_name='Sheet2')
    enlistment_list = []
    total_count = 0
    encoded_count = 0

    for index, row in df.iterrows():
        id_number = int(row['ID Number'])
        activity_code = row['Activity Code']
        total_count += 1
        try:
            student = Student.objects.get(id_number=id_number)
            activity = Activity.objects.get(slug=activity_code)
            attendance = Attendance.objects.filter(student=student, activity=activity)
            if not attendance.exists():
                enlistment = Attendance()
                enlistment.student = student
                enlistment.activity = activity
                enlistment_list.append(enlistment)
                enlistment.time_enlisted = datetime.now()

                encoded_count += 1
            else:
                for a in attendance:
                    a.time_enlisted = datetime.now()
                    a.save()
            
        except UnicodeDecodeError:
            print("******ERROR ON THIS ENTRY******")
            pass
        except IntegrityError:
            print(f'******DUPLICATE ENTRY {id_number}******')
            pass
        except Exception as e:
            print(f'Exception: {id_number} - {activity_code} - {e}')
    save_entries_in_list(enlistment_list)

    print(f'=== ENCODING ENTRIES ===')
    print(f'Total entries: {total_count}')
    print(f'Total encoded: {encoded_count}')

insert_data_from_excel('./gen/trips.xlsx')