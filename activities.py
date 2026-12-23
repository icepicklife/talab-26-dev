import csv
from datetime import datetime, time
import django
import os

import pandas as pd

from datetime import datetime

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_batching.models import Batch
from app_classes.models import *
df_class = 'csvs/activities.csv'

atb_list = []
def insert_data_from_csv(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            
            obj = Activity()
            obj.title = row['Title']
            obj.activity_type = row['Type']
            obj.year = 2026
            obj.semester = 1
            obj.description = row['Description']
            obj.date = datetime.strptime(row['Date'], '%Y/%m/%d')
            obj.start_time = datetime.strptime(row['Start_Time'], '%H:%M').time()
            obj.end_time = datetime.strptime(row['End_Time'], '%H:%M').time()
            obj.venue = row['Venue']
            obj.capacity = int(row['Slots'])

            print(f'Inserting {obj}')
            obj.save()

            if obj.activity_type != "Trip":
                capacity_batch = obj.capacity / 4
                capacity_ffa = obj.capacity % 4
                for batch in Batch.objects.all():
                    ctb = ActivityToBatch()
                    ctb.activity = obj
                    ctb.batch = batch

                    ctb.total_slots = capacity_batch
                    ctb.remaining_slots = capacity_batch
                    if batch.is_ffa:
                        ctb.total_slots = capacity_ffa
                        ctb.remaining_slots = capacity_ffa
                    
                    atb_list.append(ctb)
            else:
                batch_ffa = Batch.objects.get(is_ffa=True)
                ctb = ActivityToBatch()
                ctb.activity = obj
                ctb.batch = batch_ffa
                ctb.total_slots = obj.capacity
                ctb.remaining_slots = obj.capacity
                atb_list.append(ctb)
    
                
    for entry in atb_list:
        print(f'Saving {entry}')
        entry.save()


def save_entries_in_list(list):
    for entry in list:
        print(f'Saving {entry}')
        entry.save()

def insert_data_from_excel(file):
    df = pd.read_excel(file, sheet_name='Sheet1')
    activity_list = []
    total_count = 0
    encoded_count = 0

    for index, row in df.iterrows():
        obj = Activity()
        obj.title = row['Title']
        obj.slug = row['Activity Code']
        obj.activity_type = row['Activity_Type']
        obj.year = int(row['Year'])
        obj.semester = int(row['Sem'])
        obj.description = row['Description']
        obj.date = datetime.strptime(row['Date'], '%Y/%m/%d')
        obj.start_time = datetime.strptime(row['Start_Time'], '%H:%M').time()
        obj.end_time = datetime.strptime(row['End_Time'], '%H:%M').time()
        obj.venue = row['Venue']
        obj.capacity = int(row['Slots'])
        obj.duration = row['Duration'] * 3600
        obj.save()

        if obj.activity_type != "Trip":
            capacity_batch = obj.capacity / 4
            capacity_ffa = obj.capacity % 4
            for batch in Batch.objects.all():
                ctb = ActivityToBatch()
                ctb.activity = obj
                ctb.batch = batch

                ctb.total_slots = capacity_batch
                ctb.remaining_slots = capacity_batch

                if batch.is_ffa:
                    ctb.total_slots = capacity_ffa
                    ctb.remaining_slots = capacity_ffa
                
            activity_list.append(obj)
        else:
            batch_ffa = Batch.objects.get(is_ffa=True)
            ctb = ActivityToBatch()
            ctb.activity = obj
            ctb.batch = batch_ffa
            ctb.total_slots = obj.capacity
            ctb.remaining_slots = obj.capacity
            activity_list.append(obj)

    save_entries_in_list(activity_list)

    print(f'=== ENCODING ENTRIES ===')
    print(f'Total entries: {total_count}')
    print(f'Total encoded: {encoded_count}')

insert_data_from_excel('gen/activities.xlsx')