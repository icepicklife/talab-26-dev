from app_classes.models import *
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.template.loader import render_to_string
import logging

logger = logging.getLogger(__name__)
WEEK1_RANGE = ["2026-10-13", "2026-10-18"]
WEEK2_RANGE = ["2026-10-19", "2026-10-31"]

def get_activities_in_range(date_query):
    if date_query == "week1":
        date_range = WEEK1_RANGE
    elif date_query == "week2":
        date_range = WEEK2_RANGE
    else:
        return Activity.objects.all(), None, None
    start_date, end_date = date_range

    return Activity.objects.filter(date__range=date_range), start_date, end_date


def are_activities_overlapping(t1, t2):
    if (t1.start_time > t2.end_time and t2.start_time > t1.end_time and t2.start_time < t2.end_time) \
    or (t1.start_time < t1.end_time and t2.start_time > t1.end_time and t2.start_time < t2.end_time) \
    or (t1.start_time < t1.end_time and t1.start_time > t2.end_time and t2.start_time < t2.end_time) \
    or (t1.start_time < t1.end_time and t1.start_time > t2.end_time and t2.start_time > t1.end_time):
        return False
    return True


def filter_activities(search_query='', date_query='', activity_type_query='', price_query=''):
    """
    Common function to filter ClassEntry objects based on search, date, and activity type.
    
    Args:
        search_query (str): Search term for title, slug, language, or venue
        date_query (str): Date filter ('week1', 'week2', or '')
        activity_type_query (str): Activity type filter (empty string for all types)
        price_query (float): Maximum price filter
    
    Returns:
        QuerySet: Filtered ClassEntry objects
    """
    if activity_type_query == 'All Activity Types':
        activity_type_query = ''

    # Filter by search query and activity type
    activities_searched = Activity.objects.filter(
        (Q(title__icontains=search_query) |
        Q(slug__icontains=search_query) |
        Q(language__icontains=search_query) |
        Q(venue__icontains=search_query)) &
        Q(activity_type__icontains=activity_type_query) &
        Q(price__lte=price_query if price_query else 99999999)
    )

    # Filter by date
    activities_filtereddate,_,_ = get_activities_in_range(date_query)

    return activities_searched & activities_filtereddate


def paginate_activities(queryset, page_number, search_query=''):
    """
    Common function to paginate Activity objects.
    
    Args:
        queryset (QuerySet): QuerySet to paginate
        page_number (str/int): Page number to display
        search_query (str): Search query to determine per_page count
    
    Returns:
        tuple: (paginator, page_obj) or None if invalid page
    """
    # Determine items per page
    per_page = 9
    if search_query:
        per_page = 99

    # Create paginator
    paginator = Paginator(queryset, per_page)
    
    # Get page object
    page_obj = paginator.get_page(page_number)
    
    return paginator, page_obj


def validate_page_number(page_number, paginator):
    """
    Validate page number and return as integer.
    
    Args:
        page_number (str/int): Page number to validate
        paginator (Paginator): Paginator object to check against
    
    Returns:
        tuple: (is_valid, page_number_int, error_message)
    """
    try:
        page_number = int(page_number)
    except (ValueError, TypeError):
        page_number = 1
    
    if page_number < 1 or page_number > paginator.num_pages:
        return False, page_number, 'Invalid page number'
    
    return True, page_number, None


def create_ajax_pagination_response(page_obj, paginator, class_cards_template, context=None, request=None):
    """
    Create a standardized AJAX pagination response.
    
    Args:
        page_obj: Django Page object
        paginator: Django Paginator object
        class_cards_template (str): Template path for class cards
        context (dict): Additional context for template rendering
        request: Django request object
    
    Returns:
        JsonResponse: Standardized pagination response
    """
    if context is None:
        context = {}
    
    # Render class cards HTML
    context['activities'] = page_obj
    class_cards_html = render_to_string(class_cards_template, context, request=request)
    
    # Render pagination HTML
    pagination_html = ''
    if page_obj.has_other_pages():
        pagination_html = render_to_string('components/page-numbers.html', {
            'activities': page_obj
        }, request=request)
    
    return JsonResponse({
        'success': True,
        'class_cards_html': class_cards_html,
        'pagination_html': pagination_html,
        'current_page': page_obj.number,
        'total_pages': paginator.num_pages,
        'has_previous': page_obj.has_previous(),
        'has_next': page_obj.has_next(),
    })