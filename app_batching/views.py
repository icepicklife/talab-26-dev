from django.shortcuts import render
from django.utils import timezone
from django.core.cache import cache

import pytz

from app_batching.models import *
import logging

from app_classes.models import Student
from app_classes.cache_utils import CACHE_TIMEOUT, batch_snapshot, student_snapshot, versioned_key

logger = logging.getLogger(__name__)

# Create your views here.

def batching(request):
    """
    # This view is to return the batch number of the student.
    # Returns an error message when a student ID number is not found.
    """
    errors = []
    query = None
    id_number = None
    schedule = '-'

    if request.method == 'POST':
        id_number = request.POST.get('student-id', None)
        logger.info("%s batching - START", id_number)
        try:
            cache_key = versioned_key('batches', id_number)
            cached = cache.get(cache_key)
            if cached is None:
                student = Student.objects.select_related('batch').get(id_number=id_number)
                cached = {
                    'student': student_snapshot(student),
                    'batch': batch_snapshot(student.batch),
                }
                cache.set(cache_key, cached, CACHE_TIMEOUT)
            query = cached['batch']
            start_date = timezone.localtime(query['start_date'], pytz.timezone(settings.TIME_ZONE))
            end_date = timezone.localtime(query['end_date'], pytz.timezone(settings.TIME_ZONE))
            schedule = start_date.strftime("%A, %B %d, %I:%M %p") + " to " + end_date.strftime("%I:%M %p")
            logger.info("%s batching - SUCCESS - %s", id_number, query)
            
        except:
            errors.append(f'Student {id_number} not found')
            logger.warning("%s batching - FAIL - student number not found", id_number)
    context = {
        'id_number': id_number,
        'batch': query,
        'errors' : errors,
        'schedule': schedule,
    }
    logger.info("%s batching - END", id_number)

    return render(request, 'app_batching/index.html', context)