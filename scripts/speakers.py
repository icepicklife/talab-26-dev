import csv
import os, django
import pandas as pd

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()
from app_classes.models import *

df_speakers = 'csvs/speakers.csv'

def generate_speakers(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)

        for row in reader:
            print("Creating speaker {}".format(row['name']))
            Speaker.objects.create(name=row['name'])
            # speaker_list = row['name'].split(";")
            # # Mr. John de Vera [CEO, EasyStart Company]; Ms. Marciel Santos [AVP for Branding, EasyStart Company]
            # for entry in speaker_list:
            #     speaker_detail = entry.split("[")
            #     name = speaker_detail[0]
            #     position = speaker_detail[1].split(",")[0]
            #     group = speaker_detail[1].split(",")[1].split("]")[0]

            #     print("{} {} {}".format(name, position, group))

            #     Speaker.objects.create(name=name, position=position, company=group)

def generate_speakers_to_class(file):
    df = pd.read_excel(file, sheet_name='Sheet2')

    for index, row in df.iterrows():
        try:
            code = row['Activity Code']
            activity = ClassEntry.objects.get(slug=code)
            speaker_list = row['Speaker'].split("; ")

            for speaker in speaker_list:
                speaker_detail = speaker.split(" [")
                name = speaker_detail[0]
                position = speaker_detail[1].split("]")[0]
                
                sp = Speaker()
                sp.name = name
                sp.position = position

                sp.save()

                cts = ClassToSpeaker()
                cts.speaker = sp
                cts.class_entry = activity
                cts.save() 
                print(f'{sp.name} added to {activity.slug}')
            pass
        except UnicodeDecodeError:
            print("******ERROR ON THIS ENTRY******")
            pass

generate_speakers_to_class("./gen/speakers.xlsx")