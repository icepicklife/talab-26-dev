import subprocess
import csv
import django
import os

from datetime import datetime, time

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from django.contrib.auth.models import User

from app_classes.models import *
from app_batching.models import *

df_batch_slots = 'csvs/batch_slots.csv'
df_batches = 'csvs/batches.csv'
df_activities = 'csvs/activities.csv'
df_speakers = 'csvs/speakers.csv'
df_students = 'csvs/students.csv'
df_user = 'csvs/users.csv'
df_class_templates = 'csvs/classtemplates.csv'
df_class_to_speakers = 'csvs/class_to_speakers.csv'
df_attendances = 'csvs/attendances.csv'

def migrate():
    subprocess.run(['python', 'users.py'])
    subprocess.run(['python', 'speakers.py'])
    subprocess.run(['python', 'batches.py'])
    subprocess.run(['python', 'classtemplates.py'])
    subprocess.run(['python', 'activities.py'])
    subprocess.run(['python', 'batch_slots.py'])
    subprocess.run(['python', 'students.py'])
    subprocess.run(['python', 'class_to_speakers.py'])
    subprocess.run(['python', 'attendances.py'])

migrate()