
import csv
import django
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()
from app_classes.models import ClassTemplate 

df = 'csvs/classtemplates.csv'


def insert_data_from_csv(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            obj = ClassTemplate(
                row['CT_Code'],
                row['Title'], 
                row['Description'],
                row['Year'],
                row['Sem'],
                row['Class_Type']
            )
            print(f'Inserting {obj}')
            obj.save()

insert_data_from_csv(df)