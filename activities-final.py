import csv
import pandas as pd
import numpy as np
from pandas import ExcelWriter, ExcelFile
from datetime import datetime, time
import django
import os

from django.db import IntegrityError

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_classes.models import *
from app_batching.models import *

def save_entries_in_list(list):
    for entry in list:
        print(f'Saving {entry}')
        entry.save()

def insert_data_from_excel(file):
    df = pd.read_excel(file, sheet_name='Sheet1')
    ct_list = []
    obj_list = []
    ctb_list = []
    sp_list = []
    cts_list = []

    for index, row in df.iterrows():
        try:
            is_final = row['Final']

            if is_final:
                count = row['Count']
                slug = row['Activity Code']
                title = row['Title']
                organizer = row['Organizer']
                organizer_full = row['Organizer (Full Name)']
                desc = row['Description']
                a_type = row['Type']
                language = row['Language']
                speakers_payload = row['Speaker']
                venue = row['Venue']
                date = datetime.date(row['Date'])
                start_time = row['Start Time']
                end_time = row['End Time']
                year = 2026
                semester = 1
                capacity = int(row['Capacity'])
                duration = timedelta(hours=int(row['Hours Credited']))

                if Activity.objects.filter(slug=slug).exists():
                    continue
                ct = Activity()
                ct.title = f'{title} ({organizer})'
                ct.description = f'{desc}\nOrganized by {organizer_full}'
                ct.year = year
                ct.semester = semester
                ct.activity_type = a_type
                ct.language = language
                ct.slug = slug
                ct.date = date
                ct.start_time = start_time
                ct.end_time = end_time
                ct.venue = venue
                ct.duration = duration
                ct.capacity = capacity
                ct_list.append(ct)

                print(f'Inserting {count} - {ct.slug}')
                # Batching
                if a_type != "Trip":
                    capacity_batch = capacity / 4
                    capacity_ffa = capacity % 4
                    for batch in Batch.objects.all():
                        ctb = ActivityToBatch()
                        ctb.activity = ct
                        ctb.batch = batch

                        ctb.total_slots = capacity_batch
                        ctb.remaining_slots = capacity_batch
                        if batch.is_ffa:
                            ctb.total_slots = capacity_ffa
                            ctb.remaining_slots = capacity_ffa
                        
                        ctb_list.append(ctb)
                else:
                    batch_ffa = Batch.objects.get(is_ffa=True)
                    ctb = ActivityToBatch()
                    ctb.activity = ct
                    ctb.batch = batch_ffa
                    ctb.total_slots = capacity
                    ctb.remaining_slots = capacity
                    ctb_list.append(ctb)


                # Speakers
                if type(speakers_payload) == str:
                    speaker_list = row['Speaker'].split("; ")

                    for speaker in speaker_list:
                        sp = Speaker()
                        speaker_detail = speaker.split(" [")
                        name = speaker_detail[0]
                        sp.name = name

                        if len(speaker_detail) > 1:
                            position = speaker_detail[1].split("]")[0]
                            sp.position = position

                        sp_list.append(sp)

                        cts = ActivityToSpeaker()
                        cts.speaker = sp
                        cts.activity = ct
                        cts_list.append(cts)
                        print(f'{sp.name} added to {ct.slug}')
        except UnicodeDecodeError:
            print("******ERROR ON THIS ENTRY******")
            pass
        except IntegrityError:
            print(f'******DUPLICATE ENTRY {ct.slug}******')
            pass
    save_entries_in_list(ct_list)
    save_entries_in_list(ctb_list)
    save_entries_in_list(sp_list)
    save_entries_in_list(cts_list)

# filename = input()
# insert_data_from_csv(filename)

insert_data_from_excel('./gen/activities.xlsx')