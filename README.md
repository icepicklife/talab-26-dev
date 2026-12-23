# TALAB 2023

This appication handles the infosite, batching, enlistment, and attendance for TALAB 2023.

---

## Installation

1. Create your own Python environment: `python -m venv env`
2. Activate the Python virtual environment.
3. Navigate to the TALAB repository.
4. Run the following commands: `pip install -r requirements.txt` to install the libraries and dependencies.
5. Run the following migrations:

   ```
   python manage.py makemigrations
   python manage.py migrate --run-syncdb
   ```
6. Create your own superuser for admin use: `python manage.py createsuperuser` and fill up the instructions.
7. Run the server:  `python manage.py runserver`
8. Navigate to *127.0.0.1:8000/admin* to go to the Django admin panel.

## Migration

1. Navigate to the TALAB repository.
2. Delete your db.sqlite3 file.
3. Run the migration commands from Installation#5.
4. Run the command `python manage.py loaddata migration.json`
5. Wait for the migration to complete.
