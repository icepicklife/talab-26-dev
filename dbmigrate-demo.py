import subprocess
import csv
import sys
import django
import os
import sys

from datetime import datetime, time

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

django.setup()

from app_classes.models import *
from app_batching.models import *

df_batches = 'csvs/batches.csv'
df_activities = 'csvs/activities.csv'
df_students = 'csvs/students.csv'

def migrate():
    subprocess.run([sys.executable, 'manage.py', 'migrate', '--run-syncdb'], check=True, cwd=PROJECT_ROOT)
    for script in ['batches.py', 'activities.py', 'students.py']:
        subprocess.run([sys.executable, os.path.join(PROJECT_ROOT, script)], check=True, cwd=PROJECT_ROOT)

migrate()