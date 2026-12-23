import csv
import django
import os

from datetime import datetime
from django.utils import timezone
from zoneinfo import ZoneInfo

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_batching.models import Batch
df_batch = 'csvs/batches.csv'

PH_TIMEZONE = ZoneInfo('Asia/Manila')


def generate_batches(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            batch_number = int(row['batch_number'])
            if Batch.objects.filter(batch_number=batch_number).exists():
                print(f"Batch {batch_number} already exists; skipping.")
                continue

            b = Batch()
            b.batch_number = batch_number
            print("Creating batch " + str(b.batch_number))
            b.year = int(row['year'])
            b.semester = int(row['semester'])
            b.start_date = timezone.make_aware(datetime.strptime(row['start_date'], '%Y-%m-%d %H:%M:%S'), PH_TIMEZONE)
            b.end_date = timezone.make_aware(datetime.strptime(row['end_date'], '%Y-%m-%d %H:%M:%S'), PH_TIMEZONE)
            b.allowed = row['allowed'] == 'True'
            b.is_ffa = bool(row['is_ffa'] == "TRUE")

            b.save()

generate_batches(df_batch)