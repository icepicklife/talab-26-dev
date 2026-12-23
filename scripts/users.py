import csv
import os, django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "talab.settings")
django.setup()

from django.contrib.auth.models import User
df_user = 'csvs/users.csv'

def generate_admin_users(csv_file):
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            u = User(username=row['username'])
            print("Creating user " + str(u))
            u.email = row['email address']  
            u.set_password(row['password'])
            u.is_superuser = True
            u.is_staff = True
            u.save()

generate_admin_users(df_user)