import csv
import os, django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()
from app_classes.models import ClassEntry, Speaker, ClassToSpeaker

df_class_to_speakers = 'csvs/class_to_speakers.csv'

def generate_class_to_speakers(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)

        for row in reader:
            class_to_speaker = ClassToSpeaker(
                class_entry=ClassEntry.objects.get(id=row['class_entry']),
                speaker=Speaker.objects.get(id=row['speaker'])
            )
            class_to_speaker.save()

generate_class_to_speakers(df_class_to_speakers)