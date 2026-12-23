import csv
import django
import os

from datetime import timedelta

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from app_batching.models import Student, Organizer

df = 'developers.csv'

def generate_developers(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            id_number = int(row['STUDENT_ID'])
            try:
                if not Organizer.objects.filter(student__id_number=id_number):
                    dev = Organizer()
                    dev.student = Student.objects.get(id_number=id_number)
                    dev.role = "Developer"

                    dev.save()
                    print("Developer {} encoded!".format(dev.student.id_number))

            except Exception as e:
                print("Error on {}: {}".format(id_number, e))
                continue

generate_developers(df)