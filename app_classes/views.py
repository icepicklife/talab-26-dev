from django.contrib.messages import *
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.views.generic import DetailView
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum, Q, Prefetch
from datetime import datetime
from django.core.paginator import Paginator
from django.core.exceptions import ObjectDoesNotExist
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import cache_page
import hashlib
from django.template.loader import render_to_string

from app_classes.models import *
from app_batching.models import *
from app_classes.functions import (
    filter_activities, 
    paginate_activities, 
    validate_page_number,
    create_ajax_pagination_response,
    get_activities_in_range
)
from app_classes.cache_utils import (
    CACHE_TIMEOUT,
    activity_from_snapshot,
    activity_snapshot,
    batch_snapshot,
    query_hash,
    student_snapshot,
    versioned_key,
)

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required

logger = logging.getLogger(__name__)

# Create your views here.

def get_user_cache_version(user):
    """
    Returns the current version for this user's enlistment cache.
    Defaults to 1 if not set.
    """
    version_key = f"enlistment:user:{user.pk}:version"
    version = cache.get(version_key, 1)
    return version

def user_query_cache_key(request):
    if request.user.is_authenticated:
        user_part = f"user:{request.user.pk}"
        version = get_user_cache_version(request.user)
    else:
        user_part = "anon"
        version = 1

    querystring = request.META.get("QUERY_STRING", "")
    query_hash = hashlib.md5(querystring.encode("utf-8")).hexdigest()

    return f"enlistment:{user_part}:v{version}:{query_hash}"

def clear_user_enlistment_cache(user):
    version_key = f"enlistment:user:{user.pk}:version"
    current = cache.get(version_key, 1)
    cache.set(version_key, current + 1, None)

def index(request):
    """
    # This view is for the list of activities.
    # Views are split by week based on the filter shown in the template.
    """
    
    search_query = request.GET.get('q', '')
    date_query = request.GET.get('date', '')
    activity_type_query = request.GET.get('activity_type', '')
    price_query = request.GET.get('price', '')
    if activity_type_query == 'All Activity Types':
        activity_type_query = ''

    cache_key = versioned_key('activities', query_hash(request))
    snapshots = cache.get(cache_key)
    if snapshots is None:
        activities = filter_activities(
            search_query, date_query, activity_type_query, price_query
        ).prefetch_related(
            'speakers__speaker'
        )
        snapshots = [activity_snapshot(activity) for activity in activities]
        cache.set(cache_key, snapshots, CACHE_TIMEOUT)

    page_number = request.GET.get('page', 1)
    if search_query or date_query or activity_type_query or price_query:
        page_number = 1
    paginator, page_obj = paginate_activities(snapshots, page_number, search_query)
    page_obj.object_list = [activity_from_snapshot(activity) for activity in page_obj.object_list]
    context = {
        'activities': page_obj,
        'search_query': search_query,
        'activity_types': [x[0] for x in ACTIVITY_TYPES],
        'is_paginated': page_obj.has_other_pages(),
    }

    return render(request, 'app_classes/index.html', context)


def index_ajax(request):
    """
    AJAX endpoint for classes pagination
    """
    if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)
    
    try:
        search_query = request.GET.get('q', '')
        date_query = request.GET.get('date', '')
        activity_type_query = request.GET.get('activity_type', '')
        price_query = request.GET.get('price', '')

        activities = filter_activities(search_query, date_query, activity_type_query, price_query)
        
        page_number = request.GET.get('page', 1)
        paginator, _ = paginate_activities(activities, page_number, search_query)
        
        is_valid, page_number, error_message = validate_page_number(page_number, paginator)
        if not is_valid:
            return JsonResponse({'success': False, 'error': error_message}, status=400)
        
        page_obj = paginator.get_page(page_number)
        
        return create_ajax_pagination_response(
            page_obj, 
            paginator, 
            'components/class-cards-list.html',
            context={},
            request=request
        )
        
    except Exception as e:
        logger.error(f"Classes AJAX error: {str(e)}")
        return JsonResponse({'success': False, 'error': 'Internal server error'}, status=500)


def attendance_listview(request, *args, **kwargs):
    """
    # This view is for the list of activities filtered to the attendance collector's assignment.
    """
    if request.user.is_attendance_volunteer:
        student = Student.objects.get(id_number=request.user.id_number)
        attendance_list = Activity.objects.filter(volunteers__student=student).distinct()
        logger.debug("attendance_listview: %s", attendance_list)

        search_query = request.GET.get('q', '')
        date_query = request.GET.get('date', '')

        # Chain filters instead of using queryset & intersection
        if search_query:
            attendance_list = attendance_list.filter(title__icontains=search_query)

        _, start_date, end_date = get_activities_in_range(date_query)
        if start_date and end_date:
            attendance_list = attendance_list.filter(date__range=[start_date, end_date])

        # Pass queryset directly instead of forcing evaluation into a Python list
        attendance_list = attendance_list.order_by('date', 'start_time')

        context = {'activities': attendance_list, 'search_query': search_query}
        return render(request, 'app_classes/attendance_checker_list.html', context)
    return redirect('/')

        
@csrf_exempt
def attendance_detailview(request, *args, **kwargs):
    """
    # This detail view is for the attendance taking proper.
    """
    errors = []
    message = []
    walkin_id = ""
    walkin_surname = ""
    visible_popup = False

    try:
        activity = Activity.objects.get(slug=kwargs['slug'])
        user_valid = request.user.is_attendance_volunteer and request.user.volunteered_activities.filter(activity=activity, role='Attendance Collector').exists()
        is_walkin = True

        if not user_valid:
            return redirect('/', status=403)
        
        if request.method == 'GET' and request.GET.get('student-id') is not None:
            # Checks if the request is GET and the student exists. No data is updated here.
            id_number = request.GET.get('student-id', None)

            try:
                student = Student.objects.get(id_number=id_number)
                if student:
                    walkin_id = student.id_number
                    walkin_surname = student.surname

                    if Attendance.objects.filter(student=student, activity=activity).exists():
                        is_walkin = False

                    visible_popup = True
                
            except Student.DoesNotExist:
                visible_popup = False
                errors.append(f'Student {id_number} not found')

        elif request.method == 'POST' and user_valid:
            id_number = request.POST.get('id_number')
            if (id_number):
                student = Student.objects.get(id_number=id_number)
                if not Attendance.objects.filter(student=student, activity=activity).exists():
                    # If there is no enlistment entry for this student, they are marked as walked in.
                    a = Attendance()
                    a.student = student
                    a.activity = activity
                    a.time_enlisted = None
                    a.time_attended = datetime.now()
                    a.save()
                    AttendanceCollection.objects.create(collector=request.user, attendance=a, time_collected=a.time_attended, is_walkin=True, is_attended=True)
                    info(request, "Student {}: {} marked as WALK IN.".format(id_number, student.surname[0].upper()+student.surname[1:]))
                else:
                    # Else, they are marked as attended.
                    attendance = Attendance.objects.get(student=student, activity=activity)
                    attendance.time_attended = datetime.now()
                    attendance.save()
                    AttendanceCollection.objects.create(collector=request.user, attendance=attendance, time_collected=attendance.time_attended, is_walkin=attendance.time_enlisted is None, is_attended=True)
                    info(request, "Student {}: {} marked as ATTENDED.".format(id_number, student.surname[0].upper()+student.surname[1:]))
                visible_popup =  False

            else:
                checkbox_id = request.POST.get('checkbox_id')
                is_checked = request.POST.get('is_checked')

                # For marking attendance directly via checkbox instead of inputting ID number
                checked_attendee = Attendance.objects.select_related('student').get(id=checkbox_id)
                student = checked_attendee.student
                if is_checked and checked_attendee.time_attended is None:
                    # If checked and no record of time attended yet, they are marked as attended.
                    checked_attendee.time_attended = datetime.now()
                    checked_attendee.save()
                    AttendanceCollection.objects.create(collector=request.user, attendance=checked_attendee, time_collected=checked_attendee.time_attended, is_walkin=checked_attendee.time_enlisted is None, is_attended=True)
                    info(request, "Student {}: {} marked as ATTENDED.".format(student.id_number, student.surname[0].upper()+student.surname[1:]))
                    
                elif is_checked == 'false':
                    # Else, they are marked as not attended.
                    checked_attendee.time_attended = None
                    checked_attendee.save()
                    AttendanceCollection.objects.create(collector=request.user, attendance=checked_attendee, time_collected=datetime.now(), is_walkin=checked_attendee.time_enlisted is None, is_attended=False)
                    info(request, "Student {}: {} marked as NOT ATTENDED.".format(student.id_number, student.surname[0].upper()+student.surname[1:]))
    
    except ObjectDoesNotExist:
        return redirect('/', status=403)
    
    context = {
                'activity': activity,
                'walkin_id': walkin_id,
                'walkin_surname': walkin_surname,
                'is_walkin': is_walkin,
                'visible_popup': visible_popup,
                'errors': errors,
              }

    return render(request, 'app_classes/attendance_checker_detail.html', context)


def enlistment_view(request, *args, **kwargs):
    """
    # This list view is for the enlistment proper which lists down all activities in enlistment.
    # Students must click the activity to view the details and enlist from there.
    """
    cache_key = user_query_cache_key(request)
    context = cache.get(cache_key)

    if context is None:

        student = Student.objects.select_related('batch').get(id_number=request.user.id_number)

        enlistment_list = Attendance.objects.filter(
            student__id_number=student.id_number, time_enlisted__isnull=False
        ).select_related('activity')

        credited_hours = enlistment_list.aggregate(Sum('activity__duration'))[
            'activity__duration__sum'
        ]

        if (credited_hours and credited_hours.seconds >= 14400) or enlistment_list.filter(activity__activity_type='Trip').exists():
            error_message = (
                "You are already enlisted with at least four hours worth of activities."
            )
            error(request, error_message)
            logger.warning("%s enlistment - FAIL - Already have 4 hours", student.id_number)
            return redirect('/enlistment')
        
        # Implementing Restrictions in Enlistment View for DEVELOPERS and ORGANIZERS
        if student.is_volunteer:
            error_message = "You are not allowed to enlist due to your role as {}. Your enlistment has been automatically marked as completed.".format(student.role)
            error(request, error_message)
            logger.warning("%s enlistment - FAIL - {} are not allowed to enlist. Enlistment automatically marked completed.", student.id_number, student.role)
            return redirect('/enlistment')

        is_student_allowed = student.batch.allowed
        # Fetch FFA batch once and reuse
        ffa_batch = Batch.objects.get(is_ffa=True)
        is_ffa = ffa_batch.allowed
        if not (is_student_allowed or is_ffa):
            error_message = "You are not in the current allowed batch to enlist."
            error(request, error_message)
            logger.warning("%s enlistment - FAIL - Not in currently allowed batch", student.id_number)
            return redirect('/enlistment')
        
        # select_related('activity') already applied — no extra queries per iteration
        enlisted = [enlistment.activity.id for enlistment in enlistment_list]

        search_query = request.GET.get('q', '')
        date_query = request.GET.get('date', '')
        activity_type_query = request.GET.get('activity_type', '')

        if activity_type_query == 'All Activity Types':
            activity_type_query = ''

        # Single call to filter_activities — no duplicate queries
        activities = filter_activities(search_query, date_query, activity_type_query)
        
        # Use utility function to paginate results
        paginator, page_obj = paginate_activities(activities, request.GET.get('page'), search_query)
        
        # getting the activity_types from the app_classes.models file
        activity_types = [x[0] for x in ACTIVITY_TYPES]

        # Fetch allowed batch — reuse ffa_batch if it's allowed, otherwise query
        try:
            batch = Batch.objects.get(allowed=True)
        except Batch.DoesNotExist:
            batch = ffa_batch

        # Pass the Page object as 'activities' so the pagination template works.
        context = {
            'activities': page_obj,
            'batch': batch.batch_number,
            'search_query': search_query,
            'activity_types': activity_types,
            'is_paginated': page_obj.has_other_pages(),
            'enlisted_activities': enlisted
        }
        cache.set(cache_key, context, 60 * 15)
    
    return render(request, 'app_classes/enlistment_view.html', context)


def enlistment_ajax(request):
    """
    AJAX endpoint for enlistment pagination
    """
    if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)
    
    try:
        student = Student.objects.select_related('batch').get(id_number=request.user.id_number)
        # select_related('activity') to avoid N+1 in the loop below
        enlistment_list = Attendance.objects.filter(
            student__id_number=student.id_number, time_enlisted__isnull=False
        ).select_related('activity')
        credited_hours = enlistment_list.aggregate(Sum('activity__duration'))[
            'activity__duration__sum'
        ]
        if credited_hours and credited_hours.seconds >= 14400:
            return JsonResponse({'success': False, 'error': 'Already have 4 hours'}, status=400)

        if student.is_volunteer:
            return JsonResponse({'success': False, 'error': 'Developer/organizer/volunteer not allowed'}, status=400)

        is_student_allowed = student.batch.allowed
        is_ffa = Batch.objects.get(is_ffa=True).allowed
        if not (is_student_allowed or is_ffa):
            return JsonResponse({'success': False, 'error': 'Not in allowed batch'}, status=400)
        
        # Evaluate enlistment_list once into memory for O(1) lookups
        enlistment_entries = list(enlistment_list)
        enlisted_activity_ids = {e.activity_id for e in enlistment_entries}

        search_query = request.GET.get('q', '')
        date_query = request.GET.get('date', '')
        activity_type_query = request.GET.get('activity_type', '')

        # Use utility function to filter class entries
        activities = filter_activities(search_query, date_query, activity_type_query)
        
        # Set enlistment status for each activity — using prefetched data
        for ce in activities:
            if ce.id in enlisted_activity_ids:
                setattr(ce, 'status', 'ENLISTED')
            else:
                # Check conflicts using already-loaded activity objects
                is_conflict = False
                for e in enlistment_entries:
                    if ce.is_conflict_with_activity(e.activity):
                        is_conflict = True
                        break
                setattr(ce, 'status', 'CONFLICT' if is_conflict else 'OK')
        
        # Use utility function to paginate results
        page_number = request.GET.get('page', 1)
        paginator, _ = paginate_activities(activities, page_number, search_query)
        
        # Validate page number
        is_valid, page_number, error_message = validate_page_number(page_number, paginator)
        if not is_valid:
            return JsonResponse({'success': False, 'error': error_message}, status=400)
        
        page_obj = paginator.get_page(page_number)
        
        # Use utility function to create AJAX response
        return create_ajax_pagination_response(
            page_obj, 
            paginator, 
            'components/class-cards-list-enlist.html',
            context={'user': request.user},
            request=request
        )
        
    except Student.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Student not found'}, status=404)
    except Exception as e:
        logger.error(f"Enlistment AJAX error: {str(e)}")
        return JsonResponse({'success': False, 'error': 'Internal server error'}, status=500)


def enlistment_summary(request, *args, **kwargs):
    """
    # This view is for the enlistment summary which shows all the enlistments made by the student.
    # This also has details whether the student has enlisted to required number of hours for TALAB.

    # Developers and organizers are provided an automatically completed enlistment summary.
    """
    context = {}
    if request.user.is_authenticated:
        student_key = versioned_key('students', request.user.id_number)
        student = cache.get(student_key)
        student_model = None
        if student is None:
            student_model = Student.objects.select_related('batch').get(id_number=request.user.id_number)
            student = student_snapshot(student_model)
            cache.set(student_key, student, CACHE_TIMEOUT)
        batch = student['batch']
        student_id = student['id_number']
        enlistment_list = Attendance.objects.filter(
            student__id_number=student_id, time_enlisted__isnull=False
        ).select_related('activity').order_by('activity__date', 'activity__start_time')
        attended_list = Attendance.objects.filter(student__id_number=student_id, time_attended__isnull=False
        ).select_related('activity').order_by('activity__date', 'activity__start_time')
        credited_hours = enlistment_list.aggregate(Sum('activity__duration'))[
            'activity__duration__sum'
        ] or 0
        attended_hours = attended_list.aggregate(Sum('activity__duration'))[
            'activity__duration__sum'
        ] or 0
        is_complete = (credited_hours and credited_hours.seconds >= 14400) or enlistment_list.filter(activity__activity_type='Trip').exists()
        
        if request.method == 'GET':
            context = {
                'enlisted': enlistment_list,
                'attended': attended_list,
                'student': student,
                'batch': batch,
                'credited_hours': credited_hours,
                'attended_hours': attended_hours,
                'is_complete': is_complete
            }
        if student['is_volunteer']:
            if student_model is None:
                student_model = Student.objects.select_related('batch').get(id_number=student_id)
            # Prefetch volunteer activities once to avoid 5 separate queries
            vol_activities = list(student_model.volunteered_activities.all())
            volunteered_hours = sum(
                (v.credited_hours for v in vol_activities if v.credited_hours),
                start=datetime.timedelta()
            )
            vol_role = vol_activities[0].role if vol_activities else None
            is_complete = is_complete + volunteered_hours.seconds >= 14400

            # Filter in Python from the already-loaded list instead of hitting DB twice more
            attendance_vol = [v for v in vol_activities if v.role == 'Attendance Collector'] or None
            organizer_vol = [v for v in vol_activities if v.role == 'Activity Organizer'] or None

            context = {
                'enlisted': enlistment_list,
                'attended': attended_list,
                'student': student,
                'vol_role': vol_role,
                'batch': batch,
                'volunteered_hours': volunteered_hours,
                'volunteered_activities': attendance_vol,
                'organized_activities': organizer_vol,
                'credited_hours': credited_hours,
                'attended_hours': attended_hours,
                'is_complete': is_complete,
                'remark': 'Automatically completed given role as %s.' % vol_role,
            }
            print(context)
    else: 
        return redirect('/')
    
    return render(request, 'app_classes/enlistment_sum.html', context)

def batch_information(request):
    student = Student.objects.get(id_number=request.user.id_number)
    is_student_allowed = student.batch.allowed or Batch.objects.get(is_ffa=True).allowed
    return JsonResponse({'is_allowed': is_student_allowed})

def enlistment_confirm(request, slug, *args, **kwargs):
    """
    # This request view is to handle the enlistment logic.
    # There are control structures to handle enlistment cases.
    """
    student = Student.objects.select_related('batch').get(id_number=request.user.id_number)
    logger.info("%s enlistment - START - %s", student.id_number, slug)
    is_student_allowed = student.batch.allowed
    # Fetch batch states once, reuse below
    ffa_batch = Batch.objects.get(is_ffa=True)
    is_ffa = ffa_batch.allowed

    if student.is_volunteer:
        error_message = "You are not allowed to enlist due to your role as volunteer."
        error(request, error_message)
        logger.warning("%s enlistment - FAIL - volunteer are not allowed to enlist", student.id_number)
        return redirect('/enlistment')

    if request.user.is_authenticated and (is_student_allowed or is_ffa):
        if request.method == 'POST':
            activity = Activity.objects.get(slug=slug)
            # Removed duplicate Student.objects.get() — reuse student from above

            # Check if enlistment can proceed
            enlistment = Attendance.objects.filter(student=student, activity=activity)
            enlistment_list = Attendance.objects.filter(
                student__id_number=student.id_number, time_enlisted__isnull=False
            ).select_related('activity')

            credited_hours = enlistment_list.aggregate(Sum('activity__duration'))[
                'activity__duration__sum'
            ]

            if enlistment.count() > 0:
                error_message = "You have already enlisted on this activity."
                error(request, error_message)
                logger.warning("%s enlistment - FAIL - already enlisted", student.id_number)
                pass
            elif credited_hours and credited_hours.seconds > 0 and (credited_hours.seconds + activity.duration.seconds) > 14400:
                error_message = "You are enlisting for more than four hours worth of activities. To change your enlisted activities, you must first delist from at least one of the activities below."
                error(request, error_message)
                logger.warning("%s enlistment - FAIL - enlisting for more than four hours worth", student.id_number)
                pass
            elif credited_hours and credited_hours.seconds >= 14400:
                error_message = "You are already enlisted with at least four hours worth of activities. To change your enlisted activities, you must first delist from at least one of the activities below."
                error(request, error_message)
                logger.warning("%s enlistment - FAIL - already enlisted with 4 hours", student.id_number)
                pass
            else:
                is_conflict = False
                if enlistment_list:
                    # select_related('activity') avoids N+1 here
                    for entry in enlistment_list:
                        if entry.activity.is_conflict_with_activity(activity):
                            error_message = "You have confliciting enlistments on this activity."
                            error(request, error_message)
                            logger.warning("%s enlistment - FAIL - enlistment conflict", student.id_number)
                            is_conflict = True
                
                if not is_conflict:
                    # Reuse ffa_batch or query allowed batch
                    try:
                        current_batch = Batch.objects.get(allowed=True)
                    except Batch.DoesNotExist:
                        current_batch = ffa_batch

                    atb = ActivityToBatch.objects.filter(
                        activity=activity,
                        batch=current_batch,
                    ).first()

                    if atb is None:
                        error(request, "No batch slot found for this activity.")
                        logger.warning("%s enlistment - FAIL - no ActivityToBatch", student.id_number)
                    else:
                        try:
                            atb.enlist_student(student)
                            clear_user_enlistment_cache(request.user)
                            info(
                                request,
                                "You are now enlisted in {}. See you at {} on {}, {}.".format(
                                    activity.title,
                                    activity.venue,
                                    activity.date.strftime("%B %d"),
                                    activity.start_time.strftime("%I:%M %p"),
                                ),
                            )
                            logger.info("%s enlistment - SUCCESS - %s", student.id_number, activity.slug)
                        except Exception as e:
                            error_message = e
                            error(request, error_message)
                            logger.warning("%s enlistment - FAIL - %s", student.id_number, e)
    else:
        error_message = "You are not currently in the batch allowed to enlist."
        error(request, error_message)
        logger.warning("%s enlistment - FAIL - not in currently allowed batch", student.id_number)
    logger.info("%s enlistment - END - %s", student.id_number, slug)
    return redirect('/enlistment')


def delistment_confirm(request, slug, *args, **kwargs):
    """
    # This request view is to handle the delistment logic.
    """  
    student = Student.objects.select_related('batch').get(id_number=request.user.id_number)
    logger.info("%s delistment - START - %s", student.id_number, slug)
    is_student_allowed = student.batch.allowed
    ffa_batch = Batch.objects.get(is_ffa=True)
    is_ffa = ffa_batch.allowed

    if student.is_volunteer:
        error_message = "You are not allowed to enlist due to your role as volunteer."
        error(request, error_message)
        logger.warning("%s enlistment - FAIL - volunteer are not allowed to enlist", student.id_number)
        return redirect('/enlistment')

    if request.user.is_authenticated and (is_student_allowed or is_ffa):
        if request.method == 'POST':
            activity = Activity.objects.get(slug=slug)
            # Removed duplicate Student.objects.get() — reuse student from above
            try:
                current_batch = Batch.objects.get(allowed=True)
            except Batch.DoesNotExist:
                current_batch = ffa_batch

            atb = ActivityToBatch.objects.filter(
                activity=activity,
                batch=current_batch,
            ).first()

            if atb is None:
                error(request, "No batch slot found for this activity.")
                logger.warning("%s delistment - FAIL - no ActivityToBatch", student.id_number)
            else:
                try:
                    atb.delist_student(student)
                    clear_user_enlistment_cache(request.user)
                    info(
                        request,
                        "You have delisted from {}. ".format(activity.title),
                    )
                    logger.info("%s delistment - SUCCESS - %s", student.id_number, activity.slug)
                except Exception as e:
                    error_message = e
                    error(request, error_message)
                    logger.warning("%s delistment - FAIL - %s", student.id_number, e)
    else:
        error_message = "You are not currently in the batch allowed to enlist."
        error(request, error_message)
        logger.warning("%s delistment - FAIL - not in currently allowed batch", student.id_number)
    logger.info("%s delistment - END - %s", student.id_number, slug)
    return redirect('/enlistment')


class Enlistment_DetailView(DetailView):
    """
    # This class view is to handle the enlistment details.
    """
    model = Activity
    template_name = 'app_classes/enlistment_detail.html'
    context_object_name = 'activity'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated:
            student = Student.objects.select_related('batch').get(id_number=self.request.user.id_number)
            # select_related('activity') avoids N+1 in the conflict loop
            enlistment_list = Attendance.objects.filter(
                student__id_number=student.id_number, 
                time_enlisted__isnull=False
            ).select_related('activity').order_by('activity__date')

            current_activity = context['activity']
            conflict = False

            for enlistment in enlistment_list:
                enlisted_class = enlistment.activity

                if enlisted_class.date == current_activity.date:
                    if (enlisted_class.start_time < current_activity.end_time and 
                        enlisted_class.end_time > current_activity.start_time):
                        conflict = True
                        break

            is_enlisted = Attendance.objects.filter(
                student=student,
                activity=current_activity,
                time_enlisted__isnull=False
            ).exists()

            is_volunteer = student.is_volunteer
            is_enlistment = student.batch.allowed or Batch.objects.get(is_ffa=True).allowed

            context['has_conflict'] = conflict
            context['is_enlisted'] = is_enlisted
            context['is_volunteer'] = is_volunteer
            context['is_enlistment'] = is_enlistment

        # Return the updated context
        return context
