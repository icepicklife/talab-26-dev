from django.urls import path

from app_reminders.views import *

urlpatterns = [
    path('', index, name='index'),
]