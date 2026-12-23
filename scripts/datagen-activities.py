
import csv
import django
import os
from datetime import datetime, time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()
from app_classes.models import * 

df = 'datagen-activities.csv'
current_year = 2023
current_sem = 1


def insert_data_from_csv(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            # title,desc,type,date,start_time,end_time,venue,speaker

            # Check if activity exists
            ct_check = ClassTemplate.objects.filter(title=row['Title'])
            ct = ClassTemplate()

            if ct_check.count() > 0:
                ct = ct_check[0]
            
            else:
                ct.title = row['Title']
                ct.description = row['Desc']
                ct.class_type = row['Type']
                ct.year = current_year
                ct.semester = current_sem
                ct.save()

            ce = ClassEntry()
            ce.class_template = ct
            ce.date =  datetime.strptime(row['Date'], '%Y-%m-%d')
            ce.start_time = datetime.strptime(row['Start_Time'], '%H:%M')
            ce.end_time = datetime.strptime(row['End_Time'], '%H:%M')
            ce.venue = row['Venue']
            ce.save()

            cts = ClassToSpeaker()
            cts.class_entry = ce
            
            sp_check = Speaker.objects.filter(name=row['Speaker'])

            if sp_check.count() > 0:
                cts.speaker = sp_check[0]
            else:
                sp = Speaker()
                sp.name = row['Speaker']
                sp.save()
                cts.speaker = sp
            cts.save()

insert_data_from_csv(df)