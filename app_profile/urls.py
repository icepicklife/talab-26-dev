from django.urls import path

from app_profile.views import *

urlpatterns = [
    path('', index, name='index'),
]