import csv
import django
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_classes.models import ClassToBatch, ClassEntry
from app_batching.models import Batch
df_batch = 'csvs/batch_slots.csv'


def insert_data_from_csv(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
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


insert_data_from_csv(df_batch)