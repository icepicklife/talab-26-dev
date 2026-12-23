from django.shortcuts import redirect, render
from app_classes.models import Attendance, Student


# Create your views here.

def index(request):
    """
    # This view is to handle the landing page of the user upon logging in.
    # The view shows the student information, their batch, schedule, and activities enlisted.
    """
    context = {}
    if request.user.is_authenticated:
        student = Student.objects.select_related('batch').get(id_number=request.user.id_number)
        context['id_number'] = student.id_number

        context['batch'] = batch = student.batch
        context['schedule'] = batch.start_date.strftime("%A, %B %d, %I:%M %p") + " to " + batch.end_date.strftime("%I:%M %p")
        context['classes'] = Attendance.objects.filter(
            student__id_number=student.id_number, time_enlisted__isnull=False
        ).select_related('activity')
    else:
        return redirect('profile')

    return render(request, 'app_profile/index.html', context)