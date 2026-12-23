from django.urls import path

from app_batching.views import *

urlpatterns = [
    path('', batching, name='batching'),
]