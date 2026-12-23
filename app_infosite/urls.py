from django.urls import path

from app_infosite.views import *

urlpatterns = [
    path('', index, name='index'),
    path('meet-the-team/', meettheteam, name='meettheteam'),
    path('faqs/', faqs, name='faqs'),
    path('about-talab/', about_talab, name='about-talab'),
    # path('theme/', theme, name='theme'),
    # path('dev/', maintenance, name='dev-mode'),
]
