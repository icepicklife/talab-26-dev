import csv
from datetime import datetime, time
import django
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_classes.models import *
from app_batching.models import *
df_class = 'activities-2.csv'

def insert_data_from_csv(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            title = row['Title']
            desc = row['Desc']
            a_type = row['Type']
            capacity = int(row['Capacity'])
            date = datetime.strptime(row['Date'], '%Y-%m-%d')
            start_time = datetime.strptime(row['Start_Time'], '%H:%M')
            end_time = datetime.strptime(row['End_Time'], '%H:%M')
            venue = row['Venue']
            speaker = row['Speaker']
            year = 2023
            semester = 1
            capacity = int(row['Capacity'])
            speakers_payload = row['Speaker']

            ct = ClassTemplate()
            ct.title = title
            ct.description = desc
            ct.year = year
            ct.semester = semester
            ct.class_type = a_type

            ct.save()
            
            obj = ClassEntry()
            obj.class_template = ct
            obj.date = date
            obj.start_time = start_time
            obj.end_time = end_time
            obj.venue = venue

            print(f'Inserting {obj}')
            obj.save()

            # Batching
            capacity_batch = capacity / 4
            capacity_ffa = capacity % 4
            for batch in Batch.objects.all():
                ctb = ClassToBatch()
                ctb.class_entry = obj
                ctb.batch = batch

                ctb.total_slots = capacity_batch
                ctb.remaining_slots = capacity_batch
                if batch.is_ffa:
                    ctb.total_slots = capacity_ffa
                    ctb.remaining_slots = capacity_ffa
                
                ctb.save()

            # Speakers
            speaker_list = speakers_payload.split("; ")
            for entry in speaker_list:
                speaker_obj = Speaker()
                speaker_detail = entry.split("[")
                name = speaker_detail[0]
                speaker_obj.name = name

                if len(speaker_detail) > 1:
                    position = speaker_detail[1].split(",")[0].split("]")[0]
                    speaker_obj.position = position
                speaker_obj.save()

                cts = ClassToSpeaker()
                cts.speaker = speaker_obj
                cts.class_entry = obj
                cts.save()

insert_data_from_csv(df_class)