import csv
import django
import os

from datetime import datetime

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from app_classes.models import *

df_students = 'v.csv'

def vol_info(csv_file):
    admin1 = User.objects.get(username='200801')
    admin2 = User.objects.get(username='203422')
    admin3 = User.objects.get(username='100000')
    for entry in ClassEntry.objects.all():
        if not AttendanceCollector.objects.filter(user=admin1, class_entry=entry).exists():
            AttendanceCollector.objects.create(user=admin1, class_entry=entry)

        if not AttendanceCollector.objects.filter(user=admin2, class_entry=entry).exists():
            AttendanceCollector.objects.create(user=admin2, class_entry=entry)

        if not AttendanceCollector.objects.filter(user=admin3, class_entry=entry).exists():
            AttendanceCollector.objects.create(user=admin3, class_entry=entry)

    with open(csv_file, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                activity = row['Activity']
                user = row['User']
                
                collector = User.objects.get(username=user)
                entry = ClassEntry.objects.get(class_template__title=activity)
                
                if not AttendanceCollector.objects.filter(user=collector, class_entry=entry).exists():
                    print(activity)
                    AttendanceCollector.objects.create(user=collector, class_entry=entry)

            except Exception as e:
                print("ERROR ON " + str(row['Activity'] + " " + str(e)))
                pass
vol_info(df_students)