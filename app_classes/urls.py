from django.urls import path

from app_classes.views import *

urlpatterns = [
    path('activities/', index, name='activities'),
    path('activities/ajax/', index_ajax, name='activities-ajax'),
    path('attendance/', attendance_listview, name='attendance-list'),
    path(
        'attendance/<slug:slug>',
        attendance_detailview,
        name='attendance-detail',
    ),
    path('enlist/', enlistment_view, name='enlistment'),
    path('enlist/ajax/', enlistment_ajax, name='enlistment-ajax'),
    path(
        'activities/<slug:slug>',
        Enlistment_DetailView.as_view(),
        name='enlistment-detail',
    ),
    path(
        'enlist-confirm/<slug:slug>',
        enlistment_confirm,
        name='enlistment-confirm'
    ),
    path(
        'delist-confirm/<slug:slug>',
        delistment_confirm,
        name='delistment-confirm'
    ),
    path(
        'enlistment/',
        enlistment_summary,
        name='enlistment-summary'
    ),
    path(
        'batch/information',
        batch_information,
        name='batch-information'
    )
]
